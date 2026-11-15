# PoCs educativas — firmware ESL Hanshow (CC2640R2F)

Conjunto de pruebas de concepto **educativas** que ejecutan el **código real** del
firmware en **emulación (Unicorn)** sobre el dump **NO provisionado**, con **claves AES
imaginarias**. Acompañan al reversing (`firmware-architecture.md`, `security-findings.md`)
y demuestran dinámicamente los hallazgos.

> **Alcance y límites (común a todas).** Nada aquí es desplegable contra hardware real:
> se ejecuta en emulación, sobre un dump sin aprovisionar (claves reales = `0xFF`), con
> claves **imaginarias**, y **sin** framing/temporización/transmisión RF reales. Sirven
> para entender y verificar el firmware, no para atacar equipos. El volcado de la clave
> real, la imagen modificada funcional y la entrega sobre silicio se reservan a
> **divulgación coordinada** con el fabricante (ver `psirt-demo-guion.md`).

## Entorno

```bash
# venv con dependencias (una vez), en la raíz del proyecto
python3 -m venv .venv
./.venv/bin/pip install unicorn pycryptodome Pillow numpy

# ejecutar cualquiera
./.venv/bin/python <script>.py
#   o:  source .venv/bin/activate   &&   python <script>.py
```

> Nota: NO uses el `python` del sistema directamente (`python <script>.py`) —
> faltarán las dependencias (`ModuleNotFoundError: No module named 'Crypto'`).
> Usa el intérprete del venv.

Imágenes que cargan los PoC (en la raíz del proyecto):
`flash_original.bin` (@0x0), `rom_original.bin` (@0x10000000), `ram_original.bin` (@0x20000000).

## Los PoC

| Script | Qué demuestra | Hallazgo | Firmware REAL ejecutado |
|--------|---------------|----------|--------------------------|
| `nfc_f09_poc.py` | Lectura OOB en el parser APDU NFC → fuga de la clave de transporte **sin autenticar** | F-09 / V-8 | `nfc_t4t_session_loop` (0x18C4), sitio TX 0x1D34 |
| `ota_f01_poc.py` | La OTA de **firmware** no verifica firma: acepta imágenes con solo clave+MD5 | F-01 / V-1 | `app_ota_image_verify_and_reset` (0x4948), MD5 |
| `epd_hola_mundo_poc.py` | Render "Hola mundo" al formato nativo del panel; valida formato con slots reales | pipeline §12 | `crc16_ccitt` (0xCA4C) |
| `epd_delivery_poc.py` | Proceso de **entrega de imagen** a la EPD (transporte→aceptación→slot→píxeles) | §12.6 / display | `crc16_ccitt`, `epd_image_load_xor_verify_crc` (0x47FC) |
| `rf_commands_poc.py` | Espacio de **comandos RF** (beacon/sesión/OTA) con rutas verificadas + gate de clave | §12.6 / protocolo | `app_bcn/cmd/image_blk_type_to_handler_idx`, `crc16_ccitt` |
| `rf_to_epd_poc.py` | Camino **RF → actualización de imagen EPD** por la máquina de estados real (recepción → evento 0x40 → píxeles) | §12.6 end-to-end | `app_proto_state_machine`, `app_cmd_type_to_handler_idx`, `crc16_ccitt`, `epd_image_load_xor_verify_crc` |
| `rf_hackrf_tx_poc.py` | **Transmisión RF con HackRF**: construye la trama (beacon 6B claro / sesión 26B AES) y la sintetiza a **2-FSK IQ** para `hackrf_transfer` | §7 / protocolo | parámetros PHY reverseados (2-FSK 186 kHz, 100/500 kbaud, freq=2400+canal/2, CRC16-XMODEM, AES-ECB) modelados en Python |
| `rf_hackrf_rx_poc.py` | **Recepción/análisis RF con HackRF**: captura IQ (`hackrf_transfer -r`), demodula 2-FSK y **deduce los 4 parámetros de capa física** marcados `[VERIFICAR]` en el TX (preámbulo, sync word, whitening, CRC HW) | §7 / protocolo | demodulador FM + inferencia por CRC (numpy); valida el round-trip con el TX PoC sin hardware (`selftest`) |

