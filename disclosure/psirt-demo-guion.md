# Anexo — Guion de demostración controlada (divulgación coordinada)

> **Nota de estado (revisión de consistencia, 2026-11-15):** documento de trabajo histórico,
> no acreditado como enviado ni ejecutado. El repositorio ya es público: las referencias
> a "antes de publicar", confidencialidad o ausencia de generadores RF describen el borrador,
> no el estado actual. Los scripts actuales incluyen IQ y emisión opcional; la prueba física
> NFC descrita solo cubre activación/primer SELECT, no extracción de clave aprovisionada.
> Ver [revisión de consistencia](../docs/consistency-review.md). El PDF homónimo conserva
> la versión anterior y no incorpora esta nota. No usarlo como comunicación lista para enviar.

**Destinatario:** equipo de seguridad / PSIRT del fabricante (Hanshow).
**Objeto:** reproducir, en entorno controlado y en presencia del fabricante, la cadena
**NFC → clave de transporte → impacto por RF**, en sus **dos ramas**:
- **Rama firmware:** imagen de actualización por RF sin firma (**V-8/F-09 → V-1/F-01**).
- **Rama pantalla/precio:** suplantación del contenido mostrado (imagen/precio) por RF sin firma
  (**V-8/F-09 → V-10/F-11**) — la de **mayor impacto de negocio** en una ESL.

Fin: que el fabricante valide ambos defectos y, después, verifique su corrección.
**Naturaleza:** guion de demostración. No es una herramienta de explotación ni se entrega ningún
extractor automatizado, **generador de tramas transmitible, ni imagen funcional modificada**. El
valor de la clave de transporte **no** aparece en este documento. La rama de pantalla (F-11) se
acredita **en emulación, sin emitir RF**, y solo se describe (no se ejecuta) sobre hardware.

---

## 0. Condiciones de manejo (leer antes de nada)

- La demostración se realiza **únicamente sobre hardware de laboratorio** aportado o autorizado por
  el fabricante, **nunca sobre unidades en campo**.
- La **clave de transporte** es, por diseño, **potencialmente común a todo el parque**. Cualquier
  valor recuperado durante la demostración se trata como secreto crítico: se muestra en pantalla al
  fabricante en el momento, **no se transcribe** a este anexo, a los informes ni a los IDB, y en el
  registro del investigador queda únicamente en `aes-keys.txt` bajo control de acceso.
- El paso de **escritura de firmware por RF** (§4a) se ejecuta solo si el fabricante lo solicita y
  sobre una unidad desechable, por su carácter potencialmente irreversible. Por defecto se **describe**
  sin ejecutarse.
- La **rama pantalla/precio** (§4b, F-11) se acredita **en emulación, sin emitir RF**. La inyección
  **física** de contenido por RF **no** forma parte de este guion: por ser el artefacto más
  directamente accionable, se deja a criterio del fabricante sobre su propio banco de laboratorio.
- Sesión grabada (vídeo + capturas de consola) para el expediente conjunto de divulgación.

---

## 1. Alcance y resultado esperado

Al terminar, el fabricante habrá visto, de forma encadenada:

1. Que el defecto de la lógica APDU existe en el **código real** (emulación).
2. Que la interfaz APDU NFC es **alcanzable sin autenticación en una unidad física**.
3. Que, en una unidad **aprovisionada**, esa vía **devuelve la clave de transporte** por NFC.
4. (Opcional, a petición) Que con esa clave se construye y acepta una **imagen de firmware por RF**,
   es decir, el impacto final de la rama firmware.
5. Que la **actualización de la imagen de pantalla por RF** (vía sesión clase `0x40` → handler 11 →
   intérprete gfx) **no verifica autenticidad** (ni firma ni MAC): basta la clave de transporte para
   que la etiqueta acepte contenido/precio arbitrario. Se evidencia **en emulación** con el código
   **real** del firmware (sin emitir), y en panel `EPD_type=2` una imagen completa (opcode 3) **ni
   siquiera se compara por CRC**. Es la rama de **mayor impacto de negocio**.

---

## 2. Material

