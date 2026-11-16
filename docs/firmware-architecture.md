# Arquitectura del firmware — TI CC2640R2F (etiqueta electrónica de estantería)

Documento de arquitectura resultante del reversing en IDA Pro con workflow de agentes.
Cada conclusión lleva su nivel de confianza. Las direcciones son del IDB de trabajo
(FLASH de aplicación salvo indicación).

---

## 1. Resumen ejecutivo

El firmware es el de una **etiqueta electrónica de estantería (ESL)** basada en el SoC
**TI CC2640R2F** (ARM Cortex-M3, Thumb-2). Corre sobre **TI-RTOS** y usa el **driver RF de
TI directamente**, con un **protocolo de radio propietario** — **no** emplea el stack BLE ni
ICall. Sus funciones: recibir configuración e imágenes por radio desde un gateway, mostrarlas
en una **pantalla e-paper**, y soportar **actualización OTA de imágenes cifradas con AES-128**.
**(Confianza alta.)**

El sistema es de bajo consumo y dirigido por eventos: casi todo el tiempo duerme, despierta
por relojes (AON_RTC) o por el pulsador, escucha una ventana de radio, procesa y vuelve a
dormir.

---

## 2. Plataforma y mapa de memoria

| Zona | Rango | Contenido |
|------|-------|-----------|
| FLASH | `0x0`–`0x20000` | Aplicación + vectores de arranque |
| Staging OTA | `0xF000`–`0x1CFFF` | Flash **interna**, 14 sectores: paquete OTA (estado 21) o fw de test de fábrica |
| NV | `0x1D000`–`0x1DFFF` | Página de config con CRC16 en `0x1DFFE`; registro OTA en `0x1D600`, marcador test en `0x1DA40` |
| BIM | `0x1E000`–`0x1F5xx` | Boot Image Manager (raíz de arranque, ver §11) |
| CCFG / identidad | `0x1FF50`–`0x1FFFF` | Bloque de identidad de fábrica (`0x1FF50`) + CCFG (`0x1FFA8`) |
| ROM | `0x10000000`+ | driverlib + kernel TI-RTOS (anclado por símbolos TI) |
| SRAM | `0x20000000`+ | Datos, tabla de vectores en RAM, objetos RTOS |
| GPRAM | `0x11000000` | Tabla de escaneo (800×7 B); etiqueta CACHE, compartida |

- **SDK de referencia:** `simplelink_cc2640r2_sdk_1_00_00_22`.
- Las funciones de biblioteca (FLIRT) y de ROM (símbolos TI) se tratan como anclas de confianza.

---

## 3. Arranque

El arranque real empieza en el **BIM** (`0x1E000`, ver §11), que salta a la app en `0x0`:

```
bim_reset_handler (0x1F264) → … → bim_jump_to_image(0x0)
Reset_Handler (0xB280, _c_int00 de TI-RTOS)
  → xdc_runtime_Startup_reset__I (0xDD68: trim del device + check de revisión ROM)
  → ti_auto_init
  → _args_main (0xD8BC)
  → main (0xC46E)
  → BIOS_start
```

Dentro de `main`, en orden: board init (halt on fail), apertura de pines,
`Power_setConstraint(0)` y `(4)`, `Watchdog_init` (0xB678), `ADC_init` (0xB5B0),
init de cola + apertura del RF, `rf_init_rtos_objects`, `app_tasks_construct`, `BIOS_start`.

**Nota de reversing:** varios thunks de ROM (`Task_sleep`, `Clock_setTimeout`,
`Swi_construct`/destruct, `rtsLock`, `Event_pend`) venían marcados `__noreturn` por error,
lo que truncaba ~20 funciones por todo el FLASH. Corregido en los thunks de FLASH; no
re-marcar noreturn.

---

## 4. Interrupciones (modelo Hwi de TI-RTOS)

- Tabla de arranque en `0x0` (`g_hwi_reset_vectors`, 15 palabras: SP inicial `0x20004C00` +
  excepciones). Las IRQ **no** están aquí.
- Las IRQ se sirven desde la **copia en RAM** `g_hwi_ram_vectors` (`0x20000000`) →
  `Hwi_dispatch__I` → busca la función real en `g_hwi_dispatch_table` (`0x20002800`).
- **SysTick no se usa**; el tick del kernel viene del **AON_RTC**.

| Vector | IRQ | Handler | Confianza |
|--------|-----|---------|-----------|
| 16 | GPIO_COMB | `GPIO_IRQHandler` (0xD5A4, `PIN_hwi`) | alta |
| 20 | AON_RTC_COMB | `AON_RTC_IRQHandler` (0xD43C, tick) | alta |
| 25 | RFC_CPE_0 | `RFC_CPE0_IRQHandler` (0x797C, `hwiCpe0`) | alta |
| 26 | RFC_HW_COMB | `hwiFxnHw` (0xA850) | alta |
| 44 | AUX_COMB | `AUX_COMB_IRQHandler` (0x266C, cal RCOSC) | alta |
| (39) | CRYPTO | `CRYPTO_IRQHandler` (0xCF9C) — registrada, inactiva en el volcado | media |

Excepciones Cortex-M3: `Reset_Handler`, `NMI_Handler` (0xDC8E, vacío); el resto
(HardFault/MemManage/BusFault/UsageFault, SVC, DebugMon, SysTick) a `Hwi_excHandlerAsm__I`
(ROM); PendSV a `Hwi_pendSV__I` (ROM).

---

## 5. Tareas

Solo se crean **dos** (en `app_tasks_construct`, 0x852C):

| # | Entry point | Prio | Stack | Rol |
|---|-------------|------|-------|-----|
| 1 | `app_led_task_pattern_loop` (0xC71C) | 2 | 1024 | Espera semáforo → patrón de LEDs |
| 2 | `app_main_task_fxn` (0x5DE0) → `app_init_sequence` (0x4D18) | 1 | 5120 | **Tarea principal — toda la lógica** |

### Objetos RTOS (`g_app_rtos`, `0x20000208`, struct `app_rtos_t`)
Construidos por `app_rtos_objects_construct` (antes `rf_init_rtos_objects`):
- **Mailbox** de mensajes de 5 B `{u32 origen; u8 código}`, 20 mensajes.
- 3 semáforos: `sem_led`, `sem_b`, `sem_wake`.
- El **Event** principal.

### Relojes (tick de 10 µs)
- `g_clk_proto_timeout`: callback postea `{1,2}` al Mailbox → timeout del protocolo.
- `g_app_rtos`: `clk_wake_period` (cfg[0xB] s → evento 0x8), `clk_proto_a/b/c`
  (100 ms / 200 ms / cfg[0xC] s → evento 0x8), `clk_state` (→ eventos 0x4 o 0x1000).

---

## 6. Bucle principal de eventos

`app_main_task_fxn` bloquea en `Event_pend(g_app_rtos.event, OR, sin timeout)`. En cada
vuelta ejecuta el slot 0 de una vtable (posible watchdog) y comprueba el guardado periódico
de config. **Aviso de lectura del disasm:** `LSRS #n` + `BCC` comprueba el bit **n-1**.

| Bit | Quién lo postea | Handler |
|-----|-----------------|---------|
| 0x8 | clocks wake/proto, cuenta atrás | `app_proto_run_from_event` → `app_proto_state_machine` |
| 0x4 | callback de `clk_state` | `app_rf_adv_burst_or_sync_step` (ráfagas TX) |
| 0x2 | callback PIN (botón) | espera 100 ms; si DIO21 bajo → `app_event_flags_dispatch` |
| 0x800 | clocks de reintento RX / pin13 | `app_rx_ctx_state_poll_loop` (SSI) |
| 0x8000 | `app_slot_poll_post_event_8000` | `app_epd_show_selected_image` (refresco e-paper) |
| 0x80 | recepción de parámetros/config | `app_slot_poll_post_event_8000` |
| 0x2000 | `app_cmd_h20_image_block_store` / `app_image_header_handle_pkt` | `app_ota_image_verify_and_reset` (OTA: CRC16 + MD5 + ids → registro 0x1D600 + reset) |
| 0x400 | `app_msg_copy26_post_event` | `prepare_copy_flashmem` |
| 0x20 | escritura de slots NV / cmd 13 | `app_factory_reset_state` |
| 0x10000 | `app_pkt_copy_11b_post_event_10000` | `app_rf_set_chan0_then_sleep` |
| 0x20000 | aplicación de configuración | `app_cfg_save_with_crc` |
| 0x40 | `app_cmd_h40_data_chunk_store` (guarda chunk 20 B) | `app_nv_slot_prepare_and_load_cfg` |
| 0x1000 | `app_clock_cb_cmd5a_mode_post_or_stop` si `g_clk_state_mode`==1 | **ninguno — código muerto** (el modo 1 nunca se escribe; alta) |
| 0x100 | nadie | `nullsub_7` (handler vaciado) |

---

## 7. Camino RF (protocolo propietario)

- **Dual-PHY** vía `rf_reopen_by_phy_mode` (cierra y reabre el driver):
  - Modos 0/1: **2-FSK** (`rf_open_prop_fsk`, `CMD_PROP_RADIO_SETUP`, desv. 186 kHz,
    100/500 kbaud, parche `rf_patch_cpe_genfsk`).
  - Modos 2/3: **BLE5 PHY 1M/2M** (`rf_open_ble5_phy`, `CMD_BLE5_RADIO_SETUP` 0x1820,
    parche `rf_patch_cpe_bt5`).
  - En ambos, RFC_GPO0/1 → DIO28/29 (probable control PA/LNA).
