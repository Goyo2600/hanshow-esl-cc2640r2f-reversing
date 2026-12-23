# Hallazgos de seguridad — firmware ESL Hanshow (TI CC2640R2F)

Resultado del reversing en IDA Pro. El fabricante se identifica por la cadena `hanshow test`
presente en el BIM. Los hallazgos describen el **modelo de confianza del arranque y de la
actualización OTA**; cada uno indica su precondición, impacto y nivel de confianza.

> **Estado:** informe de investigación publicado; no validado por el fabricante.
> Los 13 identificadores incluyen F-06 informativo; no equivalen a 13 vulnerabilidades
> confirmadas de forma independiente. Las severidades son estimaciones del análisis, no CVSS
> validados ni CVE asignados en este repositorio.
> Las unidades analizadas están **sin provisionar** (NV de claves borrada); varias conclusiones sobre
> el material de clave se infieren del código, no de valores reales.
> **Lectura de los impactos (calibrada a lo demostrado):** sobre **las propias unidades del
> investigador, en banco de laboratorio**, se han **demostrado físicamente**: la **extracción de la
> clave de transporte aprovisionada por NFC sin autenticar** (F-09), el **control del LED por RF**
> (F-12), la **entrega de imagen por RF con refresco autónomo del panel** (F-11) y la **fuga de
> identidad de nodo por NFC sin autenticar** (F-13, sobre 3 unidades con un lector ISO14443-4). **No**
> se ha demostrado el **alcance a todo un parque**: sigue siendo una consecuencia potencial
> condicionada a que otras unidades compartan clave y configuración, lo que aquí no se ha comprobado.
> La emulación Unicorn usa *stubs* y claves sintéticas; las afirmaciones físicas provienen de pruebas
> sobre hardware propio. Véase [la revisión de consistencia](consistency-review.md).

---

## Resumen

El firmware **no realiza ninguna verificación criptográfica de autenticidad** de la imagen, ni en
el gestor de arranque (BIM) ni en la aplicación. La integridad se comprueba solo con
**CRC16-CCITT** (BIM) y **MD5 sin clave** (app). El **AES-128 presente protege únicamente la
confidencialidad del transporte** por radio, no la autenticidad del origen. Toda la seguridad del
canal OTA descansa, por tanto, en el **secreto de una clave AES simétrica de transporte** que se
**provisiona por radio** y se guarda en NV: quien obtenga esa clave (de un gateway, de la
herramienta de provisioning, o volcándola de una unidad por la vía física de F-05) puede construir
imágenes que el dispositivo aceptará y ejecutará.

Además, la rutina de copia del BIM no valida destino ni longitud (F-02), el canal OTA permite
escribir fuera de la zona de descarga (F-03), no hay anti-rollback (F-04), y las interfaces de
depuración del SoC están habilitadas (F-05).

---

## Modelo de confianza observado (arranque y actualización)

- **Arranque:** ROM → CCFG `IMAGE_VALID_CONF=0x1E000` → `bim_reset_handler` (0x1F264) →
  `bim_main` (0x1F294) → `bim_boot_decide_and_jump` (0x1E390) → `bim_jump_to_image`.
- **Descarga OTA (app):** estado 21 FSM (`app_cmd_h20_image_block_store`) escribe bloques de 20 B
  **ya descifrados** en flash interna; staging real `0xF000–0x1CFFF`.
- **Commit (app):** evento `0x2000` (`app_ota_image_verify_and_reset`, 0x4948) verifica ids + MD5,
  escribe el registro de 19 B en `0x1D600` `{crc16, magic=0x66886688, src, dst, len, flag}`, resetea.
- **Apply (BIM):** valida CRC16, borra destino, copia origen→destino en bloques de 4 KB con
  relectura (≤5 intentos), marca `magic=0x99779977`, resetea.
- **Material de clave AES:** 4 slots de 16 B (AES-128) + 1 B de parámetro (= índice de slot del
  keystore CRYPTO) cada uno, en `g_aes_key_sel` (RAM 0x20004014). Se **provisionan por RF** (opcodes
  de config 10/11), se persisten en NV (`0x1DA00`, 37 B + CRC16) y se cargan al arranque. No son
  constantes en flash ni derivadas de serial. Selector dinámico para sesión; slot fijo para imagen OTA.
- **Modo AES = ECB, confirmado desde la app (confianza alta).** `Crypto_Operations` (0x2EF0) despacha
  por `param->bEncrypt`: 0/1→CCM-encrypt, 2/3→CCM-decrypt, **4/5→`CRYPTOAesEcb`**, 6/7→`CRYPTOAesCbc`;
  **no hay ruta CTR**. Las envolturas de transporte y de imagen OTA fijan `bEncrypt=5` →
  `CRYPTOAesEcb(..., encrypt=false)` = **ECB descifrado de un bloque de 16 B**
  (`crypto_aes128_ecb_decrypt_block`, 0x8C7C; par de cifrado 0x8CFA). **Sin IV/nonce/contador ni
  encadenamiento**: cada bloque de 16 B se transforma independiente con la misma clave. Implicación:
  ECB en imágenes e-paper (muy repetitivas) **filtra patrones de 16 B** del contenido y permite
  detectar imágenes repetidas; sin MAC, habilita además reordenado/repetición de bloques.

---

## Hallazgos

### F-01 · Ausencia de autenticidad del firmware (arranque de imagen no firmada)
- **Severidad:** Alta (defecto de diseño; explotable mediante compromiso de la clave de transporte).
- **Precondición:** disponer de la **clave AES-128 de transporte** del despliegue. Vías: volcado de
  una unidad desplegada por la interfaz física (ver **F-05**), gateway o herramienta de provisioning
  comprometidos, o filtración de la clave. **No** es explotable por un atacante remoto sin esa clave.