### `nfc_f09_poc.py`
Desde una sesión NFC **fría** (sin auth), inyecta `SELECT → SELECT → READ BINARY` con
offset fuera de rango; el código real calcula `ptr=0x20004014` (clave de transporte) y la
transmite por NFC, con el flag de auth en 0 y sin ejecutar el challenge AES. Control
negativo con offset válido. *(Confirmado también sobre silicio por alcanzabilidad pre-auth;
ver F-09.)*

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
demuestra que solo la clave correcta produce tramas cuyo CRC cuadra. La imagen EPD entra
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
Pasa del "qué acepta el firmware" al "cómo se pone en el aire". Encadena **capa de aplicación**
(beacon 6B en claro / sesión 26B con CRC16-XMODEM + AES-128-ECB) → **capa física** (preámbulo +
sync word + whitening PN9 + CRC del radio) → **modulación 2-FSK** (desv. 186 kHz, 100/500 kbaud) →
**IQ int8** (`.c8`) listo para `hackrf_transfer` a `2400+canal/2` MHz. Por defecto **no transmite**:
escribe el fichero IQ e imprime el comando; solo emite con `--transmit` y tras confirmación.

> **A diferencia de los demás PoC, este sí produce una trama transmitible** — por eso está acotado
> con cuidado: (1) **laboratorio / tu propia etiqueta**, en el marco de divulgación coordinada; (2)
> usa la **clave por defecto `0xFF…` (sin aprovisionar)**, así que solo "habla" con una unidad de
> laboratorio de esa misma clave, **no** con unidades de campo aprovisionadas (su clave real no está
> aquí ni se maneja); (3) **emitir en 2.4 GHz es responsabilidad legal del usuario** y puede
> interferir. Honestidad técnica: los parámetros de **aplicación** están confirmados del firmware,
> pero 4 parámetros de **capa física** (longitud de preámbulo, **valor** de la sync word, whitening
> on/off, CRC del radio) el firmware los arma en RAM y **no** son recuperables del dump estático: el
> script lleva valores GenFSK típicos del CC26xx y una **sync word placeholder**, a confirmar con una
> **captura SDR del intercambio real** antes de esperar un ACK de la etiqueta. Está todo marcado en la
> cabecera del script (sección `PHY_PARAMS`).

### `rf_hackrf_rx_poc.py`
El **cierre del ciclo** del `rf_hackrf_tx_poc.py`: lo que el TX no puede sacar del dump estático
(preámbulo, **valor** de la sync word, whitening PN9 on/off, CRC HW del radio) este RX lo **recupera
de una captura real**. Tres subcomandos:

- `capture` — lanza `hackrf_transfer -r` en el canal/baud indicados (escucha **pasiva** de tu propio
  enlace de laboratorio); graba un `.c8`.
- `analyze` — carga el `.c8`, recorta la ráfaga, **discrimina FM**, barre la fase de símbolo y,
  desde el preámbulo, prueba `{offset, sync 16/32b, MSB/LSB, whitening on/off, init CRC}`;
  declara los parámetros cuando el **CRC16-XMODEM cuadra** (validador fuerte → sin falsos positivos
  de alineación). Imprime el bloque `PHY_PARAMS` listo para pegar en el TX. Con `-v`/`--verbose`
  vuelca además el **bitstream crudo** demodulado y la segmentación preámbulo/sync/payload (en el aire
  y de-whitened, con el corte cuerpo↔CRC).
- `selftest` — valida el demodulador **sin hardware**: el TX PoC sintetiza una trama de parámetros
  conocidos, pasa por un canal ideal (ruido suave) y este RX la recupera. Comprueba que recupera la
  sync word exacta. *(Verificado: recupera preámbulo 4 B, sync `0x930B51DE`, whitening y CRC init.)*

> **Honestidad técnica.** El `selftest` demuestra que la **cadena de demodulación e inferencia es
> correcta**, pero sobre IQ *sintético del propio TX*: confirma la mecánica, no los valores reales.
> Los valores verdaderos de los 4 parámetros `[VERIFICAR]` solo salen de `analyze` sobre una **captura
> real de tu etiqueta**. Aquí no hay placa HackRF conectada, así que la captura la ejecutas tú.
> RX es pasivo; no extrae ni descifra claves (el cuerpo de sesión sigue siendo AES-ECB) — solo
> reconstruye la **estructura de capa física** que faltaba para documentar el protocolo.

## Nota sobre el AES de transporte

El AES de sesión (`app_aes_block16_session_by_keysel`) y el de la OTA usan el periférico
**CRYPTO** del CC2640 (`0x40024000`), que Unicorn no emula. Por eso en todos los PoC el
AES se **modela en Python** (AES-128-ECB, el modo que usa el firmware) con clave imaginaria,
mientras que la lógica de **aceptación/integridad** (MD5, CRC16, parser APDU, clasificadores)
sí se ejecuta del binario real. Esta separación está anotada en cada script.

## Clave transversal

En todas las vías el único cerrojo criptográfico es la **clave simétrica de transporte**;
**no hay firma/autenticidad** en ningún punto (OTA ni display). En el dump **no
provisionado** esa clave vale `0xFF` (valor por defecto conocido). El riesgo real aparece en
unidades **provisionadas**, donde F-09 permite extraer esa clave por NFC sin autenticar.
