# PoCs educativas — firmware ESL Hanshow (CC2640R2F)

Dieciséis scripts educativos de distinto alcance. Los basados en **Unicorn** ejecutan funciones
seleccionadas del firmware de una unidad **sin aprovisionar**, con periféricos/RTOS sustituidos
y claves sintéticas o por defecto. **Once** scripts importan Unicorn; **dos**
(`aes_ecb_f07_poc.py`, `nfc_f08_poc.py`) son demostraciones **criptográficas** en Python (clave
ficticia, sin firmware); el render `epd_hola_mundo_poc.py` y los dos scripts **HackRF TX/RX son
modelos Python**, no emulación del firmware. Acompañan a
[arquitectura](../docs/firmware-architecture.md) y [hallazgos](../docs/security-findings.md).

**Cobertura por hallazgo (F-01…F-13):** F-01 `ota_f01`, F-02 `ota_f02`, F-03 `ota_f03`,
F-04 `ota_f04`, **F-05** y **F-06** sin PoC posible (ver nota al final), F-07 `aes_ecb_f07`,
F-08 `nfc_f08`, F-09 `nfc_f09`, F-10 `nfc_f10`, F-11 `epd_delivery`/`rf_to_epd`, F-12 `rf_led_unauth`,
F-13 `nfc_f13`.

> **Alcance y límites.** La emulación parcial no prueba interoperabilidad con hardware ni
> explotación en campo. TX genera IQ y tiene una opción de emisión con confirmación,
> desactivada por defecto; RX puede capturar con hardware. No es correcto afirmar que
> todos los scripts carecen de transmisión o interacción física. TX usa `0xFF` por defecto,
> pero admite una clave configurable. Los 4 parámetros PHY del TX, antes pendientes, ya están
> **confirmados por una captura SDR real** (HackRF, recepción pasiva de un *heartbeat*); ver
> [rf-capture-findings](../docs/rf-capture-findings.md).
> **Estas PoC son de emulación/demostración:** no transmiten ni ejecutan material armado. La
> validación **física** de la cadena (extracción de clave por NFC, control por RF del LED y de la
> imagen) se realizó aparte, sobre **unidades propias en laboratorio**, y se documenta en los
> hallazgos F-09/F-11/F-12 (no se publican claves, identidades ni emisores). El alcance a un parque
> sigue sin demostrarse. El [guion PSIRT](../disclosure/psirt-demo-guion.md) es una propuesta, no
> constancia de contacto con el fabricante.

## Entorno

```bash
# venv con dependencias (una vez), en la raíz del proyecto
python3 -m venv .venv
./.venv/bin/pip install unicorn pycryptodome Pillow numpy

# ejecutar cualquiera
./.venv/bin/python pocs/<script>.py
# Mantener la raíz del repositorio como directorio de trabajo.
```

> Usa el intérprete del entorno donde instalaste las dependencias; un Python sin ellas
> puede producir `ModuleNotFoundError`. Los scripts leen los volcados desde el directorio
> de trabajo actual (`BASE = ""`), no desde la ubicación del propio script. Las salidas se
> escriben también en el directorio actual, salvo las opciones particulares de TX/RX.
> El render usa además una ruta de fuente DejaVu del sistema: esa ruta puede faltar en otros equipos.

Imágenes que cargan los PoC (en la raíz del proyecto):
`flash_original.bin` (@0x0), `rom_original.bin` (@0x10000000), `ram_original.bin` (@0x20000000).

## Los PoC