- **Frecuencia/potencia** (`rf_set_phy_mode_freq_txpower`): `CMD_FS` con freq = 2400 + canal/2
  MHz. Potencia desde `g_rf_tx_power_table` (37 entradas dBm→registro). **El heartbeat/uplink de la
  etiqueta sale en 2401 MHz (canal 2)** — confirmado por captura SDR; el 2487 MHz (canal 174) del
  volcado es el **canal de datos** gateway→tag que el propio heartbeat anuncia (ver §7.1).
- **Direccionamiento por sync word:** identidad del nodo en `g_node_radio_ids` (`0x200029E8`);
  la sync word TX/RX se toma de ahí con bswap.
- **RX** (`rf_rx_adv_wait_pkt`): `CMD_PROP_RX_ADV` (o `PROP_RX` en BLE) con endTime; espera en
  el Mailbox. Callback `rf_rx_cb_post_mailbox` postea `{2,3}` en RxEntryDone; el timeout postea
  `{1,2}`. Copia la entrada de `g_rf_rx_data_queue`.
- **TX** (`rf_tx_run_by_mode`): `CMD_PROP_TX_ADV` / `PROP_TX` vía `RF_runScheduleCmd`; paquetes
  de 26 B con CRC.
- `RFC_CPE0_IRQHandler` es el `hwiCpe0` estándar; la lógica propia entra solo por el callback,
  que alimenta el Mailbox.

### 7.1 Trama de heartbeat / uplink (decodificada de capturas SDR reales, 2026-11-16)

Parámetros de capa física **medidos del aire** (HackRF, recepción pasiva de un *heartbeat*), que
confirman la deducción estática: **2401 MHz**, 2-GFSK **100 kbaud**, MSB-first, polaridad normal;
preámbulo `AA AA AA AA` (4 B); **sync word `0x52567853`** (= `g_node_radio_ids[2:6]`, Hamming 0/32);
**sin whitening**. La trama on-air tras el sync son **28 B** = 24 B de campos + **CRC software** `[24:26]`
+ **CRC del radio** `[26:28]`. El CRC del radio es **CRC-16/AUG-CCITT** (poly `0x1021`, init `0x1D0F`,
big-endian) sobre `[0:26]`, **verificado 4/4** en heartbeats de varias etiquetas.

El emisor es `app_rf_adv_burst_or_sync_step` (0x71BC, evento 0x4): cada 4º ciclo manda un **0x84**
(cfg de pantalla, `epd_rf_send_screen_cfg_pkt_repeat` 0x4404), el resto **0x81**
(`rf_tx_beacon_pkt26_repeat` 0x3FC8).

**CTRL 0x81 — heartbeat normal** (confirmado en el aire):

| Off | Campo | Fuente |
|----|-------|--------|
| `[0]` | CTRL = `0x81` | — |
| `[1:4]` | Wakeup ID (3 B) | `g_node_radio_ids` |
| `[4:8]` | ESL ID / RFID (4 B) | `g_node_radio_ids` |
| `[8] [9] [10]` | Wakeup / Group / Data channel (iguales) | `freq = 2400 + ch/2`; p.ej. `0xAE`=174→2487 MHz |
| `[11]` | Netmask | — |
| `[12]` | **ESL Info** (bitfield): b0-2 batería · b5 cifrado-on · b6 `(sel>>4)&1` · b3/b7 flags | `g_battery_level`, `g_aes_key_sel` |
| `[13:17]` | Display ID (4 B) | — |
| `[17]` | `0x10` const | config de display |
| `[18]` | Temperatura | `epd_temperature_byte_low` |
| `[19]` | versión (`0x19`=25; otro modelo `0x29`) | — |
| `[20]` | reservado `0x00` | — |
| `[21]` `[22:24]` | bitfield `0x34` + reservado `00 00` | — |
| `[24:26]` | CRC16 **sw salado**: `crc16_ccitt(0,[0:24])` + `g_node_radio_ids+14` | — |
| `[26:28]` | CRC16 **radio** AUG-CCITT (`0x1D0F`) sobre `[0:26]` | — |

**CTRL 0x84 — cfg de pantalla / "table heartbeat"** (derivado del firmware; no capturado esta sesión,
se emite ~1/4 ciclos y en cierto estado):

| Off | Campo | Fuente |
|----|-------|--------|
| `[0]` | CTRL = `0x84` | — |
| `[1:5]` | Product/Node ID (4 B) | `g_node_radio_ids+11` |
| `[5:7]` | width (u16) = 122 | `EPD_Screen_config.width` |
| `[7:9]` | height (u16) = 250 | `EPD_Screen_config.height` |
| `[9]` | direction | `EPD_Screen_config._direction` |
| `[10] [11:13]` | `=4` · `=56` const | — |
| `[13:15]` | num_pages (páginas de 20 B; ×2 si `EPD_type==2`) | tamaño framebuffer |
| `[15]` | page_size (20 / 40 type2 / 60 si direction==1) | — |
| `[16] [17:19] [19] [20:22]` | `=1` · y_counter · flag(8/0) · `=800` | `EPD_Screen_config.y_counter` |
| `[22:24]` | reservado | — |
| `[24:26]` | CRC16 sw = `crc16_ccitt(0,[0:24])` (**no salado**, a diferencia del 0x81) | — |
| `[26:28]` | CRC16 radio AUG-CCITT (`0x1D0F`) | — |

Método de captura en [`rf-capture-findings.md`](rf-capture-findings.md); detalle en los comentarios de
función del IDB (`rf_tx_beacon_pkt26_repeat` 0x3FC8, `epd_rf_send_screen_cfg_pkt_repeat` 0x4404).

---

## 8. Máquina de estados del protocolo

`app_proto_state_machine`. Tabla de handlers en **`g_proto_handler_table` (0x7CC)**, 19
entradas, seleccionadas por `ctx->handler_idx`. Contexto en **`g_proto_ctx` (0x20002C0B)**,
struct `proto_ctx_t` {handler_idx, last_handler_idx, prev_state, state, next_state}.

Entrada por evento 0x8. Arranque según `g_proto_wake_mode`: 7→8, 25→26, 28→29, otro→4. Fin en
estado 36. Tiempos en ticks de 10 µs (n×1000 ticks = n×10 ms).

| Estado | Qué hace | Paquete | Transición |
|--------|----------|---------|------------|
| 3/7/25/28 | Fija modo de escucha (cada uno despierta con un reloj) | — | → 36 (dormir) |
| 4 | Modo 3 (escuchar beacon) | — | → 5 |
| 5 | RX beacon, dir. de grupo, 4 ms | 6 B + RSSI | timeout→36; ok: guarda RSSI (media recortada /10), índice por bits 7:5 → 6 |
| 6 | Handler de beacon (índices 0–8) | — | ver tabla beacons |
| 8 | Arma timeout 2.5 ms | — | → 9 |
| 9 | Poll: si contador > máx → 4; si no RX unicast 2.5 ms | 2 B | timeout→5; 0xA0→sleep (n−2)×10 ms →12; otro→9 |
| 12 | Arma timeout 1 s | — | → 13 |
| 13 | Apertura de sesión, RX unicast | 26 B, 0xC0, CRC26 | CRC/tipo malo→13; nodo (id%160) en máscara → chan sesión=pkt[1] →16; no sel./timeout→28/7/3 |
| 14 | Arma timeout 1 s | — | → 15 |
| 15 | Aviso OTA, RX de grupo | 26 B, CRC, lista ids 4 B | timeout→3; CRC malo→15; nodo en lista → borra flash si cambia versión, espera hasta hora →19; si no →36 |
| 16→17 | RX de sesión (canal sesión, timeout N s) | 26 B; 0x60/0x80/0xE0 en claro, resto AES-128 (bloque 16 B) + CRC | timeout→36; falla AES→status 102→17; CRC ok→índice por tipo→18; CRC malo→17 |
| 18 | Handler de sesión (índices 9–18) | — | → 17, 22 o 3/7/28 |
| 19→20 | Bloque de imagen, RX de grupo | 26 B, tipo 0x20, AES+CRC | timeout→36; otro/fallo→20; ok→21 |
| 21 | `app_cmd_h20_image_block_store`: escribe 20 B en flash desde 0xF000; al completar postea 0x2000 (OTA) | — | → 20 |
| 22 | Construye respuesta según `g_proto_resp_cmd` | 26 B | → 24 (o 16/17 si no hay respuesta) |
| 24 | Espera 0.8 ms y TX; retransmisión idéntica → sube potencia | TX 26 B | → 17 |
| 26/27 | Poll alternativo (pulsador): RX 2 B dir. alt, 4 ms, máx 10 | 2 B | 0xA0→sleep→12; agotado→modo base (8/4); otro→27; timeout→36 |
| 29/30 | Búsqueda de beacon (cuenta atrás): máx 300 o aborto | 6 B | 0x40→sleep→12; agotado→modo base; otro→30; timeout→36 |
| 31→35 | Escaneo dual-PHY: PHY A sonda 4 B+CRC16 + respuestas, luego PHY B, dedup y guardar config | resp. 6 B + 1 B RSSI | → 36 |
| 36 | Arranca reloj del modo, flush NV, sale del bucle | — | fin |

