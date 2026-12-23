# Mecánica del control por RF: LED e imagen al e-paper

Descripción **a nivel de mecanismo** de cómo el firmware procesa los comandos de RF que (a) controlan
el LED y (b) entregan y refrescan una imagen en el panel. Sirve de apoyo a los hallazgos
[F-11](security-findings.md) (suplantación de contenido por RF) y [F-12](security-findings.md)
(control no autenticado por RF).

> [!NOTE]
> **Redactado a solo-mecánica.** Se omiten, por diseño: las identidades de nodo (Wakeup ID, RFID,
> canal) de unidades concretas, los volcados de tramas listos para emitir y los comandos de
> transmisión. Las identidades se representan con marcadores genéricos; en la práctica se derivan de la
> **propia** identidad del dispositivo bajo prueba.

## 1. Identidad de nodo y capa física

La identidad del nodo reside en `g_node_radio_ids` (`0x200029E8`, 32 B), cargada desde NV. Los campos
relevantes y su uso:

| Campo (offset en `g_node_radio_ids`) | Uso |
|---|---|
| **Wakeup ID (WID)** — `+6..+8` | deriva las palabras de sincronismo de baliza y apertura |
| `+9 / +10` | constantes observadas; no viajan en la baliza |
| **RFID** — `+14..+17` | palabra de sincronismo de la sesión **y** *salt* del CRC de sesión; único por unidad |
| **Canal** — `+0x12/+0x13` | `freq = 2400 + canal/2` MHz |

**Palabras de sincronismo** (registro `syncWord`; en el aire, MSB-first), derivadas del firmware:

| Fase | Derivación |
|------|------------|
| Baliza (RX) | `bswap(*(uint*)(WID) & 0xFF00FFFF)` — `rf_rx_beacon_6b` (0x682C) |
| Apertura (RX) | `bswap(*(uint*)(WID))` — `rf_rx_session_open_26b` (0xBFAC) |
| Sesión (RX) | **la RFID** (`+14..+17`), no el WID — `rf_rx_session_pkt_26b` (0xAE44) |

**PHY (modo 1, 2-FSK — leído de los datos del comando de radio, no de comentarios):** modType 0
(2-FSK), desviación **186 kHz**; tasa de símbolo **500 kbaud**; preámbulo 4×`0xAA`; sincronismo de 32
bits MSB-first; **sin whitening**; **CRC-HW** = CRC-16/AUG-CCITT (poly `0x1021`, init `0x1D0F`),
big-endian; longitud fija (6 B baliza, 26 B apertura/sesión).

## 2. CRC de software "salado" de cada paquete de sesión

Además del CRC-HW del radio, cada paquete de sesión de 26 B lleva un **CRC de software** en `[24:26]`
que el firmware valida tras (opcionalmente) descifrar, en `check_crcs` (0xB52E) vía
`app_proto_block_validate_crc` (0xC68C):

```text
crc = crc16_ccitt(0, frame[0:24])      ; CRC-16/XMODEM (poly 0x1021, init 0)
crc = crc16_ccitt(crc, SALT, 4)        ; continúa sobre 4 bytes de salt
comparar crc (little-endian) con frame[24:26]
```

**El *salt* es la RFID** (`g_node_radio_ids + 0x0E`), **no** `+7`. El "`+7`" de notas antiguas era un
artefacto del decompilador (un puntero tipado que escalaba el offset); el desensamblado real
(`ADDS R2, #0xE` en 0xC6A2) lee el dword en `+0x0E`. Verificado por depurador: con *salt* = RFID la
validación del comando devuelve éxito; con `+7`, falla.

## 3. Cifrado AES de sesión (y por qué puede ir en claro)

La ventana `[8:24)` de los paquetes de sesión se descifra **AES-128-ECB solo bajo condición**. El
*gate* está en `app_aes_block16_session_by_keysel` (0x9954):

```c
if ( a2 != 1 || a3 == 0 )  return 1;   // PASSTHROUGH (en claro)
```