| Script | Qué demuestra | Hallazgo | Firmware REAL ejecutado |
|--------|---------------|----------|--------------------------|
| `nfc_f09_poc.py` | Lectura OOB en el parser APDU NFC → fuga de la clave de transporte **sin autenticar** | F-09 / V-8 | `nfc_t4t_session_loop` (0x18C4), sitio TX 0x1D34 |
| `ota_f01_poc.py` | La OTA de **firmware** no verifica firma: acepta imágenes con solo clave+MD5 | F-01 / V-1 | `app_ota_image_verify_and_reset` (0x4948), MD5 |
| `epd_hola_mundo_poc.py` | Render Python al formato del panel y lectura de slots del dump | pipeline §12 | Ninguno: CRC implementado en Python, sin Unicorn |
| `epd_delivery_poc.py` | Proceso de **entrega de imagen** a la EPD (transporte→aceptación→slot→píxeles) | §12.6 / display | `crc16_ccitt`, `epd_image_load_xor_verify_crc` (0x47FC) |
| `rf_commands_poc.py` | Espacio de **comandos RF** (beacon/sesión/OTA) con rutas verificadas + gate de clave | §12.6 / protocolo | `app_bcn/cmd/image_blk_type_to_handler_idx`, `crc16_ccitt` |
| `rf_to_epd_poc.py` | Camino **RF → actualización de imagen EPD** por la máquina de estados real (recepción → evento 0x40 → píxeles) | §12.6 end-to-end | `app_proto_state_machine`, `app_cmd_type_to_handler_idx`, `crc16_ccitt`, `epd_image_load_xor_verify_crc` |
| `rf_hackrf_tx_poc.py` | **Transmisión RF con HackRF**: construye la trama (beacon 6B claro / sesión 26B AES) y la sintetiza a **2-FSK IQ** para `hackrf_transfer` | §7 / protocolo | parámetros PHY **confirmados por captura SDR** (2-FSK 100/500 kbaud, freq=2400+canal/2, sync `0x52567853`, CRC-16/AUG-CCITT, AES-ECB); ver [rf-capture-findings](../docs/rf-capture-findings.md) |
| `rf_hackrf_rx_poc.py` | **Recepción/análisis RF con HackRF**: captura IQ (`hackrf_transfer -r`), demodula 2-FSK y **deduce los 4 parámetros de capa física** marcados `[VERIFICAR]` en el TX (preámbulo, sync word, whitening, CRC HW) | §7 / protocolo | demodulador FM + inferencia por CRC (numpy); valida el round-trip con el TX PoC sin hardware (`selftest`) |
| `rf_led_unauth_poc.py` | **Control no autenticado de LED/parámetros por RF**: dribla la FSM real con una trama **clase 0x80 (en claro)** — la puerta AES **no se invoca** — y alcanza el control de LED/patrón **sin la clave** (gated solo por un id de 2 B con valor de fábrica `0x48EC`) | F-12 / V-11 | `app_proto_state_machine`, `app_cmd_type_to_handler_idx`, `app_cmd_h80_params` (0x7108), `app_led_params_apply_post_sems`, `app_led_set_three_on` |
| `nfc_f13_poc.py` | **Fuga de identidad de nodo por NFC sin autenticar** (`cmd 5`): con el flag de puerta en 0 y `Lc==5`, el firmware copia 20 B de identidad (identidad **sintética** plantada) y los emite, con la auth nunca invocada | F-13 | `nfc_t4t_session_loop` (0x18C4, cmd5 0x1AFE), `g_nfc_tag_identity` (0x200029EA) |
| `nfc_f10_poc.py` | **OOB write en el parser APDU NFC** (UPDATE BINARY): el `memcpy` real escribe en `0x11000000 + 256·P1 + P2` (destino que dicta el lector, sin clamp), pre-auth | F-10 / V-9 | `nfc_t4t_session_loop` (0x18C4, UPDATE 0x1BA8), `memcpy___` |
| `ota_f02_poc.py` | **OTA del BIM sin validar destino/longitud**: el verify real acepta imágenes con `dst` en el BIM (0x1E000) o CCFG y escribe el registro OTA con ese `dst` | F-02 / V-2 | `app_ota_image_verify_and_reset` (0x4948) |
| `ota_f03_poc.py` | **OOB write por índice de bloque OTA**: el handler real enruta `idx` del paquete a `dest=0xF000+20·(idx−1)` sin clamp; `idx=2945` → `0x1D600` (registro OTA del BIM) | F-03 / V-3 | `app_cmd_h20_image_block_store` (0x5818), `cb` (0xC74C) |
| `ota_f04_poc.py` | **Sin anti-rollback**: el verify real acepta una imagen **antigua** igual que una nueva; el registro OTA no lleva versión | F-04 / V-4 | `app_ota_image_verify_and_reset` (0x4948) |
| `aes_ecb_f07_poc.py` | **AES-ECB sin MAC** (demostración cripto): bloques iguales → ciphertext igual (fuga de patrón) y reordenado de bloques descifra sin detección (maleabilidad) | F-07 / V-6 | Ninguno: cripto Python con clave ficticia |
| `nfc_f08_poc.py` | **Challenge-response NFC AES-ECB débil** (demostración cripto): respuesta determinista (sin TRNG) → **replay** de un par (nonce,resp) capturado; datos sin MAC | F-08 / V-7 | Ninguno: cripto Python con clave ficticia |

