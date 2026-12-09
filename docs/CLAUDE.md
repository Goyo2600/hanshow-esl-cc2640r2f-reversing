# Reversing — firmware TI CC2640R2F

Contexto permanente para el reversing de este firmware con agentes. Léelo al empezar cada sesión. El detalle completo de arquitectura está en `firmware-architecture.md`; este fichero es la memoria operativa.

## Objetivo
Ingeniería inversa **bottom-up e iterativa** del firmware del SoC **TI CC2640R2F**: nombrar funciones y globales, aplicar tipos y documentar.

## Target
- **MCU:** TI CC2640R2F — **ARM Cortex-M3**, **Thumb-2**, little-endian.
- **Rol (confianza alta tras Fase B):** **etiqueta electrónica de estantería (ESL)** — pantalla e-paper, OTA de imágenes cifradas AES-128, protocolo RF propietario dual-PHY. Aplicación RF sobre **TI-RTOS** + **driver RF de TI**. **NO** usa ICall ni stack BLE.
- **SDK:** `simplelink_cc2640r2_sdk_1_00_00_22` (driverlib + TI-RTOS + driver RF). Stack BLE **no** aplica.
- **Segmentos:** FLASH (app), ROM (driverlib + kernel), GPRAM (`0x11000000`, tabla de escaneo 800×7 B, etiqueta CACHE compartida). Lee los segmentos reales del IDB; no asumas direcciones.

## Estado
- **FLIRT** + **símbolos ROM** aplicados → biblioteca y ROM nombradas. Anclas; no re-analizar.
- **Fase A (`_maybe`) completa:** pool a 0.
- **Fase B (arquitectura) completa:** arranque, interrupciones, tareas, bucle de eventos, camino RF y **máquina de estados del protocolo** trazados, nombrados y tipados. Ver `firmware-architecture.md`.
- **Fase C (BIM) completa:** BIM `0x1E000` nombrado `bim_*`, flujo de arranque, validación y apply OTA documentados (§11 de `firmware-architecture.md`). Marca: **Hanshow**.
- **Entrega de imagen (EPD) reversada a byte:** camino RF→panel completo (§12.5/§12.6). Framing de trama de sesión, troceo en chunks y stream de opcodes gfx resueltos a nivel de byte (ver *Entrega de imagen* en Arquitectura y *Cabos sueltos*). **Intérprete gfx `g_gfx_opcode_table` 100% cubierto** (opcodes 3,5,7,8,10–17 nombrados; opcode 15 chunked cerrado el 2026-11-15).
- **Correlación con el PCB (foto 2 caras):** confirma en silicio MCU/NFC(FM11NC08S)/panel(HINK-E0213A10)/XTAL 24MHz; cabecera de debug poblada (refuerza F-05); UART = solo bootloader ROM (la app no configura ninguna); 3 LEDs DIO0/1/14 activo-ALTO. Detalle en §14.1.
- **Seguridad:** 13 hallazgos (F-01…F-13) en `security-findings.md`; borrador PSIRT (V-1…V-12 + PDF). 16 PoCs educativas en `.venv` (11 emulación Unicorn + 2 demostraciones cripto + render Python + 2 RF HackRF TX/RX); una por hallazgo F-01…F-13 salvo F-05/F-06; ver `POCS-README.md`.
- **Pendiente (fuera del alcance del binario):** fijar los 4 parámetros de capa física RF (longitud de preámbulo, valor de sync word, whitening, CRC HW) requiere una **captura SDR real** (HackRF) de un intercambio; marcados `[VERIFICAR]` en `rf_hackrf_tx_poc.py`. Pool `_lowconf`/`_maybe` convergido a 0 (31 `_hard` irresolubles).