Desde la FSM (estado 17): `a2 = (g_aes_key_sel[0] & 0x0F) != 0`, y `a3` combina el nibble alto del
selector de clave con `pkt[3] >> 4`. Si el nibble alto del selector es 0 **y** el comando lleva
`pkt[3] = 0`, entonces `a3 = 0` → **passthrough (en claro)**. En las unidades observadas, además, las
"claves" en RAM eran valores de marcador, no claves reales. Consecuencia: en esa configuración,
imágenes y comandos viajan **en claro** (relacionado con [F-07](security-findings.md) y
[F-11](security-findings.md)). Selector de clave en `g_aes_key_sel` (`0x20004014`).

## 4. Secuencia de *engage* (común a LED e imagen)

El nodo cicla: **duerme → abre una ventana de escucha de baliza (~4 ms) → si caza la baliza, arma y
abre la ventana de apertura (~1 s) → si valida la apertura, abre la ventana de sesión** y recibe
frames hasta expirar. Un *gateway* sin realimentación emite un *engage* **denso** que repite la
microunidad `[baliza][apertura][frame de sesión]` con huecos cortos, de modo que la ventana de escucha
siempre cace una baliza.

| Frame | Clase | Rol | Sincronismo / *salt* |
|-------|-------|-----|----------------------|
| Baliza | 0x40 (`app_bcn_h40_wake_poll_delayed`) | despierta y salta el *poll* | sincronismo de baliza |
| Apertura | — (`session_open26`) | abre la sesión | *salt* = WID (`app_session_open_validate` 0x8974) |
| Sesión | 0x80 / 0x40 | comando (LED/display) o *chunk* de imagen | sincronismo y *salt* = RFID |

## 5. Encender el LED (comando clase 0x80)

El comando de clase **0x80** (sin cifrar) llega a `app_cmd_h80_params` (0x7108, entrada 17 de
`g_proto_handler_table`), que aplica los parámetros y despierta la tarea del LED
(`app_led_task_pattern_loop`, 0xC71C; DIO 0/1/14, activo-alto). El paquete transporta los tiempos de
color/blanco, el número de ciclos y una máscara de qué DIO se apagan.

**Validación:** el identificador de comando en `[4:6]` debe coincidir con un valor vivo en RAM
(`off_71A0`, `0x20002B09`); si no, el firmware marca estado de error y no actúa. Ese valor es un
parámetro de configuración cuyo **valor de fábrica es `0x48EC`** (`app_led_pattern_params_defaults_init`,
0xAFC4): no es un secreto ni distingue unidades. Este es el punto de
[F-12](security-findings.md): el camino al control del LED no está autenticado criptográficamente.

## 6. Entregar una imagen al panel

### 6.1 Cadena de recepción

```text
chunks clase 0x40 (idx 11, app_cmd_h40_data_chunk_store 0x3CAC) acumulan 20 B/chunk (indexados) en RAM
  └─ bitmap de chunks completo (flag=3 en el último) → Event_post(0x40)
evt 0x40 (app_evt_40_nv_slot_prepare_and_load_cfg 0x8868) ensambla el buffer y lo ejecuta:
  app_gfx_buffer_exec_cmds (0x813C) = intérprete de opcodes gráficos (g_gfx_opcode_table)
    opcode 3 (app_img_single_rx_store_to_nv 0x414C): imagen de 1 pieza
      ├─ si flag bit4: gzip_decompress_to_gfx_buffer (0x22A4) descomprime (GZIP estándar)
      ├─ CRC-16 (comparado solo en el camino con gzip — ver F-11)
      ├─ carga la imagen en _cache (GPRAM 0x11000000)
      └─ nv_image_slot_store_new (0x5FBC) la escribe a un slot NV en flash
```

El acumulador de *chunks* **se reinicia al cambiar de sesión**: los *N* *chunks* deben caber en una
sola sesión. Formato de *chunk* (26 B, clase 0x40): clase + `sess_id` en `[0]`; `(flag<<14)|índice`
(1-based) en `[1:3]`; `[3]=0`; 20 B de datos en `[4:24]`; CRC de software en `[24:26]`.

### 6.2 Registro del opcode 3

Cabecera de 19 B + cuerpo + terminador `0x76`. La cabecera indica el avance del intérprete, el id de
slot, el modo (bit4 = gzip; nibble bajo = modo de carga XOR-delta), el **tamaño descomprimido**
(ISIZE) y un **CRC-16/XMODEM del descomprimido**. El cuerpo es la imagen cruda o un *stream* GZIP.

### 6.3 Compresión GZIP (necesaria para *free-running*)