| Elemento | Detalle |
|---|---|
| Unidad de laboratorio A | ESL **aprovisionada** con clave de prueba (no de producción), aportada por el fabricante |
| Unidad de laboratorio B | ESL **desechable** para el paso opcional §4a (rama firmware); la rama pantalla §4b no usa hardware |
| Lector NFC | Proxmark3 (RDV4 o equivalente), cliente `pm3` |
| Estación de análisis | PC con las imágenes `flash_original.bin` / `rom_original.bin` / `ram_original.bin` y los PoC de emulación `nfc_f09_poc.py`, `rf_to_epd_poc.py`, `rf_commands_poc.py` (Python + Unicorn) |
| Radio | El mismo transceptor usado para el análisis RF del protocolo propietario (solo si se ejecuta la rama firmware §4a; **no** se usa para la rama pantalla, que va en emulación) |

El fabricante debe comunicar, **antes** de la sesión, en qué dirección de SRAM queda su almacén de
clave en la unidad A si difiere de la observada (`0x20004014`), para recalcular el offset del APDU.

---

## 3. Guion paso a paso

### Paso 1 — El defecto en el código (emulación, sin hardware)

1. Ejecutar `nfc_f09_poc.py` sobre las imágenes reales del firmware.
2. Mostrar la salida: desde sesión **fría** (sin autenticar), el firmware recorre la máquina de
   estados T4T y el **código real** (sitio 0x1D34 en `nfc_t4t_session_loop`, 0x18C4) calcula el
   puntero de lectura a partir de `P1/P2` **sin acotar** y transmite por NFC los bytes del secreto
   plantado. El flag de autenticación (`g_nfc_session_ctx+2`) permanece en 0 y
   `nfc_cmd_dispatch_aes_auth` **no se ejecuta**.
3. Mostrar el **control negativo** del propio PoC (offset dentro del fichero → no hay fuga): la causa
   es el offset del lector sin validar, no un artefacto del arnés.

**Mensaje:** el fallo es de la lógica APDU, está en el binario, y la fuga es **pre-autenticación**.

### Paso 2 — Alcanzabilidad pre-auth sobre silicio (unidad A)

1. Activar la etiqueta como tag ISO14443-4:
   ```
   hf 14a reader
   ```
   Mostrar ATQA 0x0044, SAK 0x20 y ATS → es un tag Type-4 real.
2. Enviar el **primer `SELECT`** y mostrar la respuesta `9000`, **sin ninguna credencial previa**:
   la máquina de estados APDU responde pre-autenticación en hardware.

**Mensaje:** la salvedad de la emulación (activación/transporte físico) queda cubierta: la interfaz
es alcanzable en una unidad real sin autenticar.

### Paso 3 — Recuperación de la clave por NFC (unidad A aprovisionada)

1. Completar, dentro de una **única sesión T=CL** (campo mantenido), la secuencia documentada en el
   hallazgo: `SELECT application → SELECT file → READ BINARY` con el offset que apunta al almacén de
   clave (base `0x20004014`, o el recalculado según §2).
2. Mostrar en pantalla que la respuesta NFC contiene los **16 bytes de la clave de transporte** de la
   unidad, servida **sin challenge-response AES**.
3. Confirmar con el fabricante que el valor coincide con la clave de prueba aprovisionada (el
   fabricante hace la comparación; el investigador no transcribe el valor).

**Mensaje:** no es una lectura de memoria inocua: cae exactamente sobre el material criptográfico que
sostiene la seguridad del transporte RF.

### Paso 4a — Impacto final rama firmware: firmware por RF (OPCIONAL, unidad B desechable)

> Solo si el fabricante lo pide expresamente. Describe la consecuencia de la cadena.

1. Con la clave obtenida en el Paso 3, construir una imagen de actualización válida para el protocolo
   propietario (misma lógica que el camino OTA ya documentado: cifrado AES-128 + MD5 + ids; **sin
   firma/autenticidad** — ver V-1/F-01).
2. Mostrar que la unidad B **acepta** la imagen por la vía RF.
3. Evidenciar el cambio resultante en la unidad (p. ej. refresco de pantalla controlado por la imagen
   entregada).

**Mensaje:** proximidad NFC a **una** etiqueta → clave → **firmware arbitrario por radio** al parque
que comparta esa clave. Es lo que eleva el conjunto a **crítico**.

### Paso 4b — Impacto final rama pantalla: suplantación de contenido/precio (EMULACIÓN, sin emitir)

> Rama de **mayor impacto de negocio**. Se acredita **sin transmitir**: ejecuta el **código real** del
> firmware en emulación. No se entrega ni se usa ningún generador de tramas transmitible.