Estados 0–2, 10, 11, 23: **inalcanzables (confirmado, alta)**. Alcanzables = {3–9, 12–22, 24–36}; el único
escritor externo de `ctx->state` es `app_proto_run_from_event` (4/8/26/29) y ninguna función que recibe
`ctx` lo usa. No tienen `case` (default → estado 1 → bucle infinito, solo con RAM corrupta).

### Respuestas (estado 22)
Formato: pkt[0]=id nodo, pkt[1]=seq+1, **pkt[4]=resultado** (0x40 OK, si no `g_proto_status`),
**pkt[5]=tipo**, CRC16 en [24]. `g_proto_resp_cmd`: 9 cmd00 → máscara bloques (1); 10 cmdA0 → ACK (2);
11/12 cmd40 chunk / cmd20 → bitmap (4); 13 cmd40 sub13 → ids de 8 slots (3); 14 cmd40 slot_match →
ids + resultado 5/14/25 (5); 17 cmd80 → status (6); 20 cmd60 → info (7) → 21; 16/21 sin respuesta.
Códigos de status: ver comentario de `g_proto_status` en el IDB (>150 transitorios, se borran en el estado 36).

### Handlers de beacon (bits 7:5 de pkt[0])
- `0x00` `app_bcn_h00_set_timing_cfg`: actualiza config de tiempos si CRC16 ok → 36.
- `0x20` `app_bcn_h20_slot_cmd`: comando a nodos de la máscara de slots → 36.
- `0x40` `app_bcn_h40_wake_poll_delayed`: espera → modo poll → 7/4/3.
- `0x60` `app_bcn_h60_poll_now`: poll inmediato → 8.
- `0x80` / `0xE0`: no hacen nada.
- `0xA0` `app_bcn_hA0_scan_wait` → 31 (escaneo).
- `0xC0` `app_bcn_hC0_ota_wake_wait` → 14 (aviso OTA) o 4.
Los handlers con espera la cortan si alguien postea `sem_wake`.

### Handlers de sesión (bits 7:5 de pkt[0])
- `0x00` `app_cmd_h00_cfg11_set_chan0`: postea evento 0x10000.
- `0x20` `app_cmd_h20_image_block_first`.
- `0x40` según subtipo: `app_cmd_h40_data_chunk_store` (chunk 20 B, postea 0x40),
  `app_cmd_h40_post_ev20`, `app_cmd_h40_slot_match`.
- `0x60` `app_cmd_h60_query_resp`: pide respuesta → 22.
- `0x80` `app_cmd_h80_params`.
- `0xA0` `app_cmd_hA0_msg26_post_ev400`.
- Otro tipo → vuelta al modo de escucha (3/7/28).

---

## 9. Globales clave

- **Protocolo:** `g_proto_ctx` (proto_ctx_t), `g_proto_handler_table` (0x7CC),
  `g_proto_resp_cmd`, `g_proto_status`, `g_proto_wake_mode`/`g_proto_base_wake_mode`.
- **Sesión/OTA/escaneo:** `g_proto_session_chan`, `g_ota_wake_hdr`,
  `g_scan_entry_idx`/`g_scan_rx_count`.
- **RF:** `g_node_radio_ids` (0x200029E8), `g_rf_tx_power_table` (37), `g_rf_rx_data_queue`.
- **RTOS:** `g_app_rtos` (app_rtos_t), `g_clk_proto_timeout`.
- **Otros:** `g_rssi_hist` + índice, `g_tx_power_ramp_idx`.

---

## 10. Pendiente / confianza baja

- Status 3/16: semántica de confianza media. (10/26/27/28 resueltos: pipeline de display, §12.2/12.5.)
- Huérfanos resueltos: `0x5ED0` `app_gfxop14_nfc_record_write_ssi`; `0x1EB08` `bim_ext_flash_open` (BIM en 0x1E000).
- BIM: semántica de DIO2 (strap) y de quién escribe el marcador `0x1DA40` (fw de test, no presente en el dump): confianza media.
- Bucket `_lowconf`: funciones revisadas aún sin resolver (barrido final pendiente con este contexto).
- Tipo `rfc_CMD_BLE5_RADIO_SETUP_t` por añadir al til.
- Pipeline de imagen de display (panel SSD1675B, slots, comando RF 0x40/opcodes gfx): **resuelto**, ver §12.
- Conclusión "ESL": confianza alta por el conjunto (e-paper + OTA cifrado + protocolo de grupo),
  marca identificada en el BIM: **Hanshow** (cadena `"hanshow test"`, `0x1F524`); modelo sin identificar.

---

## 11. BIM / arranque (Fase C)

El **BIM** (Boot Image Manager) es una imagen separada en `0x1E000`–`0x1F5xx`. CCFG
`IMAGE_VALID_CONF` = `0x1E000`, así que la ROM de arranque salta a **su** vector table
(`g_bim_vectors`), no a la de la app. Es la **raíz del arranque**. Lo compilaron a partir del
BIM de ejemplo de TI (tabla `ExtFlash_*`, pines de LaunchPad) y le añadieron lógica de Hanshow.
RAM: el BIM reutiliza `0x20000000`+ (selector de ruta en `0x20000000`, registro en `0x20000001`,
buffer de 4 KB en `0x20000014`, buffer de relectura en `0x20001014`); esas direcciones tienen
nombres de la app (`g_hwi_ram_vectors`…) porque los dos comparten la RAM.

### 11.1 Flujo (confianza alta)

```
bim_reset_handler (0x1F264, _c_int00)
  → bim_sys_device_init (chip-id CC2640R2 o cuelga, SetupTrimDevice, caché)
  → bim_ti_auto_init (cinit) → bim_args_main → bim_main (0x1F294)
      → bim_hal_gpio_power_on
      → bim_boot_decide_and_jump (0x1E390)
      → [si vuelve] bim_power_down_deep_sleep → bim_crt_exit (halt)
```

`bim_boot_decide_and_jump`, con `tag` = flash `0x10000` == `"hanshow test"`, `dio2` = DIO2 leído
con pull-up, `mk` = `0x1DA40` == `0x40`:

| Condición | Acción |
|---|---|
| tag && (!dio2 \|\| !mk) | salta al **fw de test de fábrica** en `0xF000` |
| tag && dio2 && mk | borra staging `0xF000`+`0xC000` y sigue al camino normal |
| !tag && !dio2 | no arranca (vuelve → deep sleep / halt) |
| normal, registro `0x1D600` con magic `0x66886688` y la ruta abre | `bim_image_apply_pending` → close → ret 0/2 → **SYSRESET**; 5/9 → halt |
| normal, sin registro pendiente | `bim_jump_to_image(0x0)`: SP=[0], PC=[4] → app |

El salto (`bim_jump_to_image`, `0x1F2CE`) carga SP y PC de la vector table de destino.
Vectores del BIM: NMI → `bim_nmi_hang`, HardFault → `bim_hardfault_hang`, el resto →
`bim_default_isr_hang`.

### 11.2 Modelo de validación (crítico)

| Comprobación | Dónde | Qué es | Confianza |
|---|---|---|---|
| CRC16-CCITT del payload vs `rec.crc16` | BIM `bim_image_apply_pending` | integridad; el CRC viene del propio paquete | alta |
| Relectura + CRC16 de lo copiado | BIM `bim_image_copy_verify` | verificación de escritura | alta |
| magic `0x66886688` (pendiente) / `0x99779977` (aplicado) | registro en `0x1D600` | máquina de estados de un solo uso | alta |
| CRC16 de la página NV (`0x1DFFE`) | `bim_nv_page_rmw_crc_write` | integridad de la página | alta |
| MD5 de `0xF010`…fin (digest en `0xF000`) | **app** `app_ota_image_verify_and_reset` | hash **sin clave** = integridad | alta |
| Lista de ids del nodo en el paquete, tipo ≠ 25 | app | destino, no autenticidad | media |
| AES-128 de los bloques en RF | app (antes de `app_cmd_h20`) | confidencialidad del transporte; la clave sale de `g_aes_key_sel` (provisionada por RF) | media |

**No hay verificación criptográfica de autenticidad** (ni firma, ni MAC, ni versión/anti-rollback)
en ningún punto de la cadena. Los nombres anteriores eran engañosos:
`app_flash_signature_check` no comprueba ninguna firma (solo carga el registro y mira el
magic, ahora `bim_ota_record_load_is_pending`), y el "marcador 0x40" no tiene que ver con la
OTA (es el marcador de test superado, `bim_factory_test_passed_marker`).
**Sí se puede arrancar una imagen no firmada:** basta un paquete con MD5/CRC correctos,
calculables por cualquiera, y la lista de ids que incluya el nodo. La única barrera es la
clave AES de transporte. Además el BIM **no acota `dst`/`len`**: copia donde diga el registro,
y corre antes de que la app active `hal_flash_write_protect_17_sectors` (esa protección es
volátil). Un registro malicioso podría sobrescribir el BIM o el CCFG.
Superficie física: CCFG con **ROM bootloader serie habilitado** (`BL_CONFIG`=0xC5FE0FC5,
backdoor DIO15 activo bajo), **DAP/JTAG de la CPU habilitado** (`TAP_DAP_0`=0xFFC500C5),
`CCFG_PROT` = todo 1 (sin protección de escritura persistente) y chip erase permitido.