## Arquitectura (resumen; detalle en firmware-architecture.md)
- **Interrupciones (Hwi):** tabla arranque `0x0` (`g_hwi_reset_vectors`); IRQ desde RAM `g_hwi_ram_vectors` (`0x20000000`) → `Hwi_dispatch__I` → `g_hwi_dispatch_table` (`0x20002800`). Activas: GPIO_COMB, AON_RTC (tick), RFC_CPE_0, RFC_HW_COMB, AUX_COMB, CRYPTO (inactiva). SysTick no se usa.
- **Arranque:** ROM → **BIM** `bim_reset_handler` (0x1F264) → `bim_boot_decide_and_jump` → salta a app `0x0` (o aplica OTA pendiente y resetea). App: `Reset_Handler` → `xdc_runtime_Startup_reset__I` → `ti_auto_init` → `_args_main` → `main` (`0xC46E`) → `BIOS_start`.
- **Tareas (2):** `app_led_task_pattern_loop` (0xC71C, prio2); **`app_main_task_fxn` (0x5DE0, prio1) → `app_init_sequence` (0x4D18)**: el corazón.
- **Bucle principal:** `Event_pend(g_app_rtos.event)`. Bits→handler: `0x8` proto SM, `0x4` ráfagas TX, `0x2` pulsador (DIO21), `0x800` RX/SSI, `0x8000` refresco EPD, `0x2000` OTA, `0x20000` guardar config, `0x20` factory reset, `0x10000` set chan0+sleep, `0x40` guardar chunk NV (lo postea `app_cmd_h40_data_chunk_store`). `0x1000` = código muerto (modo 1 de `g_clk_state_mode` nunca se escribe); `0x100` → `nullsub_7`, sin poster. **`LSRS #n`+`BCC` comprueba el bit n-1.**
- **RF:** dual-PHY vía `rf_reopen_by_phy_mode` — modos 0/1 = 2-FSK (186 kHz, 100/500 kbaud, parche `rf_patch_cpe_genfsk`); modos 2/3 = BLE5 1M/2M (parche `rf_patch_cpe_bt5`). Freq = 2400 + canal/2 MHz. Potencia de `g_rf_tx_power_table` (37 entradas). Sync word desde `g_node_radio_ids` (`0x200029E8`). Paquetes 26 B + CRC. Callback RF → Mailbox de `g_app_rtos` (`app_rtos_t`).
- **Trama de sesión on-air (26 B, reversada a byte, FSM 0x1556 + `check_crcs` 0xB52E):** `[0..8)` en claro (clase `[0]`, índice de chunk `[1..2]`), **`[8..24)` = un bloque AES-128-ECB** (clase 0x40/resto cifran; 0x60/0x80/0xE0 claro), `[24..26)` CRC16 (LE). El CRC se valida tras descifrar: `crc16(0,frame,24)` continuado sobre un **salt de 4 B = `g_node_radio_ids+7`** (id de nodo; **no** es control — esa id viaja en claro como sync word).
- **Entrega de imagen (RF→panel, §12.5/§12.6):** sesión clase `0x40`/handler 11 → `app_cmd_h40_data_chunk_store` (0x3CAC) acumula **chunks de 20 B** (`[1..2]`=uint16 LE `flag<<14|index`; index 1-based → buffer offset `20*(index-1)`; `flag=3` = último) → evt 0x40 → intérprete gfx (`app_gfx_buffer_exec_cmds` 0x813C) sobre el buffer reensamblado = **record gfx + terminador `0x76`**. **opcode 3** (0x414C, 1 pieza; en panel type-2/modo0 el CRC se **guarda, no compara** → F-11) / **opcode 15** (0x2C7C, multi-chunk; **sí** verifica CRC16 por sub-chunk). Dimensiones del panel desde `g_EPD_Screen_config` (122×250 → 4000 B/plano). Sin firma/MAC: autenticidad = solo clave de transporte.
- **OTA/BIM:** staging en flash **interna** `0xF000`–`0x1CFFF` (no externa). App verifica MD5 (sin clave) + ids → registro `bim_ota_record_t` en `0x1D600` (magic `0x66886688`) → reset; el BIM copia `src→dst` con CRC16, marca `0x99779977` y resetea. **Sin firma/autenticidad.** La ruta de flash externa (SSI0, CS=DIO20) es código de TI muerto.
- **NFC (resuelto):** frontend/tag **Type-4 (ISO7816-4)** por **SSI1/SPI** (NO I2C). **Chip = Fudan FM11NC08** (confirmado por el enum `FM11NC08_Command` del IDB: WRITE_REG=0x00, READ_REG=0x20, WRITE_EEPROM=0x40, READ_EEPROM=0x60, EE_WRITE_ENABLE=0xCE, que casan con la firma de bus). Pines: MOSI=DIO5, MISO=DIO16, CLK=DIO6, **CS=DIO4** (GPIO), 4 MHz. Firma del chip: wake/EE-write-enable `0xCE,0x55`; mem write `0x40|A[9:8]`, mem read `0x60|A[9:8]` (10-bit, pág. 16B); reg nibble `0x0n` (reg4←0x55 trigger); FIFO TX `0x80`/RX `0xA0`. `nfc_t4t_session_loop` (evt 0x800) emula T4T; `nfc_ndef_record_write` (gfxop 14) carga el NDEF. **Auth AES-128-ECB** challenge-response (`nfc_cmd_dispatch_aes_auth`, clave dedicada `g_nfc_aes_key` @0x20004059) protege lectura/escritura privilegiada de datos/config por NFC; mismas debilidades ECB que el transporte.
- **Máquina de estados** (`app_proto_state_machine`): tabla real **`g_proto_handler_table` (0x7CC)**, 19 entradas, selección por `ctx->handler_idx`. Contexto en **`g_proto_ctx` (0x20002C0B)**, struct `proto_ctx_t` (handler_idx, last_handler_idx, prev_state, state, next_state). Entrada por evento 0x8; arranque según `g_proto_wake_mode`; fin en estado 36. Detalle estado-por-estado en `firmware-architecture.md`.