1. Ejecutar `rf_to_epd_poc.py`: una trama de sesión clase `0x40` recorre la **máquina de estados real**
   (`app_proto_state_machine`) → el clasificador real la enruta al **handler 11** → despacha el store de
   imagen (evento 0x40) → la **puerta de aceptación real** (`epd_image_load_xor_verify_crc`) materializa
   los píxeles. El único cerrojo criptográfico atravesado es la clave de transporte (AES-ECB); **no hay
   firma ni MAC** en ningún punto de la vía.
2. Mostrar que, en panel `EPD_type=2` (el de esta unidad), una imagen **completa** (opcode 3, modo 0)
   se acepta **sin comparar el CRC16** (se guarda, no se verifica). **Matiz técnico, por si el
   fabricante lo evalúa:** la vía **multi-chunk** (opcode 15) **sí** comprueba CRC por sub-chunk — la laguna de "ni
   CRC" es específica del opcode 3; pero **ninguna** vía tiene autenticidad, que es la raíz.
3. **(No se ejecuta)** Describir que, sobre hardware, el mismo contenido llegaría por RF a cualquier
   unidad del parque que comparta la clave. La demostración física **no** forma parte de este guion: se
   deja a criterio del fabricante, sobre su propio banco, por ser el artefacto más directamente
   accionable.

**Mensaje:** proximidad NFC a **una** etiqueta → clave → **precio/contenido arbitrario en pantalla** a
escala del parque, **sin reinicio y sin tocar el firmware** (barrera más baja que la rama firmware).
Impacto económico/operativo directo en retail.

---

## 4. Evidencia a recoger

- Vídeo de la sesión y capturas de consola `pm3` de los Pasos 2 y 3 (con el valor de clave **tapado**
  en el material que salga del entorno controlado).
- Salida de los pasos en **emulación** (Paso 1 y Paso 4b) — ejecutan el código real sobre el dump
  **no provisionado** con claves imaginarias; no contienen secretos reales, pueden adjuntarse íntegras.
- Acta firmada por ambas partes de que la comparación de clave del Paso 3 fue positiva.

---

## 5. Verificación de la corrección (tras el parche del fabricante)

Repetir **Paso 2** y **Paso 3** sobre una unidad con el firmware corregido. El fallo se considera
cerrado cuando:

- **F-09/V-8:** la `READ BINARY` con offset fuera del fichero devuelve un estado de error
  (p. ej. `6A86`/`6282`) y **no** sirve memoria fuera del fichero T4T (validación
  `offset + Lc ≤ tamaño_fichero`).
- **F-10/V-9:** la `UPDATE BINARY` con offset fuera de rango se rechaza sin escribir.
- **V-1/F-01 (recomendado):** la vía OTA/RF exige **firma/autenticidad** verificable, de modo que
  conocer la clave de transporte ya no baste para que la unidad acepte una imagen.
- **V-10/F-11 (recomendado):** la vía de **actualización de pantalla** (sesión `0x40` → opcodes gfx
  3/15) exige igualmente **firma/autenticidad** del contenido; conocer la clave de transporte no debe
  bastar para cambiar lo que muestra la etiqueta. Como mínimo, el panel `EPD_type=2` debe **comparar**
  el CRC16 de la imagen completa (hoy lo guarda sin comparar), pero el CRC **no sustituye** a la firma.
  **Aviso para el diseño de la corrección:** el CRC de sesión se "sala" con la **id de nodo**
  (`g_node_radio_ids`); esa id **viaja en claro** (deriva la sync word del enganche RF), así que
  **no debe considerarse un control de autenticidad** — un atacante que esnifa el enlace la observa.

---

## 6. Qué se entrega y qué no

- **Se entrega** bajo divulgación coordinada: este guion, los hallazgos (`security-findings.md`), los
  PoC de **emulación** (`nfc_f09_poc.py`, `rf_to_epd_poc.py`, `rf_commands_poc.py` — ejecutan el código
  real sobre el dump no provisionado, **no** extraen secretos de ningún dispositivo ni transmiten) y la
  demostración en vivo descrita arriba.
- **No se entrega** ni se publica: el valor de la clave de transporte; ninguna **imagen de firmware
  modificada funcional**; ninguna **imagen de pantalla/contenido lista para inyectar**; ningún
  **generador de tramas RF transmitible** (p. ej. síntesis de IQ de entrega de imagen por aire); ni un
  extractor automatizado para Proxmark. Esos elementos solo se muestran, en vivo y en entorno
  controlado, al equipo del fabricante —y la inyección física de contenido por RF se deja enteramente
  a criterio del fabricante sobre su propio banco.