### 11.3 Flujo real de aplicación de la OTA (resuelve el hueco 0xF000 / flash externa)

La imagen **nunca pasa por flash externa** en este equipo.

1. **App, estado 21** (`app_cmd_h20_image_block_store`): bloques de 20 B ya descifrados →
   flash **interna** `0xF000 + 20·(idx-1)` con bitmap de recibidos. Si cambia la versión
   (`pkt[0]&0x1F`) borra staging (`hal_flash_erase_image_region`, `0xF000`–`0x1CFFF`).
   Al completar → evento `0x2000`.
2. **App, evento 0x2000** (`app_ota_image_verify_and_reset`, `0x4948`). Formato del paquete:
   `0xF000` MD5[16] · `+0x12` flag · `+0x13` tipo · `+0x14` N · `0xF015` ids[4N] ·
   `0xF015+4N` {dst u32, ? u32, len u32, crc16 u16} · `0xF023+4N` payload.
   Comprueba ids + MD5 → escribe `bim_ota_record_t` en `0x1D600`
   `{crc16, 0x66886688, src=0xF023+4N, dst, len, flag}` → `sys_system_reset_irq_disabled`.
   Si algo falla, borra staging.
3. **BIM tras el reset**: registro pendiente → ruta por bit24 de `0x1FF66` (bloque de
   identidad; aquí 0 = interna) → CRC16 del payload → borra `[dst,len)` y copia en bloques de
   4 KB con relectura (hasta 5 intentos) → magic `0x99779977` → SYSRESET. Con CRC malo borra el
   origen, marca como aplicado y resetea. En el siguiente arranque no hay pendiente → salta a `0x0`.

`g_bim_img_route_table` (`0x1F534`, `bim_img_route_t[2]` =
{src_ops, dst_erase, dst_write, dst_read, rec}): [0] interna→interna (`g_bim_int_flash_ops`
`0x1F574`), [1] SPI externa→interna (`g_bim_ext_flash_ops` `0x1F55C`). La ruta [1] está
**muerta de facto**: el selector vale 0, y aunque valiera 1, `bim_image_route_select_open`
hace close y devuelve fallo tras un open correcto (confianza alta, por disasm).

### 11.4 Flash externa (código de TI sin usar)

`g_bim_ext_flash_ops`: open `bim_ext_flash_open` (0xAB release-PD, verifyPart), write
`bim_ext_flash_write` (0x02, páginas de 256 B), read `bim_ext_flash_read` (0x03), erase
`bim_ext_flash_erase` (0x20, 4 KB), verifyPart `bim_ext_flash_verify_part` (0x90 REMS),
close `bim_ext_flash_close` (0xB9 deep-PD + apaga SSI0). SSI0 a 4 MHz, MISO=DIO8,
MOSI=DIO9, CLK=DIO10, **CS=DIO20** por GPIO. Es exactamente la LaunchPad CC2640R2
(MX25R8035F); no se puede saber si el chip está poblado en la etiqueta, y ninguna ruta lo usa.
**Corrección:** `setpin_EPD_POWER_ON_to_ON/OFF` (DIO20) estaba mal nombrado. Es el CS de esa
flash: ahora `bim_ext_flash_cs_deassert/assert`, y solo lo llaman funciones `bim_ext_flash_*`.
El CS por **DIO4** de `hal_ssi1_cmd80_write_buf` es **otro periférico** (SSI1 de la app,
usado por la sesión NFC T4T). No tiene relación con el BIM.

### 11.5 Globales y tipos del BIM

`g_bim_vectors` (0x1E000), `g_bim_test_fw_tag` (0x1F524), `g_bim_img_route_table`/
`g_bim_img_route_ext` (0x1F534/0x1F548), `g_bim_int_flash_ops` (0x1F574),
`g_bim_ext_flash_ops` (0x1F55C), `g_bim_ext_flash_cmds` (0x1F58C),
`g_bim_cinit_handler_table` (0x1F5A4), `g_nv_ota_pending_record` (0x1D600,
`bim_ota_record_t`), `g_nv_factory_test_marker` (0x1DA40), `g_staging_test_fw_tag_slot`
(0x10000). Tipos nuevos: `bim_ota_record_t` (19 B packed), `bim_flash_ops_t`, `bim_img_route_t`.

---

## 12. Pipeline de imagen de display (e-paper)

Documenta el camino completo de una imagen de pantalla: del aire al slot y del slot al panel.
Panel: **DKE 2.13" negro/rojo/blanco, controlador SSD1675B** (familia SSD16xx). Resolución
**fija 122×250** (`g_epd_default_res_table` 0xE044; ver §12.4), 2 planos (BW + rojo).
**(Confianza alta: el firmware usa los enums `SSD1675B_CMD_*`.)**

### 12.1 Capa física — SPI bit-bang (no SSI1)

El driver NO usa el SSI por hardware: `DEV_SPI_WriteByte` saca 8 bits **MSB-first** toggleando
GPIO. `EPD_SSD_SendCommand` (DC=0) / `EPD_SSD_SendData` (DC=1) bajan y suben CS por byte.

| Señal | DIO | Notas |
|-------|-----|-------|
| CS | 12 | activo bajo |
| DC | 11 | 0 = comando, 1 = dato |
| RST | 10 | |
| BUSY | 9 | ocupado = 1; `EPD_SSD_WaitBusy` espera a 0 |
| CLK/SCK | 18 | |
| SDA/MOSI | 19 | bidireccional (lectura de temperatura del panel) |
| BS1 | 8 | = 0 → selección SPI 4 hilos |
| NC | 7 | pin 1 del panel, sin conectar |

### 12.2 Render — `app_epd_show_selected_image` (0x7EE4, evento 0x8000)

Selecciona slot: `off_7F60+3` = seleccionado, `+2` = mostrado; si cambian, recarga config.
`get_graphics_buffer(entry.buffer_id)` → dirección física del plano; si `NULL` → `g_proto_status=2`.
Luego `epd_refresh_display_sequence` ejecuta listas de índices sobre la tabla de funciones 0xE118:

| Lista | Índices | Acción (comandos SSD1675B) |
|-------|---------|----------------------------|
| init | `[0,1,2,3,4]` | reset pines → pulso RST → `0x12` soft reset → waitBusy → `EPD_SSD_Init` |
| carga BW | `[5,6]` | `0x4E/0x4F` contadores RAM → **`0x24`** (RAM negro) + datos |
| carga rojo | `[7,8]` | `0x4E/0x4F` → **`0x26`** (RAM rojo) + datos **invertidos** (`^0xFF`) |
| update+sleep | `[9,3,10,11,13]` | `0x22`(0xC7)+`0x20` activar → waitBusy → `0x10` deep sleep → disable pines → delay |

`EPD_SSD_Init`: `0x74/0x7E` analog/digital block, `0x2C` VCOM, `0x0C` booster,
`0x01` driver output (**0xF9 → 250 líneas**), `0x11` data entry, `0x18` temp, `0x44/0x45`
ventana RAM, `0x3C` border, `0x22`+`0x20` carga LUT-desde-OTP (según temperatura), `0x21`.

**Status de error (todos → `g_proto_status` 0x2000410C):**
- `2` — buffer de slot nulo (`app_epd_show_selected_image`).
- `10` — BUSY no bajó tras el update (`EPD_status & 4`, en `epd_refresh_display_sequence`).
- `26` — tipo/modo incompatible: `EPD_type==1 && mode==1` (`epd_image_load_xor_verify_crc`).
- `28` — magic de arranque del panel no coincide (`epd_refresh_display_sequence`).

### 12.3 Almacén de slots — `epd_image_slot_table_init` (0x52D8)

**7 slots** (`0xE000 / (buffer 0x1000 × factor 2)`; EPD_type=2 → 2 planos → factor 2),
base `0xF000`, stride `0x2000`: buffer_id 0→`0xF000`, 1→`0x11000`, 2→`0x13000`, 3→`0x15000`,
4→`0x17000`, 5→`0x19000`, 6→`0x1B000`. En el dump solo 0 y 3 ocupados (`state=2`).

Tabla en RAM `g_image_slot_table` (0x20003FC1), entradas de 10 B **`img_slot_entry_t`**:
`{type:u8, buffer_id:u8, crc16:u16, state:u8(2=válida), mode:u8, gfx_buf:u32*}`. Los **6
primeros bytes** (`img_slot_hdr_t`) se persisten al inicio del slot en flash; `gfx_buf` (+6)
es solo RAM. Layout en flash de cada slot: `[6 B cabecera][plano BW][plano rojo (invertido)]`.

### 12.4 Selección de panel en runtime (no afecta a la resolución)

`setup_EPD_Screen(config16)` toma la palabra de config del bloque de identidad de fábrica
(`g_node_radio_ids+0x18` = `0x52B3` en el dump; espejo flash 0x1D018/0x1FF68). Solo selecciona
**bit12=direction, bits13-15=EPD_type** (1=BW, 2/3=BW+rojo), **bits8-11=high_y**. width/height
se copian de `g_epd_default_res_table` (**FIJO 122×250**). `EPD_SSD_Init` usa constantes fijas
(0xF9=250 líneas), no lee la config. **Conclusión: la resolución NO es seleccionable en runtime.**