Un plano sin comprimir son miles de bytes → cientos de *chunks*, que un *gateway* ciego no completa en
una sola sesión. Con GZIP, un plano mayoritariamente en blanco cae a una decena larga de *chunks*,
haciendo la entrega trivial. El firmware descomprime **GZIP estándar**
(`gzip_decompress_to_gfx_buffer` 0x22A4; lee ISIZE de la cabecera; límite de 6144 B).

### 6.4 El disparo de refresco **es el propio comando 0x80**

Almacenar la imagen **no** la pinta; el panel se refresca con el evento **0x8000**. Cuando el comando
de clase 0x80 llega con `pkt[14:16] != 0`, `app_cmd_h80_params` (0x7108) toma la **rama de display**:
fija el id de imagen a mostrar, marca el *flag* de aplicar y hace `Event_post(0x80)`. La cadena
resultante:

```text
evt 0x80  → app_slot_poll_post_event_8000 (0x9A90) → (condición de selección) → Event_post(0x8000)
evt 0x8000 → app_epd_show_selected_image (0x7EE4) → epd_refresh_display_sequence (0x4E50)
            → EPD_LoadImage (0xEE30) / EPD_LoadImage_NEG (0xEE00)
```

> **Artefacto de depuración:** con el depurador enganchado (`C_DEBUGEN=1`) el despacho del evento
> 0x8000 **no se produce** (como el ciclo RF/STANDBY, el depurador lo congela). El refresco autónomo
> solo se observa en *free-running*, tras un *detach* limpio.

### 6.5 Dos planos y color

El panel es de 3 colores (blanco/negro/amarillo-rojo) y usa 2 planos. En el refresco,
`EPD_LoadImage` envía el plano tal cual (RAM B/N) y `EPD_LoadImage_NEG` envía el plano XOR `0xFF` (RAM
de color). El modo del opcode 3 elige a qué plano se carga; con una entrega de un solo plano, el color
resultante depende de lo que quede en la flash del slot, por lo que una entrega de 2 planos lo hace
determinista.

### 6.6 Orientación

El panel refleja el eje X (`display(x,y) = source(ancho-1-x, y)`); la imagen se genera con el espejo
correspondiente para que salga correcta.

## 7. Resumen de direcciones (referencia)

| Símbolo / función | Dirección | Rol |
|---|---|---|
| `g_node_radio_ids` | 0x200029E8 | identidad (WID, RFID, canal) |
| `rf_rx_beacon_6b` / `_session_open_26b` / `_pkt_26b` | 0x682C / 0xBFAC / 0xAE44 | RX baliza/apertura/sesión |
| `check_crcs` / `app_proto_block_validate_crc` | 0xB52E / 0xC68C | CRC de software (salt = RFID) |
| `app_aes_block16_session_by_keysel` | 0x9954 | AES de sesión (passthrough condicional) |
| `app_cmd_h80_params` | 0x7108 | comando 0x80 → LED **y** display (rama `pkt[14:16]!=0`) |
| `app_cmd_h40_data_chunk_store` | 0x3CAC | acumulación de *chunks* de imagen |
| `app_evt_40_nv_slot_prepare_and_load_cfg` | 0x8868 | evt 0x40 → ejecución gráfica |
| `app_gfx_buffer_exec_cmds` | 0x813C | intérprete de opcodes gráficos |
| `app_img_single_rx_store_to_nv` (opcode 3) | 0x414C | imagen de 1 pieza (+ gzip) |
| `gzip_decompress_to_gfx_buffer` | 0x22A4 | descompresor GZIP estándar |
| `nv_image_slot_store_new` | 0x5FBC | escribe imagen a slot en flash |
| `app_slot_poll_post_event_8000` | 0x9A90 | evt 0x80 → evt 0x8000 |
| `app_epd_show_selected_image` | 0x7EE4 | manejador del evt 0x8000 (refresco) |
| `epd_refresh_display_sequence` | 0x4E50 | secuencia de refresco (2 planos) |
| `EPD_LoadImage` / `EPD_LoadImage_NEG` | 0xEE30 / 0xEE00 | plano B/N / plano de color (XOR 0xFF) |
| `_cache` (GPRAM) | 0x11000000 | buffer de imagen que lee el refresco |
| `g_aes_key_sel` | 0x20004014 | selector de clave de transporte |