## Herramientas MCP (servidor `ida`)
- `open_database` — una vez al inicio; comprueba si ya hay base abierta.
- `execute_python` — IDAPython + ida-domain: decompilar, xrefs, tipos/structs, renombrar, comentar.
- `reference` — API de ida-domain (NO el mapa IRQn ni el SDK).

## Convención de nombres
- **Funciones:** `snake_case` descriptivo. Prefijos: `rf_`, `hal_`, `app_`, `drv_`, `app_bcn_h<xx>_`, `app_cmd_h<xx>_`.
- **Globales:** `g_<propósito>`.
- **Confianza:** sin sufijo = firme; `*_lowconf` = revisada sin resolver (ya no quedan `_maybe`).

## Disciplina de contexto
- Una función a la vez; consultas acotadas. Estado en el IDB (renombrado + comentario).
- Progreso en `reversing-log.md` (append-only). Cierra y reabre por lotes.

## Guardarraíles
- **No parchees bytes** salvo que se pida.
- **Thunks ROM mal marcados `__noreturn`** (`Task_sleep`, `Clock_setTimeout`, `Swi_construct`/destruct, `rtsLock`, `Event_pend`): la ROM los marca noreturn por error y eso **trunca funciones por todo el FLASH**. Se corrigieron los thunks de FLASH y ~20 fronteras. Si algo decompila truncado, revisa primero si cuelga de uno de estos. **No los re-marques noreturn.**
- **Verifica antes de renombrar:** xrefs y callees. Registra la confianza.

## Cabos sueltos
- **(RESUELTO)** Status 3/10/16/28: anotados en el comentario de `g_proto_status` —
  3=fallo intérprete gfx (opcode inválido); 10=BUSY panel EPD no bajó; 16=fallo carga/escritura
  config NV (CRC); 28=magic de arranque del panel no coincide. Confianza alta.
- **(RESUELTO)** BIM/DIO2: `bim_strap_dio2_read` documentado — strap GPIO activo-bajo con pull-up
  interno (IOCFG2=IE|PULL_UP, DIN&4); 1=suelto→arranque normal, 0=jig de fábrica→test/recovery.
  Confianza alta. (Quién escribe `0x1DA40` sigue siendo fw de test ausente del dump — no resoluble.)
- **(RESUELTO)** `rfc_CMD_BLE5_RADIO_SETUP_t` añadido al til (struct + typedef, size 0x24). No hay
  instancia estática en flash: el driver RF construye el comando en RAM en tiempo de ejecución.
- **(RESUELTO 2026-11-13)** Framing de entrega de imagen a byte: chunk `app_cmd_h40_data_chunk_store`
  (0x3CAC), ventana AES de sesión `[8..24)` (FSM 0x1556), CRC de sesión salado con id de nodo
  (`check_crcs` 0xB52E, salt = `g_node_radio_ids+7`). Comentado en el IDB y en §12.5/§12.6.
- **(RESUELTO 2026-11-15)** opcode 15 chunked (`app_img_chunked_rx_store_to_nv` 0x2C7C) reversado →
  intérprete gfx 100%. Tabla de cabecera 19 B opcode 3 vs 15 en §12.5. El chunked verifica CRC por
  sub-chunk; la laguna "ni CRC" de F-11 es específica del opcode 3 (imagen completa, panel type-2).
- **(PENDIENTE, necesita hardware)** 4 parámetros PHY de RF (`[VERIFICAR]` en `rf_hackrf_tx_poc.py`):
  solo salen de una **captura SDR real** (HackRF RX, `rf_hackrf_rx_poc.py analyze`) de un intercambio
  con la etiqueta. No resoluble estáticamente (el fw los construye en RAM).
- **(CERRADO)** Barrido `_lowconf`/`_maybe`: 0 pendientes (pool convergido; 31 `_hard` irresolubles).