### 12.5 Del aire al slot — `app_cmd_h40_data_chunk_store` (0x3CAC)

La imagen de display viaja en la **sesión RF tipo `0x40` / sub-11** (`g_proto_handler_table`
idx 11). Flujo:

1. **cmd 0x40** acumula chunks de 20 B (índice 14 b, bitmap ≤6000) en RAM (0x1800 B) / NV y
   postea el **evento 0x40**.

   **Layout de trama (reversado a byte, 2026-11-13).** El handler hace `memcpy(local, a1, 0x1A)`
   sobre la trama de sesión de 26 B **ya descifrada** (la puerta AES del estado 17 valida y retira
   el CRC16 antes de despachar). Campos:

   ```
   [0]      type = 0x40 | subtype   (subtype = bits 0..4; DEBE ser != 0, si no -> no-op/return 17)
   [1..2]   uint16 LE "idxword":
              flag  = idxword >> 14     (util_is_zero_or_three: solo 0 o 3; otro -> no-op)
              index = idxword & 0x3FFF  (1-based, 1..6000=0x1770; >6000 -> g_proto_status=19)
              flag == 0 -> chunk intermedio
              flag == 3 -> ÚLTIMO chunk: además guarda el total en word_20002C1A
   [3]      hueco (no se usa como dato)
   [4..24)  20 B de datos del chunk  ->  buffer gfx en RAM a offset 20*(index-1),
            o a NV vía nv_buf_write_clamped(slot, 20*index-20, src, 20) para imágenes grandes
   [24..26) cola (bytes del CRC16 de sesión, ya consumido en la puerta AES)
   ```

   Es decir: el índice de 14 b **no lleva longitud por chunk** (siempre 20 B); el emisor envía
   `ceil(len_buffer/20)` chunks consecutivos (index 1..N), poniendo `flag=3` solo en el último.
   Tras almacenar, `Event_post(bits=0x40)`. El buffer reensamblado (≤0x1800 B) es el **stream de
   opcodes gfx** (cabecera RX de 19 B + planos) que interpreta la etapa 4.
2. **Evt 0x40** → `app_evt_40_nv_slot_prepare_and_load_cfg` (0x8868): escribe el buffer a un
   slot NV y lo interpreta como flujo de opcodes gfx (`app_gfx_buffer_exec_cmds`,
   `g_gfx_opcode_table` 0x8AC).
3. **Opcode 3** (1 pieza) / **15** (multi-chunk) → `app_img_single/chunked_rx_store_to_nv`:
   **gzip** opcional (flag bit4 de la cabecera RX de 19 B; `g_proto_status=27` si falla) →
   CRC16 → `epd_image_load_xor_verify_crc` (XOR delta según modo) → `nv_image_slot_store_new`
   (cabecera 6 B + planos al slot de display).

   **Cabecera RX de 19 B — campos por opcode** (reversado a byte; ambos leen `[0..19)` con
   `gfx_buffer_write_clamped(buf, off, hdr, 0x13)`; devuelven `v_adv + 5` como avance del intérprete):

   | Offset | opcode 3 (`app_img_single_rx_store_to_nv` 0x414C) | opcode 15 (`app_img_chunked_rx_store_to_nv` 0x2C7C) |
   |--------|---|---|
   | `[0]`      | opcode = 3 | opcode = 15 |
   | `[1..5)`   | `v17` = `len`+14 (int32) | `v24` (int32) base de avance |
   | `[5]`      | slot/imagen id | slot/imagen id |
   | `[6]`      | slot id (release) | slot id (release) |
   | `[7]`      | flags: bit4 gzip, nibble bajo = modo (0 fresh) | flags: nibble bajo = modo (0 fresh+release) |
   | `[11..13)` | CRC16 de imagen (ver abajo) | `v28` = tamaño total esperado (se compara al cierre) |
   | `[13..17)` | `len` (uint32) de la imagen | — |
   | `[17]`     | CRC16 gzip (uint16, solo ruta gzip) | `v29` = **nº de sub-chunks** |
   | `[18]`     | ″ | `v30` = multiplicador de offset de imagen |

   - **Opcode 3 (1 pieza):** tras la cabecera van `len` bytes de plano (o un stream gzip de
     `v17-14` bytes). En panel `EPD_type=2` modo 0 el CRC **se guarda, no se compara** (F-11).
   - **Opcode 15 (multi-chunk):** tras la cabecera vienen **`v29` sub-chunks**, cada uno
     `[sub-cab 10 B][datos]`. Sub-cabecera: `[0..4)` `len` (uint32), `[4..6)` CRC16 (uint16),
     `[6..10)` `v33` (int32; **bit de signo = gzip**, magnitud = longitud comprimida). Cada sub-chunk
     se descomprime (si gzip) y **su CRC16 SÍ se verifica** (`crc16_ccitt(0,datos,len) != crc16` →
     `status=27`); se carga en el offset de imagen `(i*v30)<<9` vía `epd_image_chunk_load_xor_crc` +
     `nv_image_slot_write_chunk`. Es decir, el **chunked verifica integridad por chunk**, mientras que
     el **single/full de un panel type-2 no compara CRC** — la laguna de F-11 es específica del opcode 3.
     En ninguno de los dos hay firma/MAC: la autenticidad sigue dependiendo solo de la clave de
     transporte (§12.6 etapa 2).

**gzip** se descomprime **al procesar el opcode** (tras ensamblar los chunks), no por chunk ni
en el render.

**Distinción por opcode** (en `g_gfx_opcode_table`): `3`/`15` = imagen de display; `8` = cfg21;
`17` = TLV cfg; `10`/`11` = guardar clave AES; `12`/`13` = borrar clave AES; `14` = registro NFC;
`16` = reset a defaults. El **OTA de firmware es una vía distinta** (cmd `0x20`, estado 21 de la
FSM, evento `0x2000`), no pasa por este interpretador.

**Globales/tipos nuevos:** `g_gfx_opcode_table` (0x8AC), `g_image_slot_table` (0x20003FC1),
`g_epd_default_res_table` (0xE044); tipos `img_slot_entry_t` (10 B), `img_slot_hdr_t` (6 B).

### 12.6 Camino de entrega end-to-end (de la radio al panel)

Consolidación del flujo completo para actualizar lo que muestra la pantalla. Es la **única**
vía de inyección de imagen nueva (ver 12.6.1 para por qué no hay otra).

| # | Etapa | Función / estado | Gate |
|---|-------|------------------|------|
| 1 | Enganche de radio | FSM estados 5→8/9→12/13 (beacon 6B → poll 2B → apertura sesión 26B `0xC0`+CRC+**bit nodo = id%160**) | PHY+canal+**sync word** del nodo (`g_node_radio_ids` 0x200029E8) |
| 2 | **Puerta AES** | FSM estado 17: `dst[0]&0xE0` clasifica; `0x60/0x80/0xE0` en claro, **`0x40` (imagen) y resto → `app_aes_block16_session_by_keysel` (AES-128)** → CRC16 → dispatch | **clave de transporte** (nibble selector de ranura). Fallo → `status=102` |
| 3 | Acumulación chunks | `app_cmd_h40_data_chunk_store` (0x3CAC, handler idx 11, estado 18): chunks 20 B, índice 14 b, bitmap ≤6000 → RAM 0x1800 B/NV → postea **evt 0x40** | — |
| 4 | Interpretación gfx | `app_evt_40_nv_slot_prepare_and_load_cfg` (0x8868) → `app_gfx_buffer_exec_cmds` (0x813C) sobre `g_gfx_opcode_table`; **opcode 3/15** → `app_img_single/chunked_rx_store_to_nv` → gunzip opc. + CRC16 + `epd_image_load_xor_verify_crc` | CRC16 (`status=27` si gunzip falla) |
| 5 | Escritura en slot | `nv_image_slot_store_new` (0x5FBC): slot flash base `0xF000` stride `0x2000` (0‑6); `[6B hdr][plano BW 4000B][plano rojo inv. si type∈{2,3}]` | — |
| 6 | Refresco del panel | **evt 0x8000** → `app_epd_show_selected_image` (0x7EE4) → `epd_refresh_display_sequence` (0x4E50): comandos SSD1675B por GPIO bit-bang (ver 12.1/12.2) | — |

**Encuadre de la trama de sesión on-air (26 B, reversado a byte 2026-11-13).** Confirmado en la FSM
(`app_proto_state_machine` 0x1556) y `check_crcs` (0xB52E):

```
[0..8)   EN CLARO  — incluye clase [0] (bits7:5 clasifican; 0x40=imagen) e índice de chunk [1..2]
[8..24)  CIFRADO   — un único bloque AES-128-ECB (app_aes_block16_session_by_keysel descifra
                     16 B in-place; el bloque está en dst+8). Clase 0x40/resto → cifrado; 0x60/0x80/0xE0 claro
[24..26) EN CLARO  — CRC16 (LE)
```