- **Descripción:** ni el BIM ni la app verifican una **firma criptográfica** de autenticidad. El BIM
  comprueba CRC16-CCITT; la app, MD5 **sin clave**; el AES-128 solo cifra el transporte y no se
  acompaña de MAC ni firma sobre el resultado. Toda la autenticidad del canal se reduce al secreto de
  una clave simétrica compartida.
- **Impacto:** ejecución de firmware arbitrario tras el siguiente arranque, entregable por RF a todas
  las unidades que compartan la clave.
- **Factor que determina el alcance:** **cuántas unidades comparten una misma clave** (por etiqueta /
  por gateway / por despliegue). Si la clave es común a un parque amplio, el compromiso de una sola
  unidad (F-05) escala a todo ese parque por RF. *Pendiente de confirmar con el fabricante.*
- **Ubicación:** `app_aes_block16_session_by_keysel` (0x9954), `app_aes_block16_ota_image` (0xA8F8),
  `g_aes_key_sel` (0x20004014); verificación MD5 en `app_ota_image_verify_and_reset` (0x4948);
  `bim_ota_record_load_is_pending` (0x1F07C, antes mal llamada `app_flash_signature_check` — **no**
  verifica firma).
- **Confianza:** alta según el análisis estático publicado (ausencia de firma y esquema de clave).
  El modo ECB se identifica desde el dispatcher y las envolturas de la app, como se documenta
  arriba y en F-07; la antigua duda ECB/CTR queda sustituida por esa evidencia. La primitiva
  hardware CRYPTO no se ejecuta en Unicorn: se modela en Python.

### F-02 · Copia OTA del BIM sin validación de destino ni longitud
- **Severidad:** Alta.
- **Precondición:** control del registro OTA en `0x1D600` (vía F-01, o vía F-03 en unidad sin
  provisionar, o F-05).
- **Descripción:** el BIM copia `len` bytes de `src` a `dst` según el registro, **sin acotar** el
  rango. Corre **antes** de que la app active su protección de escritura
  (`hal_flash_write_protect_17_sectors`), que además se pierde en cada reset.
- **Impacto:** sobrescritura del **propio BIM** o del **CCFG** → bricking persistente o gestor de
  arranque modificado.
- **PoC (emulación):** `pocs/ota_f02_poc.py` — el verify real (0x4948) acepta imágenes con `dst` en
  el BIM (0x1E000) o CCFG y escribe el registro OTA con ese destino, sin validar rango.
- **Confianza:** alta.

### F-03 · Escritura fuera de límites por índice de bloque en la descarga OTA
- **Severidad:** Alta (condicionada a la clave de transporte).
- **Precondición:** entrega de paquetes OTA válidos → requiere la **clave de transporte** (el bloque
  se valida con AES + CRC16 antes de escribirse). No alcanzable por atacante remoto sin credenciales.
- **Descripción:** `cb()` escribe en `0xF000 + 20·(idx−1)` sin comprobar el destino. `idx` es un
  campo de 14 bits; validaciones: 2 bits altos ∈ {0,3}, `idx ≤ 6000`, y un bitmap (0x20001E34)
  inicializado a 0xFF, de modo que todo `idx` 1..6000 pasa en su primera recepción. El staging real
  solo llega a `idx` 2867.

  | idx | dirección | zona |
  |-----|-----------|------|
  | 1..2867 | 0xF000..0x1CFFC | staging real ✔ |
  | 2868..3072 | 0x1CFFC..0x1E000 | página NV 0x1D000 (sector 29, no protegido) |
  | 3073+ | 0x1E000+ | BIM (sectores 30/31 protegidos → la escritura falla) |
  | →6000 | >0x20000 | fuera de flash |

  La ventana OOB (idx 2868..3072) cubre el **registro OTA del BIM** (`0x1D600`), el **almacén de
  claves AES** (`0x1DA00`), el marcador de test (`0x1DA40`) y el **CRC de la página NV** (`0x1DFFE`).
- **Matiz de explotación:** `ProgramFlash` solo hace AND (1→0). Sobre bytes ya borrados (0xFF) el AND
  equivale a **escritura arbitraria**; en una unidad **sin provisionar** (0x1D600/0x1DA00 a 0xFF) un
  atacante puede **forjar un registro OTA del BIM válido** o **inyectar claves AES**, encadenando con
  F-02 hacia compromiso persistente del BIM.
- **Impacto:** escritura dirigida sobre config NV, almacén de claves y registro de arranque desde el
  canal OTA.
- **Mitigación recomendada:** **rechazar índices cuyo destino supere `0x1CFFF`** (no basta `idx ≤ 6000`).
- **Ubicación:** `app_cmd_h20_image_block_store` (0x5818), `cb` (0xC74C),
  `app_bitmap_clear_bit_checked` (0xB778), bitmap `0x20001E34`.
- **PoC (emulación):** `pocs/ota_f03_poc.py` — conduce el handler real (0x5818) con varios `idx` y
  captura el destino que recibe `cb`; `idx=2945` → `0x1D600` (registro OTA del BIM), sin clamp.
- **Confianza:** alta en la mecánica y el mapa de direcciones; media en el encadenamiento completo con
  el BIM (depende del estado de borrado de la NV en el momento del ataque).

### F-04 · Sin protección anti-rollback ni control de versión
- **Severidad:** Media.
- **Descripción:** el apply no compara versión; el magic es solo pendiente/aplicado. Una imagen
  anterior (p. ej. con un fallo conocido) se acepta igual.