### `nfc_f09_poc.py`
Desde una sesión NFC **fría** (sin auth), inyecta `SELECT → SELECT → READ BINARY` con
offset fuera de rango; el código real calcula `ptr=0x20004014` (clave de transporte) y la
transmite por NFC, con el flag de auth en 0 y sin ejecutar el challenge AES. Control
negativo con offset válido. *(La prueba física descrita en F-09 solo acredita activación y primer SELECT
sin autenticación, no la lectura OOB ni la extracción de clave en hardware.)*

### `ota_f01_poc.py`
Construye una imagen OTA de firmware (clave imaginaria para el transporte, MD5 de
integridad) y ejecuta `app_ota_image_verify_and_reset`: la **acepta** (escribe registro
pendiente `0x66886688` + reset). Tamper del payload con MD5 viejo → rechazo; tamper + MD5
recomputado (sin clave) → aceptado de nuevo ⇒ **no hay firma**, solo integridad.

### `epd_hola_mundo_poc.py`
Decodifica los slots de display reales del dump (valida el formato SSD1675B 122×250) y
renderiza "Hola mundo" a ese mismo formato. Salidas PNG en el scratchpad.

### `epd_delivery_poc.py`
Recorre el §12.6: transporte AES-128-ECB (clave imaginaria, modela el CRYPTO HW) →
descifrado → **puerta de aceptación real** `epd_image_load_xor_verify_crc` → ensamblado del
slot → decodificación a PNG ("Hola mundo"). **Hallazgo:** el panel es `EPD_type=2`
(rojo-capaz); para imagen **completa** el CRC se *guarda*, no se compara ⇒ la imagen
completa ni siquiera está protegida por CRC (la verificación solo aplica a deltas/type-1).

### `rf_commands_poc.py`
Referencia **dinámica** del protocolo: ejecuta los clasificadores reales para mapear
`pkt[0]&0xE0` → handler en **beacon** (6 B, en claro), **sesión** (26 B, AES salvo
`0x60/0x80/0xE0`) y **bloque OTA** (estado 20). Incluye plantillas de trama anotadas y la
sección **E (gate de clave)**: con AES(clave correcta/incorrecta) + `crc16_ccitt` real,
compara una clave correcta y otra incorrecta en ese caso de prueba. Un CRC16 no es una prueba
criptográfica de autenticidad y puede presentar colisiones; el ensayo no demuestra exclusividad de clave. La imagen EPD entra
por **clase 0x40 → handler 11**; el firmware OTA por **clase 0x20**.

### `rf_to_epd_poc.py`
Cierra el camino completo **RF → EPD**. **Fase 1:** dribla la máquina de estados **real**
`app_proto_state_machine` desde el estado 17 con una trama de sesión clase 0x40; se stubean
la recepción RF (inyecta la trama), el AES (CRYPTO HW no emulable → descifrado con clave
imaginaria) y el CRC de trama, mientras el **clasificador real** enruta la clase 0x40 al
**handler 11** y la FSM **despacha** el store de imagen (que postea el **evento 0x40**).
**Fase 2:** del evento 0x40 a los píxeles mediante la **puerta de aceptación real**
`epd_image_load_xor_verify_crc` → slot → PNG "Hola mundo". Es el eslabón que faltaba entre
`rf_commands_poc.py` (clasificación) y `epd_delivery_poc.py` (mitad trasera).
**Encuadre de trama REAL** (reversado a byte, 2026-11-13): la trama inyectada y el troceo usan el
layout exacto del firmware — chunk `0x3CAC` (`[0]=0x40|subtipo`, `[1..2]`=índice LE con `flag<<14`,
`[4..24)`=20 B datos), sesión con `[8..24)` = bloque AES-128-ECB y CRC16 **salado** con
`g_node_radio_ids+7`, y record gfx opcode-3 (cab. 19 B + plano + terminador `0x76`). Verifica que el
buffer se reparte en 202 chunks de 20 B y se reensambla idéntico. Sigue siendo **análisis en
emulación**: no modula ni transmite nada.