El CRC16 se valida **tras** descifrar: `crc = crc16_ccitt(0, frame, 24)` y luego
`crc = crc16_ccitt(crc, salt, 4)`, comparado con `frame[24..26)`. El **`salt` de 4 B** sale de
`g_node_radio_ids + 7` (0x200029EF; en este dump `81 09 66 00`) → es la **identidad de nodo**, no una
clave: el CRC de sesión queda "salado" con la id del nodo (otro nodo calcularía otro CRC). Implicación:
para forjar una trama de sesión válida hacen falta (a) la clave de transporte del slot y (b) los 4 B de
id de nodo — ambos presentes/por defecto en una unidad de laboratorio no provisionada.

**En firmware NO provisionado:** la puerta AES (etapa 2) sigue activa pero las 4 ranuras de clave
valen `0xFF` (valor por defecto **conocido**) → el AES deja de ser barrera. La identidad de fábrica
(sync word / id de nodo) y los slots **sí** están presentes en el dump; las claves no. **No hay
firma** en ninguna etapa (integridad solo por CRC16; MD5 en la vía OTA). En provisionado la clave es
secreta — de ahí que **F-09** (filtración de la clave por NFC) sea el pivote de la cadena.

**Nota:** no confundir con la vía de **firmware** (comando `0x20`, estado 21 de la FSM, evento
`0x2000`, staging `0xF000` + registro `0x1D600` → BIM; §11.3). Son dos canales distintos.

#### 12.6.1 ¿Otros caminos para actualizar la imagen? (NFC incluido) — NO

Verificado por grafo de llamadas y posters de evento:

- **El store de imagen es estructuralmente único:** `nv_image_slot_store_new` ← solo
  `app_img_single/chunked_rx_store_to_nv` ← solo la tabla `g_gfx_opcode_table` ← solo
  `app_gfx_buffer_exec_cmds` ← solo `app_evt_40_nv_slot_prepare_and_load_cfg` ← **solo el evento
  0x40 (RF)**. No hay otra entrada.
- **El refresco es único:** `app_epd_show_selected_image` ← solo `app_main_task_fxn` por **evento
  0x8000**. Lo postean callbacks de reloj/poll, el botón y opcodes gfx — **ninguno NFC**.
- **Ninguna función `nfc_*` postea eventos** (ni 0x40 ni 0x8000) ni llama al store/intérprete/refresco.
- **El UPDATE BINARY de NFC (F-10)** escribe en GPRAM `0x11000000` (tabla de escaneo/CACHE), **no**
  en los slots de display (flash `0xF000`), que es de donde `epd_refresh_display_sequence` lee los
  planos. No hay solape con el framebuffer.
- **La vía NFC→gfx es de salida, no de entrada:** el opcode gfx **14** (`nfc_ndef_record_write`)
  empuja un NDEF *hacia* el tag; el dispatch NFC (`nfc_cmd_dispatch_aes_auth`, cmds 129‑134) solo
  **relaya a RF** (paquetes tipo 0x70). Nada de eso alcanza el pipeline de pantalla.

**Conclusión:** la imagen de la EPD **solo** se actualiza por la vía RF de sesión (clase `0x40`).
**NFC no tiene camino** para cambiar la pantalla. El único atajo local es el **botón** (DIO21), que
puede conmutar *entre slots ya almacenados* (cambia el seleccionado/mostrado) pero **no inyecta
contenido nuevo**.

## 13. Subsistema NFC (frontend SPI, emulación Type-4 Tag)

El NFC da el "toque para configurar/leer" de la etiqueta. Es un **frontend/tag NFC externo**
gobernado por el MCU sobre **SSI1 (SPI)**; el MCU implementa la pila de aplicación (NDEF + T4T).

### 13.1 Capa física — SSI1 / SPI (no I2C)

No existe **ninguna** referencia a la base I2C (`0x40002000`) en toda la app: la ruta I2C queda
descartada. SSI1 se usa **exclusivamente** para el NFC (el EPD va por bit-bang en DIO18/19).

| Señal | Pin | Nota |
|-------|-----|------|
| MOSI / TX | DIO5 | `IOC_PORT_MCU_SSI1_TX` |
| MISO / RX | DIO16 | `IOC_PORT_MCU_SSI1_RX` |
| CLK | DIO6 | `IOC_PORT_MCU_SSI1_CLK` |
| **CS / FSS** | **DIO4** | **GPIO software** (FSS HW = −1), activo en bajo |

- Base SSI1 `0x40008000`, maestro, **4 MHz** (`0x3D0900`), 8 bits, MSB-first.
- Init: `nfc_ssi1_master_init` (0x6E2C) + `hal_ssi_pins_ioc_configure(0x40008000,16,5,-1,6)`.

### 13.2 Firma de comandos del chip (`nfc_*`)

Todas las transacciones enmarcan CS=DIO4 (bajo→alto). Opcodes observados:

| Opcode | Significado | Función |
|--------|-------------|---------|
| `0xCE, 0x55` | wake / select (frame propio) | `nfc_wake_ce55` (0xD4B8) |
| `0x40 \| A[9:8]`, `A[7:0]`, datos | WRITE MEMORY (dir 10 b, pág. 16 B) | `nfc_mem_write_block`/`_paged` |
| `0x60 \| A[9:8]`, `A[7:0]` + N B | READ MEMORY | `nfc_mem_read` (0xC43C) |
| `0x0n`, valor | WRITE REG n (reg 4←0x55 = disparo TX; init 0x3B5←0xC0) | `nfc_reg_write` (0xCFE4) |
| cmd 7 / cmd 2 | status (bit5=RX listo) / longitud (`&0x3F`) | `nfc_reg_read_nibble` (0xCFC0) |
| `0x80`, datos | cargar FIFO de transmisión | `nfc_tx_fifo_write_cmd80` (0xD49A) |
| `0xA0` + N B | leer FIFO de recepción | `nfc_rx_fifo_read_cmda0` (0xD47C) |

Direcciones de memoria válidas 12..949 (0..11 = CC/lock del tag).

**Chip identificado: Shanghai Fudan Microelectronics FM11NC08** (frontend/tag NFC Type-4 con SPI
y EEPROM). El IDB contiene el enum `FM11NC08_Command` cuyos valores **coinciden exactamente** con
la firma de bus reverseada de forma independiente:

| Opcode (reversado) | FM11NC08_Command | Significado |
|--------------------|------------------|-------------|
| `0x00 \| n` | `FM11NC08_CMD_WRITE_REG` (0x00) | escribir registro n |
| `0x20 \| n` | `FM11NC08_CMD_READ_REG` (0x20) | leer registro n (status/longitud) |
| `0x40 \| A[9:8]` | `FM11NC08_CMD_WRITE_EEPROM` (0x40) | escribir EEPROM (memoria del tag) |
| `0x60 \| A[9:8]` | `FM11NC08_CMD_READ_EEPROM` (0x60) | leer EEPROM |
| `0xCE` | `FM11NC08_CMD_EE_WRITE_ENABLE` (0xCE) | habilitar escritura EEPROM (el "wake 0xCE,0x55") |

FIFO TX `0x80` / RX `0xA0` = comandos de FIFO transparente del mismo chip. **Confianza: alta**
(bus/protocolo + part number). El FM11NC08 es un IC NFC de mercado chino habitual en ESLs, coherente
con Hanshow. *(Antes el part number estaba a confianza media; queda confirmado por el enum
`FM11NC08_Command` del IDB — opcodes 0x00/0x20/0x40/0x60/0xCE — contra la firma reverseada.)*

### 13.3 Escritura del NDEF — `nfc_ndef_record_write` (0x5ED0, opcode gfx 14)

Empaqueta un registro desde el buffer gfx: `[+1]len1, campo1, [+3+len1]len2, campo2` (total ≤800 B),
con CRC16-CCITT de verificación. Reempaqueta en GPRAM+0x800 y lo escribe en la memoria del tag
desde la dirección `0xC` (`nfc_mem_write_paged`) → **contenido NDEF** que lee un móvil
(URL / ID de etiqueta / datos de producto; el payload llega por el stream de opcodes gfx).

### 13.4 Emulación Type-4 Tag — `nfc_t4t_session_loop` (0x18C4, evento 0x800)

El MCU emula un **NFC Type-4 Tag (ISO 7816-4)**: sondea APDUs con `nfc_rx_poll_read_pkt` y atiende
**SELECT (0xA4)**, **READ BINARY (0xB0)** y **UPDATE BINARY (0xD6)**, respondiendo
**SW 0x9000** (OK) / **0x6A82** (no encontrado) por la FIFO de TX. Los comandos propietarios
(tras verificación CRC16) se derivan a `nfc_cmd_dispatch_aes_auth`. Ctx en `g_nfc_session_ctx`
(0x20003C48); buffers de trabajo en GPRAM.

> **⚠ Vulnerabilidad (F-09/F-10 en `security-findings.md`):** READ/UPDATE BINARY usan
> `offset = (P1<<8)+P2` y `len = Lc` **directamente del lector, sin validar contra el tamaño del
> fichero**. READ BINARY (sitio 0x1D34) lee `v6+offset+12` de SRAM y lo emite → **OOB read que
> divulga la clave de transporte** `g_aes_key_sel` @0x20004014 (`P1=3,P2=192`) **sin autenticar**.
> UPDATE BINARY (0x1BA8) escribe en `GPRAM+offset` → corrupción/DoS. Estas operaciones T4T **no**
> pasan por el challenge-response AES (§13.5).