- **PoC (emulación):** `pocs/ota_f04_poc.py` — el verify real acepta una imagen antigua igual que una
  nueva; el registro OTA no lleva versión que el BIM pueda comparar.
- **Confianza:** alta.

### F-05 · Interfaces de depuración y acceso físico habilitados
- **Severidad:** Alta (requiere acceso físico).
- **Descripción:** bootloader serie de la ROM habilitado (backdoor en **DIO15**, activo bajo),
  **DAP/JTAG** habilitado, y sin protección de escritura en `CCFG_PROT` en la unidad analizada.
- **Impacto:** con acceso físico, lectura/escritura de flash y control del dispositivo. **Es la vía
  realista para obtener la clave de transporte** (volcado de NV `0x1DA00`) y, con ella, habilitar
  F-01 a distancia sobre el resto del parque.
- **Confirmación física (foto del PCB):** la placa `HS_EL5102_9M_51_00` lleva una **cabecera de
  test poblada** (2×4, soldada) rotulada en silk `TEST · RXD · TMS · VCC / TXD · TCK · NRST · GND`,
  es decir **JTAG/SWD (TMS/TCK/NRST), UART de servicio (RXD/TXD) y el pin TEST** (entrada al
  bootloader ROM) accesibles directamente. No solo las fusibles están abiertas (CCFG): el arnés de
  depuración se deja **físicamente expuesto en la unidad fotografiada**. No se ha comprobado que esta
  configuración sea común a unidades de producción aprovisionadas. Ver §14.1 de `firmware-architecture.md`.
- **Confianza:** alta (CCFG + evidencia física en placa).

### F-06 · (Informativo) Ruta de flash externa muerta
- **Severidad:** Informativa.
- **Descripción:** `g_bim_ext_flash_ops` son los `ExtFlash_*` de TI para la LaunchPad CC2640R2
  (MX25R8035F, SSI0, CS=DIO20): código de ejemplo **sin usar**. Selector (bit24 de `0x1FF66`) = 0 y
  `bim_image_route_select_open` falla aun forzándolo. Se documenta para descartarlo como superficie.
  (CS renombrado de `setpin_EPD_POWER_ON_*` a `bim_ext_flash_cs_assert/deassert`.)
- **Confianza:** alta.

---

## Modelo de amenaza (transversal)

- **Atacante remoto sin credenciales:** **no** puede explotar F-01 ni F-03 — el canal OTA exige la
  clave AES de transporte. Esta es la corrección clave frente a una primera lectura más alarmista.
- **Atacante con acceso físico a una unidad (F-05):** puede volcar la NV y extraer la clave de
  transporte. Si esa clave es **compartida** por un parque (habitual en ESL: un gateway sirve a
  muchas etiquetas), el compromiso de **una** unidad escala por RF a **todas** las de ese ámbito vía
  F-01, y permite F-02/F-03.
- **Atacante con la clave (gateway/herramienta de provisioning comprometidos):** firmware arbitrario
  por RF sin contacto físico.
- **Atacante con la clave NFC y acceso de proximidad (F-08):** lee/reescribe datos y configuración
  del dispositivo por NFC sin tocar la radio ni el BIM; clave NFC separada de la de transporte.
- **Atacante NFC SIN credenciales, en proximidad (F-09, el peor caso nuevo):** con sólo acercar un
  lector malicioso **extrae la clave AES de transporte** del SRAM (OOB read del parser APDU) y, con
  ella, podría cifrar OTA e imágenes para las unidades que realmente compartan clave y sean
  compatibles con el enlace RF (F-01). No hay una firma criptográfica que "firmar" ni evidencia
  de que todo un parque comparta clave. Elimina la barrera
  de "hace falta JTAG/acceso físico invasivo": basta proximidad NFC a **una** etiqueta. También
  corrupción/DoS por NFC (F-10). Es la vía de ataque de mayor impacto y menor coste del conjunto.
- **Atacante RF con la clave de transporte (F-11, impacto de negocio):** con la clave (extraíble por
  F-09) suplanta el **contenido mostrado** —precio, código de barras— de cualquier etiqueta por una
  sesión RF de clase 0x40, **sin reinicio** ni firmware, y sin control de integridad (imagen completa
  ni siquiera se compara por CRC en `EPD_type=2`). Cadena **F-09 → clave → F-11** = desinformación de
  precio a escala del parque.
- **Nota de diseño:** cifrar el transporte con una clave simétrica compartida no aporta autenticidad
  de origen. La seguridad del parque se reduce al secreto de esa clave y a la ausencia total de firma
  sobre la imagen.

---

## Pendiente de confirmar

- **Ámbito de la clave de transporte** (unidades por clave): es el factor que determina el alcance de
  F-01. Dato del fabricante.
- **Formato de paquete OTA completo** y status 151/152/153 del selector de clave.
- **Quién escribe el marcador de test** (`0x1DA40`) y el **strap DIO2**: el fw de test no está en
  este dump.

---

### F-07 · Cifrado AES en modo ECB sin autenticación de mensaje
- **Severidad:** Media.
- **Descripción:** transporte e imagen OTA se cifran con AES-128 en modo ECB (sin IV) y sin
  MAC ni firma sobre el resultado. Confirmado desde la app: dispatcher `Crypto_Operations`
  (0x2EF0) sin ruta CTR; las envolturas (0x9954, 0xA8F8) invocan `CRYPTOAesEcb` con
  `bEncrypt=5` (descifrar), sin gestión de IV/nonce/contador ni encadenamiento.