### `rf_hackrf_tx_poc.py`
Modelo Python de síntesis IQ. Genera un fichero y contiene una opción de emisión con
confirmación, desactivada por defecto. La clave predeterminada no impide suministrar otra.
No se ha demostrado interoperabilidad RF con una etiqueta en los materiales publicados.

**Límite adicional de fidelidad:** no solo faltan parámetros PHY: la construcción de la
sesión del TX está simplificada respecto al layout, cifrado y CRC de sesión documentados
en la arquitectura y en los extractos del IDB. Su propio código califica partes de
"didácticas". Por tanto no es una implementación byte a byte del protocolo real, y ajustar
los parámetros PHY no basta para validarla. Esta revisión no modifica ni completa el generador.
Los avisos de laboratorio no constituyen una restricción técnica ni una garantía legal.

### `rf_hackrf_rx_poc.py`
Analizador Python con búsqueda de candidatos PHY bajo las hipótesis de su modelo. No se
aporta una captura real que demuestre recuperación correcta de parámetros de una etiqueta.
Sus resultados necesitan corroboración independiente; no garantizan compatibilidad del TX.
Tres subcomandos:

- `capture` — lanza `hackrf_transfer -r` en el canal/baud indicados (escucha **pasiva** de tu propio
  enlace de laboratorio); graba un `.c8`.
- `analyze` — carga el `.c8`, recorta la ráfaga, **discrimina FM**, barre la fase de símbolo y,
  desde el preámbulo, prueba `{offset, sync 16/32b, MSB/LSB, whitening on/off, init CRC}`;
  declara los parámetros cuando el **CRC16-XMODEM cuadra** (criterio de selección susceptible de colisiones y
  falsos positivos; necesita corroboración con capturas independientes). Imprime el bloque `PHY_PARAMS` listo para pegar en el TX. Con `-v`/`--verbose`
  vuelca además el **bitstream crudo** demodulado y la segmentación preámbulo/sync/payload (en el aire
  y de-whitened, con el corte cuerpo↔CRC).
- `selftest` — valida el demodulador **sin hardware**: el TX PoC sintetiza una trama de parámetros
  conocidos, pasa por un canal ideal (ruido suave) y este RX la recupera. Comprueba que recupera la
  sync word exacta. *(Verificado: recupera preámbulo 4 B, sync `0x930B51DE`, whitening y CRC init.)*

> **Honestidad técnica.** El `selftest` comprueba un caso de ida y vuelta de la cadena
> sobre IQ *sintético del propio TX*. No demuestra corrección general, ausencia de errores
> compartidos entre TX/RX ni los valores reales del enlace.
> Los valores reales del enlace se obtuvieron con `analyze` sobre una **captura SDR real** de un
> *heartbeat* (HackRF One, recepción pasiva en 2401 MHz): los 4 parámetros quedaron **confirmados**
> (preámbulo `0xAA`, sync `0x52567853`, sin whitening, CRC-16/AUG-CCITT init `0x1D0F`) — ver
> [rf-capture-findings](../docs/rf-capture-findings.md).
> RX es pasivo; no extrae ni descifra claves (el cuerpo de sesión sigue siendo AES-ECB) — solo
> reconstruye la **estructura de capa física** que faltaba para documentar el protocolo.

### `nfc_f13_poc.py`
Dribla la FSM real de `nfc_t4t_session_loop` desde sesión fría (0→3→4). Con el flag de puerta
`byte_20003C4B` en 0 y una trama cuyo `Lc==5` (y que no es un SELECT), el firmware entra en el
camino de `cmd 5`: hace `memcpy(v6+97, g_nfc_tag_identity, 0x14)` y emite los 20 B por el FIFO, con
el flag de auth siempre en 0 y `nfc_cmd_dispatch_aes_auth` **nunca** ejecutado. La identidad se
**planta sintética** (`SYNTHETIC-NODE-ID-20`), no es la de ninguna unidad. En hardware real el flag
se baja encadenando operaciones T4T estándar; aquí se parte de flag=0 para aislar la fuga.

### `nfc_f10_poc.py`
Reutiliza la secuencia `SELECT→SELECT` y envía un **UPDATE BINARY** con `P1/P2` grandes: el `memcpy`
real del firmware escribe en `dest = 0x11000000 + 256·P1 + P2` (sin comprobar rango), confirmado
leyendo el marcador aterrizado en esa dirección GPRAM elegida por el lector. Pre-auth (la puerta AES
no interviene). No escribe flash de la app; demuestra el destino controlado y la ausencia de clamp.