### 13.5 Autenticación AES-128-ECB (challenge-response)

`nfc_cmd_dispatch_aes_auth` (0x2980) gatea un **canal privilegiado de lectura/escritura de datos y
configuración del dispositivo por NFC**, protegido por una clave simétrica:

- **Clave:** `g_nfc_aes_key` @ **0x20004059** = `[1B índice keystore]+[16B AES-128]`. **Dedicada al
  NFC**, 5ª entrada contigua **tras los 4 slots de transporte** (`g_aes_key_sel` @0x20004014).
  Sin aprovisionar en el dump.
- **cmd 2** = GET CHALLENGE (nonce 16 B, estado→2).
- **cmd 8** = VERIFY: el tag calcula `AES-ECB(clave, nonce)` y lo compara (`check_bytes`) con la
  respuesta del lector → estado **1 = autenticado**.
- **cmd 6** = READ/WRITE **sólo autenticado**, cifrando bloques de 16 B. Opera sobre la memoria
  del **chip NFC** (`nfc_mem_read` por SSI1) + buffers GPRAM — **nunca** sobre RAM/NV del MCU.
- **cmd 5** = identidad del tag (20 B desde `g_nfc_tag_identity` @0x200029EA).
- **cmd 0** = `app_cmd_h80_params` (sólo autenticado): puente al handler de parámetros 0x80.
- **cmd 129/130/131/132/134** = **relay NFC→RF** (ver 13.6). **cmd 133** = no-op; **≥135** = error.

Usa las mismas primitivas AES que el transporte/OTA (`crypto_aes128_ecb_{en,de}crypt_block`) y
hereda su debilidad: **ECB sin nonce fresco en los datos ni MAC/firma** (ver §F-07/F-08 en
`security-findings.md`).

### 13.6 Relay NFC→RF (comandos 129..134) y aislamiento de la clave de transporte

Los comandos **129, 130, 131, 132 y 134** hacen todos lo mismo: construyen un paquete propietario
**tipo 0x70** y lo transmiten por radio. **133** es no-op; **≥135** devuelve error.

- **Construcción** (`app_pkt_build_cached_26b_seq_crc16`): `[0]=0x70`, `[1..4]=node-ID` (de la
  config), `[5]=seq` (1..255), `[6]=byte de config`, **`[7]=subtipo` (= el nº de comando NFC)**,
  **`[8..23]=payload de 16 B` controlado por NFC** (descifrado antes con la clave NFC),
  `[24..25]=CRC16-CCITT`. **Sin cifrado de transporte** (sale en claro + CRC).
- **TX** (`app_rf_tx_retry_until_pkt9_ack` → `rf_tx_cached_pkt_26b`): ≤10 reintentos con espera de
  ACK (pkt9). El **canal/PHY/potencia/sync word** salen de los globales de **config actual**:
  **no son controlables por NFC**.
- **Precondición:** exige **auth NFC** (`ctx+2 == 1`, sólo tras VERIFY cmd 8). Sin VERIFY no hay
  relay. Lo gobierna la **clave NFC** `g_nfc_aes_key`, no la de transporte.
- **Alcance:** convierte la etiqueta en **emisor** de paquetes 0x70 con subtipo ∈{129,130,131,132,
  134} y 16 B de payload, con su **propio** node-ID y la config RF vigente. **No** permite paquetes
  arbitrarios, **no** spoofea otro nodo, **no** reconfigura la radio.

**La clave de transporte NO es accesible por NFC.** Los 19 accesos a `g_aes_key_sel` (0x20004014)
son todos del camino RF, de gestión de config NV, o de los **gfx opcodes 10–13** (store/clear de
claves) alcanzables **sólo por RF**. El dispatch NFC sólo toca `0x20004059` (su clave dedicada), y
`cmd 6` lee/escribe la memoria del chip NFC, no la RAM/NV del MCU. **Extraer la clave de transporte
requiere JTAG/volcado físico (F-05); no se puede con sólo NFC + clave NFC.**

**Nonce del challenge:** el firmware **no usa el TRNG** (0 referencias a `TRNGNumberGet` desde la
app; el único RNG del dump pertenece a la stack BLE, no usada). El reto se toma de un puntero de
contexto, no de un RNG → **no es aleatorio fresco por HW**: expuesto a replay/precomputo.

**Globales/funciones nuevas:** 14 funciones `nfc_*`; globales `g_nfc_aes_key` (0x20004059),
`g_nfc_session_ctx` (0x20003C48), `g_nfc_tag_identity` (0x200029EA).

## 14. Diagrama de bloques del hardware (pines y buses)

```
                                          |\   Antena 2.4 GHz (balun + match, integrada)
                                          | \
        +=================================+==+=================================+
        |                        TI CC2640R2F  -  SoC                          |
        |      ARM Cortex-M3 (Thumb-2) . TI-RTOS . RF core (dual-PHY)          |
        |                   CRYPTO: AES-128 (ECB) por HW                       |
        +==+===============+==================+==================+=============++
           | SSI1 / SPI    | GPIO bit-bang    |      GPIO        | SSI0 (SPI)   
           |  4 MHz        |  (SPI 4 hilos)   |                 | * no poblado  
           v               v                  v                 v              
   +---------------+ +------------------+ +-------------+ +------------------+
   | Frontend NFC  | | E-paper SSD16xx  | | . LED x3    | | Flash SPI externa|
   | Type-4 Tag    | | 122 x 250, 2 pl. | | . Pulsador  | | (CODIGO MUERTO,  |
   | (ISO 7816-4)  | | (B/N + rojo)     | | . Strap boot| |  pines = LaunchP.|
   | challenge AES | | bit-bang MSB-1st | |             | |  no va en este HW)|
   +---------------+ +------------------+ +-------------+ +------------------+


 BUS 1 - NFC  (SSI1 hardware, maestro, 4 MHz, 8 bits, MSB-first)
   DIO4  --> CS   (GPIO software, activo bajo; FSS HW no usado)
   DIO5  --> MOSI / TX      (IOC SSI1_TX)
   DIO6  --> SCLK           (IOC SSI1_CLK)
   DIO16 <-- MISO / RX      (IOC SSI1_RX)

 BUS 2 - E-paper  (GPIO bit-bang, NO usa SSI por HW)
   DIO7  -x- NC    (pin 1 del panel, sin conectar)
   DIO8  --> BS1   (=0 -> interfaz SPI 4 hilos)
   DIO9  <-- BUSY  (ocupado=1; se espera a 0)
   DIO10 --> RST
   DIO11 --> DC    (0=comando, 1=dato)
   DIO12 --> CS    (activo bajo)
   DIO18 --> SCLK
   DIO19 <-> SDA / MOSI   (bidireccional: lectura de temperatura del panel)

 BUS 3 - GPIO sueltos
   DIO2  <-- Strap de arranque (lo lee el BIM: ruta fw de test)
   DIO21 <-- Pulsador (entrada, activo bajo, IRQ GPIO_COMB -> evento 0x2)
   DIO0 / DIO1 / DIO14 --> LEDs de estado x3  (GPIO DOUT via app_led_set_three_on; x3 CONFIRMADO
                                               en PCB; comun a GND -> activo-ALTO, coincide fw)

 BUS 4 - Flash SPI externa  (SSI0, 4 MHz)  *** CODIGO DE TI SIN USAR ***
   DIO8  <-- MISO     DIO9  --> MOSI     DIO10 --> CLK     DIO20 --> CS
   Nota: DIO8/9/10 COLISIONAN con el e-paper -> confirma que la flash externa
   no esta poblada en este hardware (es el pinout por defecto de la LaunchPad
   CC2640R2). 'setpin_EPD_POWER_ON' (DIO20) estaba mal nombrado; es este CS.

 RADIO (en chip)
   RF core 2.4 GHz, dual-PHY: 2-FSK (GenFSK, parche cpe_genfsk) y BLE5 1M/2M
   (parche cpe_bt5). Freq = 2400 + canal/2 MHz. Antena integrada (sin PA ext).
```

**Resumen de pines (todos confianza alta salvo LEDs):**

| DIO | Función | Bus | DIO | Función | Bus |
|----:|---------|-----|----:|---------|-----|
| 2  | Strap boot (BIM) | GPIO | 11 | EPD DC | bit-bang |
| 4  | NFC CS | SSI1 | 12 | EPD CS | bit-bang |
| 5  | NFC MOSI | SSI1 | 16 | NFC MISO | SSI1 |
| 6  | NFC SCLK | SSI1 | 18 | EPD SCLK | bit-bang |
| 7  | EPD NC | — | 19 | EPD SDA/MOSI | bit-bang |
| 8  | EPD BS1 | bit-bang | 20 | (flash ext CS, muerto) | SSI0 |
| 9  | EPD BUSY | bit-bang | 21 | Pulsador | GPIO |
| 10 | EPD RST | bit-bang | 0/1/14 | LEDs estado x3 (conf. media; x3 confirmado en PCB) | GPIO |

### 14.1 Evidencia física (foto del PCB, dos caras)

Confirmación sobre hardware real a partir de la foto de las dos caras de la placa
(`pcb_front.png` / `pcb_back.png`, derivadas de `placa_hanshow_dos_caras.xcf`). Todo lo que
sigue **corrobora** el pinout deducido del firmware; no lo contradice en ningún punto.