- **Impacto:** (a) fuga de patrones — bloques de 16 B idénticos → ciphertext idéntico; en
  imágenes e-paper revela estructura y permite detectar imágenes repetidas sin la clave;
  (b) maleabilidad — sin MAC ni encadenamiento, bloques de 16 B reordenables/repetibles sin
  detección; amplía la superficie de F-01.
- **Ubicación:** `Crypto_Operations` (0x2EF0), `crypto_aes128_ecb_decrypt_block` (0x8C7C),
  `crypto_aes128_ecb_encrypt_block` (0x8CFA), `app_aes_block16_session_by_keysel` (0x9954),
  `app_aes_block16_ota_image` (0xA8F8).
- **PoC (demostración cripto):** `pocs/aes_ecb_f07_poc.py` — con clave ficticia: bloques de plaintext
  iguales → ciphertext igual (fuga de patrón) y reordenado de bloques descifra sin detección (sin MAC).
- **Recomendación:** modo autenticado (AES-GCM/CCM, soportado por el motor) con nonce único.
- **Confianza:** alta.

### F-08 · Canal NFC privilegiado con autenticación AES-ECB débil
- **Severidad:** Media.
- **Descripción:** el firmware emula un **NFC Type-4 Tag** (ISO 7816-4) sobre un frontend SPI
  (SSI1; MOSI=DIO5, MISO=DIO16, CLK=DIO6, CS=DIO4). Además del NDEF de sólo lectura, expone un
  **canal propietario de lectura/escritura de datos y configuración del dispositivo** gateado por
  un challenge-response **AES-128-ECB** con clave simétrica dedicada (`g_nfc_aes_key` @0x20004059):
  el lector pide un nonce (cmd 2), devuelve `AES-ECB(clave, nonce)` (cmd 8) y, si coincide, queda
  autenticado para leer/escribir (cmd 6).
- **Impacto:** (a) quien posea la clave NFC del operador puede operar el canal privilegiado por
  contacto físico NFC, sin pasar por la radio ni por el BIM; (b) la primitiva es la misma AES-ECB
  sin MAC de F-07 → **sin integridad** sobre los datos intercambiados y fuga de patrón; (c) **el
  reto no es aleatorio por HW**: el firmware **no usa el TRNG** (0 referencias a `TRNGNumberGet`
  desde la app) y el nonce se toma de un puntero de contexto → **replay/precomputo** si es estático
  o reutilizado. Si la clave NFC es compartida por el parque, extraerla de una unidad (F-05)
  habilita el canal en todas.
- **Relay NFC→RF (cmd 129/130/131/132/134):** estando autenticado, convierte la etiqueta en
  **emisor** de paquetes propietarios tipo 0x70 con subtipo limitado y **16 B de payload controlado
  por NFC**, pero con su **propio** node-ID y en la **config RF vigente**: **no** permite paquetes
  arbitrarios ni cambiar canal/PHY/potencia/sync word, y el paquete sale en claro + CRC16. Riesgo
  acotado (inyección de un comando propietario hacia el gateway), no "radio arbitraria".
- **Límite del canal *autenticado*:** por el camino **legítimo** (cmd 6, con la clave NFC), el NFC
  no referencia `g_aes_key_sel`: los 19 accesos a 0x20004014 son del camino RF, de config, o de los
  gfx opcodes 10–13 (sólo por RF); `cmd 6` opera sobre la memoria del chip NFC. **PERO esto ya no
  significa que la clave de transporte esté a salvo del NFC:** el parser APDU tiene un OOB read que
  la filtra **sin autenticar** → ver **F-09**. La afirmación previa "no se puede extraer con sólo
  NFC" queda **revocada** por F-09.
- **Precondición:** tanto el read/write (cmd 6) como el relay exigen **estado autenticado** (tras
  VERIFY, cmd 8); no hay comandos privilegiados ni de relay accesibles sin auth.
- **Ubicación:** `nfc_cmd_dispatch_aes_auth` (0x2980), `nfc_t4t_session_loop` (0x18C4),
  `nfc_ndef_record_write` (0x5ED0); relay: `app_pkt_build_cached_26b_seq_crc16` (0x9244),
  `app_rf_tx_retry_until_pkt9_ack` (0x9494); clave `g_nfc_aes_key` (0x20004059); primitivas
  compartidas con F-07. Detalle en `firmware-architecture.md` §13.5–13.6.
- **Recomendación:** nonce del reto desde el **TRNG** (fresco por sesión) con antirreplay; auth
  mutua y modo autenticado (CCM/GCM); no reutilizar la clave entre unidades; mantener la clave NFC
  separada de la de transporte (ya lo está).
- **PoC (demostración cripto):** `pocs/nfc_f08_poc.py` — con clave ficticia: el reto-respuesta
  `AES-ECB(clave,nonce)` es determinista → **replay** de un par (nonce,respuesta) capturado si el nonce
  se reutiliza (no hay TRNG); datos del canal sin MAC.
- **Confianza:** alta en las precondiciones de auth del canal legítimo; media-alta en la mecánica;
  el refresco exacto del nonce no se confirmó estáticamente (firme: no hay TRNG).

### F-09 · Lectura fuera de límites en el parser APDU NFC → divulgación de la clave de transporte (SIN autenticar)
- **Severidad:** **Alta** (crítica si la clave de transporte es de parque).
- **Descripción:** en `nfc_t4t_session_loop` el comando **READ BINARY** (INS 0xB0) sobre el fichero
  en RAM calcula el puntero de lectura como `v6 + (P1<<8) + P2 + 12` y envía `Lc` bytes por NFC,
  **con `P1`, `P2` y `Lc` tomados directamente del APDU del lector y SIN comprobar que el offset
  caiga dentro del fichero** (`v6 = 0x20003C48`, SRAM). Es una **lectura de SRAM arbitraria**
  disponible por el camino T4T estándar (SELECT + READ BINARY), que **no pasa por el
  challenge-response AES** (ese es un conjunto de comandos propietario aparte).