### `ota_f02_poc.py`
Fabrica imágenes OTA válidas (MD5 correcto, clave ficticia) con `dst` apuntando **fuera de la app**
—al BIM (0x1E000) y al CCFG— y ejecuta el verify real `app_ota_image_verify_and_reset`: las **acepta**
y escribe el registro OTA (`magic 0x66886688`) con ese `dst`. El BIM copiaría `len` bytes ahí sin
acotar ⇒ sobrescritura del propio bootloader. Encadena con F-01 (forjar el registro) o F-03.

### `ota_f03_poc.py`
Conduce el handler real `app_cmd_h20_image_block_store` con varios índices de bloque y captura el
destino que recibe `cb` (`ProgramFlash`), interceptado (no se escribe flash). Confirma `idx=1→0xF000`,
`idx=2867→0x1CFE8` (fin de staging) e `idx=2945→0x1D600` (**fuera de staging**, el registro OTA del
BIM): el destino lo fija el `idx` del paquete, sin clamp. Precondición real: clave de transporte (el
bloque se valida AES+CRC antes de escribir); el PoC aísla el fallo de bounds-check posterior.

### `ota_f04_poc.py`
Ejecuta el verify real sobre una imagen "nueva" y otra "antigua" (ambas válidas) y muestra que **las
dos se aceptan**: no hay comparación de versión/secuencia y el registro OTA no lleva versión, así que
el BIM no puede rechazar un downgrade (reinstalar una build vieja con un fallo conocido).

### `aes_ecb_f07_poc.py`
Demostración criptográfica (sin firmware, clave **ficticia**): (a) con bloques de plaintext repetidos,
el ciphertext AES-ECB repite bloques idénticos (fuga de patrón, p. ej. en zonas planas de una imagen
e-paper); (b) reordenar dos bloques de ciphertext produce un plaintext manipulado que descifra sin
error alguno (maleabilidad por ausencia de MAC/encadenamiento). Ilustra la propiedad del **modo**.

### `nfc_f08_poc.py`
Demostración criptográfica (sin firmware, clave **ficticia**): el reto-respuesta `AES-ECB(clave,nonce)`
es **determinista**; como el firmware no usa el TRNG, un `nonce` reutilizado permite **replay** de un
par (nonce, respuesta) capturado sin conocer la clave; y los datos del canal (AES-ECB sin MAC) filtran
patrón y son reordenables. Modela por qué el canal privilegiado NFC es débil aun con clave secreta.

### PoC no aplicables: F-05 y F-06
- **F-05 (interfaces de depuración / acceso físico):** es un **hecho de hardware/configuración**
  (cabecera JTAG/SWD poblada, `CDBGEN`), no una ruta de código ejecutable en emulación. No admite PoC
  de firmware; la evidencia es la foto del PCB (§14.1 de la arquitectura) y la configuración de debug.
- **F-06 (ruta de flash externa muerta):** hallazgo **informativo** (código de TI no alcanzable en
  esta unidad). No hay comportamiento explotable que demostrar; por diseño no tiene PoC.

## Nota sobre el AES de transporte

El AES de sesión (`app_aes_block16_session_by_keysel`) y el de la OTA usan el periférico
**CRYPTO** del CC2640 (`0x40024000`), que Unicorn no emula. Por eso en todos los PoC el
AES se **modela en Python** (AES-128-ECB, el modo que usa el firmware) con clave imaginaria,
mientras que la lógica de **aceptación/integridad** (MD5, CRC16, parser APDU, clasificadores)
se ejecuta del binario en los scripts que realmente usan Unicorn. El render de imagen y
TX/RX implementan sus propias rutinas Python, no esas funciones del firmware.

## Clave transversal

En las rutas OTA/display analizadas no se identificó firma ni MAC adicional a la
**clave simétrica de transporte**. No debe confundirse con la clave NFC separada (F-08).
El análisis describe `0xFF` en la unidad sin aprovisionar; el PoC NFC planta una clave sintética.
La extracción de una clave de una unidad **aprovisionada** por F-09 se demostró **físicamente sobre
hardware propio** (ver F-09 en hallazgos); su **valor no se publica** y el alcance a un parque sigue
condicionado a que otras unidades compartan clave.