**Identificación de la placa y BOM visible:**

| Elemento | Marcaje en silk/chip | Nota |
|----------|----------------------|------|
| Placa | `HS_EL5102_9M_51_00`, date code `1843` | Hanshow ESL, semana 43 / 2018 |
| MCU | VQFN-48 (paquete RGZ) | = **CC2640R2F**, coincide con el firmware |
| Reloj | XTAL `24.00` MHz | reloj principal requerido por el CC2640 |
| **NFC** | **`FM11NC08S`** (SOIC-8, lote `818J0G`) | **confirma en silicio** el chip deducido (§13); SPI, no I2C |
| **Panel EPD** | flex `HINK-E0213A10`, date `1846` | **confirma 2.13" / 122×250** (clase SSD1675), coincide con `EPD_Screen_config` |
| Pads de test | silk `GPO0`, `GPO1` (junto al MCU) | salidas de propósito general / posibles LEDs (ver §14, baja conf.) |

**Conector del panel e-paper (silk, cara trasera).** Los nombres de señal del conector FPC
coinciden uno a uno con el **BUS 2** deducido del firmware (control SPI 4 hilos + raíles de
alimentación del driver e-paper): `CS, DC, CK (SCLK), SDA, RST, BUSY, BS1` (control) y
`GDR, VGL, VGH, VSH, VSL, VCOM, PREVGH, PREVGL, EPD (habilitación de panel), VDD, GND`
(alimentación). El nombre `BS1` en silk confirma la nota de §14 (`BS1=0 → interfaz SPI de 4 hilos`).

**Cabecera de depuración/test (silk, cara trasera) — evidencia física de F-05.**
Cabecera **poblada** (soldada) de 2×4 contactos, rotulada en silk:

```
   fila sup.:  TEST   RXD    TMS    VCC
   fila inf.:  TXD    TCK    NRST   GND
```

Expone directamente, en pads accesibles, las interfaces de depuración y arranque del CC2640R2F:
- **JTAG/SWD:** `TMS` (TMSC/SWDIO) + `TCK` (TCKC/SWCLK) + `NRST` → control de depuración del núcleo.
- **UART de servicio:** `RXD` / `TXD`. **Es la UART del bootloader ROM, no una UART de la app.**
  Verificado en el IDB: el firmware de aplicación **no configura ninguna UART** — no accede a los
  registros `UART0_*` (0x40001000), no escribe el clock gate `PRCM_UARTCLKGR`, no hace
  `PRCMPeripheralRunEnable(UART0=0x200)` (solo GPIO/SSI0/SSI1) ni pide la dependencia Power
  `UART0` (resource 6; sí pide GPIO/XOSC_HF/RFCORE/CRYPTO), y no llama a las rutinas UART de la ROM.
  El muxing de estos pads lo hace la **ROM** en sus pines fijos al entrar por `TEST`/backdoor
  (DIO15); por eso no hay DIO de UART en el código de la app.
- **`TEST`:** pin de entrada al bootloader ROM / modo fábrica del SoC.
- **`VCC` / `GND`:** alimentación del arnés de programación.

Esto **corrobora físicamente F-05 / V-5**: la foto confirma lo que el CCFG ya decía
(`BL_CONFIG=0xC5FE0FC5` bootloader serie habilitado, `TAP_DAP_0=0xFFC500C5` JTAG habilitado,
`CCFG_PROT_*=0xFFFFFFFF` sin protección). No es solo que las fusibles estén abiertas: el fabricante
**deja la cabecera poblada** en producción, con JTAG, UART, TEST y reset al alcance de un clip.

**LEDs de estado (cara frontal).** La foto muestra **tres footprints SMD de LED en columna**, cada
uno con una **traza dedicada que sale del MCU** (las tres líneas resaltadas van de los pines del
CC2640R2F a cada LED). Corrobora el firmware: `app_led_set_three_on` enciende **3 LEDs en
DIO0 / DIO1 / DIO14** por escritura directa de GPIO DOUT (los usa el bucle de patrón del LED y como
indicador durante el borrado de flash). La cuenta (×3) y que son GPIOs individuales del MCU quedan
**confirmadas**. **Polaridad resuelta siguiendo el cobre:** los pads de la derecha (común) de los 3
LEDs se unen en una **única resistencia serie** y de ahí el común cae a un **plano de cobre con
via-stitching** (patrón de vías = plano de **GND**; el pulsador contiguo también ancla un lado a ese
mismo plano). Común a GND ⇒ **común-cátodo** ⇒ **activo-ALTO**, que **coincide con el firmware**
(`app_led_set_three_on` escribe DOUT=1 para encender). Confianza media-alta (el plano se infiere del
via-stitching, no de una medida de continuidad). Los pads `GPO0`/`GPO1` cercanos **no** son los LEDs:
son puntos de test dorados junto al MCU.

### 14.2 Pinout físico del VQFN-48 (paquete RGZ) ↔ periféricos

![Pinout del CC2640R2F (VQFN-48 RGZ): pin físico ↔ DIO ↔ función, coloreado por periférico](cc2640r2f-pinout.svg)

Cruce del **pin físico** del encapsulado (de la tabla *Signal Descriptions – RGZ Package* del
[datasheet del CC2640R2F, SWRS204C](https://www.ti.com/lit/ds/symlink/cc2640r2f.pdf)) con la **función
DIO** deducida del firmware (§14) y los **componentes** del PCB (§14.1). Confianza: DIO→función =
firmware (alta, verificada); DIO→pin = datasheet (exacto); el PCB corrobora los componentes (no se
trazó pad a pad en la foto — inviable a ojo en un QFN).

**LEDs de estado** (`app_led_set_three_on` 0xCE5C, GPIO DOUT activo-ALTO):

| LED | DIO | Pin |
|-----|-----|----:|
| LED 1 | DIO_0 | 5 |
| LED 2 | DIO_1 | 6 |
| LED 3 | DIO_14 | 20 |

**NFC — Fudan FM11NC08S** (SSI1 + CS por GPIO; `SetUp_NFC_PINS` 0xB5F0):

| Señal | DIO | Pin |
|-------|-----|----:|
| CS (activo-bajo) | DIO_4 | 9 |
| MOSI / TX | DIO_5 | 10 |
| SCLK | DIO_6 | 11 |
| MISO / RX | DIO_16 | 26 |

**EPD — HINK-E0213A10** (SPI bit-bang; `setup_EPD_Screen` 0x9EE8):

| Señal | DIO | Pin |
|-------|-----|----:|
| BS1 | DIO_8 | 14 |
| BUSY | DIO_9 | 15 |
| RST | DIO_10 | 16 |
| DC | DIO_11 | 17 |
| CS | DIO_12 | 18 |
| SCLK | DIO_18 | 28 |
| SDA / MOSI | DIO_19 | 29 |
| (NC, pin 1 panel) | DIO_7 | 12 |

**Otras señales relevantes (no GPIO de periférico):**

| Pin | Señal (datasheet) | Uso en la placa |
|----:|-------------------|-----------------|
| 24 | `JTAG_TMSC` | cabecera debug **TMS** (SWDIO) — F-05 |
| 25 | `JTAG_TCKC` | cabecera debug **TCK** (SWCLK) — F-05 |
| 35 | `RESET_N` | cabecera debug **NRST** |
| 7 | DIO_2 | strap de arranque (lo lee el BIM) |
| 21 | DIO_15 | backdoor del bootloader ROM (activo-bajo, CCFG) |
| 31 | DIO_21 | pulsador (activo-bajo, IRQ GPIO) |
| 41 / 42 | DIO_28 / DIO_29 | `RFC_GPO0/1` (probable control PA/LNA) |
| 30 | DIO_20 | CS de la flash externa (código TI muerto; no poblada) |
| 1 / 2 | `RF_P` / `RF_N` | red de adaptación RF → antena 2.4 GHz |
| 46 / 47 | `X24M_N` / `X24M_P` | **XTAL 24 MHz** (confirmado en PCB) |
| 3 / 4 | `X32K_Q1` / `X32K_Q2` | pines XTAL 32 kHz (presencia no confirmada en la foto) |
| 44 · 13 · 22 | `VDDS` · `VDDS2` · `VDDS3` | alimentación principal / de DIO (1.8–3.8 V) |
| 45 · 48 · 34 | `VDDR` · `VDDR_RF` · `VDDS_DCDC` | raíles del regulador/DC-DC |
| 33 · 23 | `DCDC_SW` · `DCOUPL` | conmutación DC/DC (inductor) · decoupling 1.27 V |
| EGP | GND | pad térmico expuesto (masa) |

> La UART `RXD`/`TXD` de la cabecera de debug es la **del bootloader ROM** (la app no configura UART);
> sus DIO los fija la ROM/CCFG (`BL_CONFIG`), no el código de aplicación. `TEST` entra al modo
> fábrica del SoC. Pin-físico ↔ DIO anotado también en el IDB (comentarios de 0xCE5C/0xB5F0/0x9EE8).

> **DIO sin uso conocido en esta placa:** DIO_3 (pin 8), DIO_13 (pin 19), DIO_17 (pin 27),
> DIO_22 (pin 32), DIO_23–DIO_30 (pines 36–43, salvo 28/29). No referenciados por el firmware.