- **Impacto:** un lector NFC malicioso en proximidad **extrae memoria del dispositivo sin ninguna
  clave**. Con `P1=3, P2=192` el puntero cae exactamente en `0x20004014 = g_aes_key_sel`
  (**clave AES de transporte**); offsets vecinos filtran `g_nfc_aes_key` (0x20004059), la config y
  la pila (SP=0x20004C00). **Esto rompe el supuesto de F-01/modelo de amenaza:** la clave de
  transporte era extraíble sólo con JTAG (F-05); ahora lo es **también por NFC sin autenticar**, lo
  que encadena con F-01 (firmware arbitrario por RF a todo el parque) sin acceso físico invasivo.
- **Precondición:** NFC habilitado en config (`*g @0x20002B95 ∈ {1,3}`) y fichero RAM seleccionado;
  **no** requiere la clave NFC ni la de transporte.
- **Confirmación dinámica (emulación Unicorn, `nfc_f09_poc.py`):** cargando FLASH+ROM+RAM reales y
  ejecutando `nfc_t4t_session_loop` desde **sesión fría** (`a1[4]=0`) con los líderes HW/RTOS
  stubbeados e inyectando los APDU `SELECT-app → SELECT-file1 → READ BINARY(P1=3,P2=0xC0,Lc=16)`:
  la máquina camina 0→3→4 sola y el **código real** calcula en 0x1D34 `ptr=0x20004014` y transmite
  por el FIFO NFC los 16 bytes de la clave plantada (`TRANSPORTKEY_16!`). Durante toda la sesión el
  flag de auth `g_nfc_session_ctx+2` permanece en **0** y **`nfc_cmd_dispatch_aes_auth` no se ejecuta
  ni una vez** → fuga confirmada **pre-autenticación**. Control: el mismo READ con `P1=0,P2=0`
  apunta a `0x20003C54` (zona del fichero) y **no** filtra la clave → la causa es el offset del
  lector sin validar.
- **Confirmación física (Proxmark, 14443-4/T=CL — hardware propio aprovisionado):** sobre una
  unidad **aprovisionada propia** se ha **demostrado la extracción de la clave de transporte real**
  por el camino NFC descrito (`READ BINARY` con offset fuera de límites apuntando a `g_aes_key_sel`),
  **sin autenticación** (no interviene el challenge-response AES). Confirma sobre silicio la lectura
  OOB y la recuperación de los 16 bytes de clave — no solo la alcanzabilidad del primer `SELECT`. El
  **valor de la clave no se publica**: se reserva al canal de divulgación coordinada. El **alcance a
  otras unidades** sigue condicionado a que compartan clave/configuración (no comprobado).
- **Ubicación:** `nfc_t4t_session_loop` (0x18C4), sitio de TX en **0x1D34**; falta un
  `if (offset + Lc > file_len) return 0x6A86/0x6282`.
- **Recomendación:** validar offset y longitud contra el tamaño real del fichero T4T antes de
  servir; nunca derivar el puntero de P1/P2 sin clamp.
- **Confianza:** **alta** — mecanismo OOB y acceso pre-auth verificados en el IDB y por emulación
  (`nfc_f09_poc.py`), y **extracción de la clave de transporte aprovisionada confirmada sobre
  hardware propio** por el camino NFC pre-auth. El alcance entre unidades sigue sin comprobarse.

### F-10 · Escritura fuera de límites en el parser APDU NFC (UPDATE BINARY)
- **Severidad:** Media (corrupción / DoS por NFC, sin autenticar).
- **Descripción:** en el mismo parser, **UPDATE BINARY** (INS 0xD6) hace
  `memcpy(0x11000000 + (P1<<8) + P2, APDU_data, Lc)` con `P1/P2/Lc` del lector y **sin bounds
  check**. El destino es GPRAM (8 KB, 0x11000000–0x11002000); offsets 0..0xFFFF escriben más allá.
- **Impacto:** dentro de GPRAM corrompe la **tabla de escaneo RF/CACHE** compartida (mal
  funcionamiento de radio); por encima de 0x11002000 la escritura falla → **fault/reset (DoS)**. El
  SP activo está en SRAM (0x20004C00), y la región `STACK_SPACE` de GPRAM no tiene referencias en la
  app, por lo que **no se observa una ruta directa a sobrescritura de dirección de retorno** (RCE no
  confirmada); impacto evaluado como corrupción/DoS.
- **Precondición:** igual que F-09 (NFC habilitado, fichero seleccionado; sin auth).
- **Alcance (acotación verificada):** el UPDATE BINARY de NFC escribe en GPRAM `0x11000000`
  (tabla de escaneo/CACHE), **no** en los slots de display (flash `0xF000`). La **superficie de
  actualización de la pantalla EPD es exclusivamente RF** (sesión clase `0x40` → intérprete gfx →
  slot → refresco): el store de imagen (`nv_image_slot_store_new`) solo es alcanzable desde el evento
  0x40, ninguna función `nfc_*` postea los eventos de imagen/refresco (0x40/0x8000), y la relación
  NFC↔gfx es de salida (opcode 14 escribe NDEF *hacia* el tag; dispatch 129‑134 solo relaya a RF).
  Por tanto **NFC no es vector de modificación de pantalla**; F-10 queda como corrupción/DoS de GPRAM,
  sin ruta al display. Detalle en §12.6.1 de `firmware-architecture.md`.
- **Ubicación:** `nfc_t4t_session_loop` (0x18C4), `memcpy` en **0x1BA8**.
- **PoC (emulación):** `pocs/nfc_f10_poc.py` — un UPDATE BINARY con `P1/P2` grandes hace que el
  `memcpy` real escriba en `0x11000000 + 256·P1 + P2` (destino que dicta el lector), pre-auth.
- **Recomendación:** validar offset+longitud contra el tamaño del fichero antes del `memcpy`.
- **Confianza:** alta en el OOB; media en el alcance (no se exploró explotación hacia control de
  flujo).

### F-11 · Suplantación de contenido de pantalla por RF (imagen/precio) sin firma ni, de hecho, CRC
- **Severidad:** **Alta** (crítica en cadena con F-09). Impacto de negocio directo en una ESL.
- **Descripción:** la imagen que muestra la etiqueta se actualiza por la **sesión RF de clase
  `0x40`** (`app_cmd_h40_data_chunk_store`, handler 11 → evento 0x40 → intérprete gfx opcode 3/15 →
  `nv_image_slot_store_new` → slot de display → refresco por evento 0x8000). Esta vía **no verifica
  autenticidad** (ni firma ni MAC): el único requisito criptográfico es que la trama venga cifrada
  con la **clave de transporte** (AES-128-ECB). **Además**, en el panel de esta unidad
  (`EPD_Screen_config.EPD_type == 2`, rojo-capaz) la puerta `epd_image_load_xor_verify_crc`, para una
  imagen **completa** (modo 0), **guarda el CRC16 en vez de compararlo** → una imagen completa **ni
  siquiera está protegida por CRC**; la verificación por CRC solo actúa en actualizaciones delta,
  paneles type-1, o la vía **multi-chunk** (opcode 15), que **sí** comprueba el CRC16 por sub-chunk.
  La laguna de "ni CRC" es específica del **opcode 3** (imagen de una pieza) en panel type-2. En
  cualquier caso **ninguna** vía tiene firma/MAC: la laguna de CRC agrava, pero la ausencia de
  autenticidad (solo clave de transporte) es la raíz.
- **Impacto:** un atacante con la clave de transporte **cambia lo que muestra la etiqueta** (p. ej.
  el **precio**, el código de barras, el producto) por proximidad RF, **sin reinicio** y sin tocar el
  firmware. Barrera más baja que la OTA (F-01): no hay staging ni BIM, solo abrir una sesión. En una
  ESL el impacto es económico/operativo directo (desinformación de precio a escala del parque que
  comparta la clave).
- **Cadena con F-09:** la clave de transporte se obtiene por NFC sin autenticar (**F-09**) → con ella
  se suplanta el contenido de **cualquier** unidad del parque que comparta la clave, sin credenciales
  previas. La cadena **F-09 → clave → F-11** convierte "proximidad NFC a una etiqueta" en "control del
  precio mostrado en el parque".
- **Precondición:** enganche de sesión RF (sync word / id de nodo de fábrica, presentes) y la clave de
  transporte (en no-provisionado, valor por defecto `0xFF` conocido; en campo, extraíble por F-09).
- **Nota sobre el CRC de sesión "salado" (no es una mitigación):** la validación de la trama de
  sesión (`check_crcs`, 0xB52E) calcula `crc16(frame[0:24])` **continuado sobre un salt de 4 B** que es
  la **RFID del nodo** (`g_node_radio_ids+0x0E`) — **no** `g+7` (ese "+7" era un artefacto del
  decompilador; el desensamblado real lee `+0x0E`, confirmado por depurador). Podría parecer que forjar
  una trama exige conocer la id de nodo además de la clave — **pero no añade seguridad**: esa id
  **viaja en claro** (es la *sync word* de la sesión y se filtra por NFC sin auth, ver F-13), así que un
  atacante que esnifa el enlace o lee el NFC la obtiene directamente. En la práctica el único cerrojo
  real sigue siendo la clave de transporte (AES-ECB, sin MAC: F-07). El salt solo despista; no es un
  control de integridad frente a un atacante con la clave.
- **Confirmación dinámica (emulación Unicorn):** `rf_to_epd_poc.py` dribla la máquina de estados
  **real** (`app_proto_state_machine`): una trama de sesión clase 0x40 es clasificada por el código
  real al **handler 11** y la FSM despacha el store de imagen (evento 0x40). `epd_delivery_poc.py`
  ejecuta la puerta real `epd_image_load_xor_verify_crc` y confirma que una imagen **completa** se
  **acepta sin comparar CRC** en `EPD_type=2` (acepta incluso un plano alterado); forzando
  `EPD_type=1` se observa la rama de verificación (acepta CRC correcto, rechaza alterado). Resultado:
  slot escrito y "Hola mundo" renderizado al formato del panel.
- **Confirmación física (hardware propio, banco):** sobre una etiqueta propia se ha **entregado una
  imagen por RF** (emulando el *gateway* con SDR), **almacenada y renderizada en el panel de forma
  autónoma** (sin depurador). El disparo de refresco resultó ser el **propio comando de clase 0x80**
  con su rama de *display* (evento 0x8000). Se verificó además la **actualización repetible y
  multi-etiqueta** con confirmación de completado por el canal de respuesta (bitmap de *chunks*
  pendientes). Realizado en configuración **en claro** (keysel en *passthrough*); mecánica (sin
  identidades ni recetas armadas) en [`rf-control-mechanism.md`](rf-control-mechanism.md).
- **Ubicación:** `app_cmd_h40_data_chunk_store` (0x3CAC), `app_evt_40_nv_slot_prepare_and_load_cfg`
  (0x8868), `app_gfx_buffer_exec_cmds` (0x813C), `epd_image_load_xor_verify_crc` (0x47FC),
  `nv_image_slot_store_new` (0x5FBC). Ver §12.6.
- **Recomendación:** firma/MAC de origen también en la vía de imagen (no solo cifrado de transporte);
  verificar **siempre** el CRC (no guardarlo) en imagen completa, y preferiblemente un hash
  autenticado; no depender de una clave simétrica compartida por el parque.
- **Confianza:** **alta** — ruta y ausencia de firma verificadas en el IDB y por emulación del código
  real; el "CRC guardado, no comparado" en `EPD_type=2` confirmado dinámicamente.



### F-12 · Control no autenticado de parámetros/LED por RF (clases de comando en claro)
- **Severidad:** **Media.** Impacto operativo menor que F-11, pero amplía la superficie de control
  **sin clave** y confirma que las clases "en claro" abren rutas de control sin autenticación.
- **Descripción:** los comandos de sesión de clases **`0x60/0x80/0xE0` NO pasan por la puerta AES**
  (estado 17 de la FSM los deja en claro). La **clase `0x80`** (clasificador `app_cmd_type_to_handler_idx`
  → handler idx 17 → `app_cmd_h80_params`, 0x7108) **actualiza parámetros de LED/patrón** y despierta la
  tarea de LED (`app_led_params_apply_post_sems` → `app_led_pattern_params_load_sanitize` + post de
  semáforo). El **único filtro** es un `check_bytes` de **2 bytes de id** (`pkt[4:6]` contra `word_20002B09`).
  Ese id **no** es un secreto ni un id por unidad: es un parámetro de configuración cuyo **valor de
  fábrica es `0x48EC`** (`48 EC` en el aire), fijado por `app_led_pattern_params_defaults_init`
  (0xAFC4) y presente en el firmware. Además,
  `app_cmd_dispatch_by_id` (0xCE0C) con **id 180** y subcomando ASCII `'p'`(112)/`'r'`(114) →
  `app_cmd_p_r_led_sem_post_hard` → **`app_led_set_three_on`** (enciende los 3 LEDs DIO0/1/14). Ninguna
  de estas rutas requiere la **clave de transporte**.
- **Impacto:** un atacante en proximidad RF, **sin la clave AES**, puede influir en el estado
  observable (LEDs/patrón) y en parámetros de la etiqueta, gated solo por un id con **valor de fábrica conocido** (`0x48EC`). Control
  **no autenticado**. (El cambio de imagen/precio sí necesita clave — eso es F-11; aquí el punto es que
  existen rutas de control que la puerta AES **no** protege.)
- **Precondición:** enganche de sesión RF (sync words derivadas de la identidad del nodo, que viaja en
  claro en el heartbeat) + el id de 2 B (valor de fábrica `0x48EC`). **No** requiere la clave de transporte.
- **Confirmación dinámica (emulación Unicorn):** `rf_led_unauth_poc.py` dribla la **máquina de estados
  real** (`app_proto_state_machine`) desde el estado 17 con una trama **clase 0x80** inyectada: la FSM
  **no invoca siquiera la puerta AES** (clase en claro por diseño), la clasifica al **handler 17** y
  alcanza `app_led_params_apply_post_sems`. Contraste con clase 0x40: la puerta AES **sí** se invoca con
  `a2=1` (la **clase** activa el descifrado). Es la clase, no el estado de la clave, lo que decide. No
  se transmite nada.
- **Confirmación física (hardware propio, banco):** sobre una etiqueta propia se ha **encendido el
  LED por RF** emulando el *gateway* con SDR — cadena baliza→apertura→sesión→comando 0x80 hasta el
  handler `app_cmd_h80_params`, **sin la clave de transporte**. Confirma sobre silicio que la clase en
  claro alcanza el control del LED sin autenticación. Mecánica en
  [`rf-control-mechanism.md`](rf-control-mechanism.md).
- **Ubicación:** `app_cmd_type_to_handler_idx` (0xB7B8), `app_cmd_h80_params` (0x7108),
  `app_led_params_apply_post_sems` (0xAC24), `app_cmd_dispatch_by_id` (0xCE0C),
  `app_cmd_p_r_led_sem_post_hard` (0xA694), `app_led_set_three_on` (0xCE5C),
  `app_led_pattern_params_defaults_init` (0xAFC4, id por defecto `0x48EC`).
- **Recomendación:** autenticar también las clases de comando "en claro" (MAC/firma, o exigir sesión
  cifrada para cualquier comando con efecto); no gatear control solo por un id constante de fábrica.
- **Confianza:** **alta** — rutas y ausencia de AES verificadas en el IDB y por emulación del código
  real (FSM real).



### F-13 · Fuga de identidad de nodo por NFC sin autenticar (comando propietario `cmd 5`)
- **Severidad:** **Media.** No expone la clave (eso es F-09), pero entrega el **direccionamiento del
  nodo** (Wakeup ID + bytes de nodo + RFID) a cualquier lector NFC en proximidad, sin la clave AES,
  habilitando el enganche del downlink RF propietario (sync/salt) y el *targeting* por dispositivo.
- **Descripción:** el comando propietario **`cmd 5`** (`nfc_t4t_session_loop` 0x1AFE y dispatcher
  0x2998) copia **20 B desde `g_nfc_tag_identity = 0x200029EA` (= `g_node_radio_ids+2`)** a la
  respuesta, **sin pasar por la auth AES** (retorna antes del *gate*). Esos 20 B son: constante de
  sincronismo `g+2..5`, **Wakeup ID `g+6..8`**, **bytes de nodo `g+9`/`g+10`** y **RFID `g+14..17`**.
  El `cmd 5` solo se sirve con el *flag* interno `byte_20003C4B==0`, que la activación pone a 1
  (`app_clock_timeout_stop_reset_flags` 0xCB80). **Pero el *flag* es reseteable con operaciones T4T
  normales** (READ de la plantilla NDEF → UPDATE que la re-escribe → UPDATE vacío que baja el *flag*),
  encadenadas en una sola activación ISO14443-4; tras ello, `cmd 5` entrega la identidad.
- **Impacto:** un atacante con un lector ISO14443-4 (p. ej. Proxmark), **sin clave**, lee la identidad
  completa del nodo. Combinado con el *heartbeat* RF (que ya difunde Wakeup ID/RFID) confirma y completa
  los parámetros del **downlink** (sync de baliza/apertura derivadas del WID, *salt* del CRC de sesión =
  RFID). Encadena con F-11/F-12 (suplantación de contenido y control de LED/parámetros sin auth).
- **Confirmación física (banco, Proxmark 3, 3 unidades propias):** la cadena anterior devuelve los 30 B
  con el ancla de sincronismo y la RFID correcta. Observado: `g+9=0x66`, `g+10=0x00` **constantes** en el
  lote; Wakeup ID compartido por grupo; **RFID única por dispositivo**. Los valores de identidad **no se
  publican**.
- **Gate de integridad evadible (relacionado):** en el camino del dispatcher (estado 6), el CRC
  propietario (`pkt_crc16_ccitt_then_g4`, salado con la RFID `g+14`) **solo se valida si `a2[L+5]==0`**
  (0x19B6); con ese byte ≠ 0 se despacha sin comprobar CRC.
- **Ubicación:** `nfc_t4t_session_loop` (0x18C4: cmd5 0x1AFE, reset *flag* 0x1C16, set v6[0] 0x1C20,
  READ 0x1C9C, *gate* CRC 0x19B6), `nfc_cmd_dispatch_aes_auth` (0x2980/0x2998),
  `app_clock_timeout_stop_reset_flags` (0xCB80). Identidad: `0x200029EA` (`g_node_radio_ids+2`).
  Mecánica (sin APDUs ejecutables ni identidades) en [`nfc-identity-leak-mechanism.md`](nfc-identity-leak-mechanism.md).
- **Recomendación:** no servir identidad de nodo sin autenticar; exigir la auth AES antes de cualquier
  respuesta con datos de direccionamiento; validar el CRC propietario siempre (no condicionado a un byte
  del propio paquete).
- **PoC (emulación):** `pocs/nfc_f13_poc.py` — dribla la FSM real; con el flag de puerta en 0 y
  `Lc==5`, el firmware copia 20 B de identidad (sintética plantada) y los emite, con la auth nunca
  invocada (`nfc_cmd_dispatch_aes_auth` no ejecutado).
- **Confianza:** **alta** — ruta reversada a byte y **confirmada sobre silicio en 3 unidades propias**.



## Correspondencia con el PSIRT (F ↔ V)

El borrador de notificación (`psirt-notification-draft.md`) numera las vulnerabilidades como
**V-n**. La numeración **no coincide 1:1** con los **F-n** de este documento: F-06 es informativo
(ruta de flash muerta) y **no** se traslada al PSIRT, por lo que a partir de ahí hay un desfase de
uno. Tabla de equivalencia:

| Aquí (F) | PSIRT (V) | Tema |
|----------|-----------|------|
| F-01 | V-1 | Ausencia de autenticidad del firmware (imagen no firmada) |
| F-02 | V-2 | Copia OTA del BIM sin validar destino/longitud |
| F-03 | V-3 | Escritura OOB por índice de bloque en descarga OTA |
| F-04 | V-4 | Sin anti-rollback |
| F-05 | V-5 | Interfaces de depuración / acceso físico habilitados |
| F-06 | — | (Informativo) Ruta de flash externa muerta — no se reporta |
| F-07 | V-6 | AES en modo ECB sin autenticación de mensaje |
| F-08 | V-7 | Canal NFC privilegiado con auth AES-ECB débil |
| F-09 | V-8 ⭑ | OOB read en parser APDU NFC → fuga de clave de transporte sin autenticar |
| F-10 | V-9 | OOB write en parser APDU NFC (UPDATE BINARY) |
| F-11 | V-10 ⭑ | Suplantación de contenido/precio de pantalla por RF |
| F-12 | V-11 | Control no autenticado de parámetros/LED por RF (clases de comando en claro) |
| F-13 | V-12 | Fuga de identidad de nodo por NFC sin autenticar (`cmd 5` + cadena de reset de *flag*) |

⭑ = cadena de mayor impacto de negocio (F-09 recupera la clave → F-11 falsifica el precio a escala).



## Divulgación

Este informe está publicado en el repositorio. Los archivos de `disclosure/` son borradores
históricos de notificación y de demostración, no prueba de envío ni de acuerdo de embargo.
No consta en los materiales revisados un acuse del fabricante, validación independiente o CVE.
Las propuestas de ensayos futuros no deben citarse como resultados ya obtenidos.

Cualquier contacto debe verificar antes el canal vigente y describir de forma fiel qué material
ya es público. No se ha enviado ninguna comunicación durante esta revisión. No se incluyen aquí
los volcados de firmware ni una clave de despliegue identificada como tal, pero sí existen scripts
SDR con generación de IQ, captura y transmisión opcional: no se afirma que todo el repositorio
sea no accionable. Los PDF de `disclosure/` se conservan como versiones históricas sin sincronizar
con estas aclaraciones. No deben enviarse como si reflejasen el estado actual.
