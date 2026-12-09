# Reversing de una etiqueta electrónica de estantería (ESL) — TI CC2640R2F

<p align="center">
  <img src="https://img.shields.io/badge/target-TI%20CC2640R2F-E10600" alt="target">
  <img src="https://img.shields.io/badge/arch-ARM%20Cortex--M3%20·%20Thumb--2-1f6feb" alt="arch">
  <img src="https://img.shields.io/badge/security%20findings-13-d0021b" alt="findings">
  <img src="https://img.shields.io/badge/PoCs-16-2ea043" alt="pocs">
  <img src="https://img.shields.io/badge/tooling-IDA%20Pro%20·%20Hex--Rays-8957e5" alt="ida">
  <img src="https://img.shields.io/badge/license-MIT-3fb950" alt="license">
</p>

> ## 🏷️ TL;DR
> **Bottom-up reverse engineering of a retail Electronic Shelf Label: firmware architecture, security findings and an emulated NFC-to-display threat chain.**
>
> The researcher's own lab tags. AI-assisted static analysis plus partial firmware emulation and PCB correlation — and, on those units in the lab, demonstrated results: pre-auth NFC extraction of the provisioned transport key (F-09), RF control of the LED and of the e-paper image with autonomous refresh (F-11/F-12), and an unauthenticated NFC node-identity leak over 3 units (F-13). Fleet-wide scope (other units sharing key/config) is **not** demonstrated. No key value, exploit or RF emitter is published.

![Resumen: análisis estático, emulación parcial y hardware](docs/overview.svg)

Ingeniería inversa **bottom-up e iterativa** del firmware de una etiqueta electrónica de
estantería (ESL) de Hanshow basada en el SoC **TI CC2640R2F** (ARM Cortex-M3, Thumb-2):
arranque y gestor BIM, RTOS, protocolo RF propietario dual-PHY, pipeline de pantalla e-paper,
frontend NFC y cadena de **actualización de imagen/OTA**. El **análisis de firmware** parte de una
unidad **sin aprovisionar**; la **validación física** se realizó sobre **varias unidades propias de
laboratorio**. Asistido por agentes de IA, con emulación parcial y correlación con el hardware físico.

**El objetivo en una línea.** MCU **TI CC2640R2F** · rol: **ESL** (pantalla e-paper 2.13″ 122×250,
SSD1675-class) · RF propietario **dual-PHY** (2-FSK GenFSK + BLE5) sobre **TI-RTOS** (sin stack
BLE/ICall) · NFC **Type-4** sobre SPI (chip **Fudan FM11NC08S**) · OTA/imagen **cifrada AES-128**
pero **sin firma**. Placa `HS_EL5102`.

## 🗺️ Explora el proyecto

| Sección | Qué encontrarás |
| --- | --- |
| 📐 [Arquitectura del firmware](docs/firmware-architecture.md) | Arranque, RTOS, RF dual-PHY, FSM del protocolo, BIM, pipeline EPD (§12), NFC (§13) y evidencia física (§14) |
| 🛡️ [Hallazgos de seguridad](docs/security-findings.md) | Los 13 hallazgos (F-01…F-13, incluido F-06 informativo): severidad, precondición, impacto y cadena |
| 📶 [Control por RF (LED e imagen)](docs/rf-control-mechanism.md) | Mecánica del control por RF del LED y de la entrega de imagen al panel (F-11/F-12), redactada a solo-mecánica |
| 🔐 [Fuga de identidad por NFC](docs/nfc-identity-leak-mechanism.md) | Mecánica del comando `cmd 5` que filtra la identidad de nodo sin autenticar (F-13), redactada |
| 🧪 [PoCs educativas](pocs/POCS-README.md) | Índice, alcance y entorno de las 16 PoCs (una por hallazgo F-01…F-13, salvo F-05/F-06): emulación Unicorn, demostraciones cripto, render y modelos HackRF |
| 📓 [Diario de reversing](docs/reversing-log.md) | Registro append-only de todo el naming (dirección, antiguo→nuevo, confianza) |
| 🧩 [Extractos del IDB](docs/idb-excerpts.md) | Muestras de pseudocódigo decompilado de funciones clave |
| 📡 [Validación RF](docs/rf-capture-findings.md) | Captura SDR **pasiva** (HackRF) que confirma la capa física del *heartbeat*: 2401 MHz, sync `0x52567853`, CRC-16/AUG-CCITT (verificado en 5/5 tramas) |
| ✅ [Revisión de consistencia](docs/consistency-review.md) | Correspondencia entre documentos, alcance de la evidencia y límites declarados |
| 📨 [Divulgación](disclosure/) | Borrador de notificación al fabricante y guion de demostración controlada (borradores no acreditados como enviados) |
| 🔧 [Metodología y flujo](docs/CLAUDE.md) | Memoria operativa del reversing con agentes, con los scripts en [`workflow/`](workflow/) |
| 🔩 [El hardware](#-el-hardware) | Fotos del PCB (dos caras) y su correlación 1:1 con el análisis (§14.1 de la arquitectura) |

### ✨ Highlights

- 🔬 **Bottom-up function analysis** (app + bootloader/BIM) in **IDA Pro / Hex-Rays**, documented in the reversing log. The complete IDB is not distributed, so the function total is not independently reproducible from this repository.
- 📡 **Proprietary dual-PHY RF** (2-FSK GenFSK + BLE5 PHY, not a BLE stack): application framing, AES-ECB session block and node-salted CRC documented. The physical-layer parameters have now been **confirmed against a real capture** (passive HackRF recording of a tag heartbeat): 2401 MHz, 2-GFSK 100 kbaud, sync `0x52567853` (matches `g_node_radio_ids`), no whitening, CRC-16/AUG-CCITT — see [RF capture](docs/rf-capture-findings.md).
- 🖼️ **E-paper image + OTA pipeline**: the analyzed paths lack a signature/MAC. Acceptance logic is exercised in emulation; and on the researcher's own lab units, **image delivery over RF with autonomous panel refresh has been demonstrated** (the class-0x80 command itself triggers the refresh) — see [RF control](docs/rf-control-mechanism.md).
- 🔑 **Pre-auth NFC out-of-bounds read** (F-09): on a provisioned own unit, **extraction of the real transport key has been demonstrated** over the unauthenticated NFC path (key value not published). This enables the chain to **display / price spoofing** (F-11, also lab-demonstrated). Fleet-wide reach (other units sharing the key) is not demonstrated.
- 🧪 **16 educational PoCs** — one per finding (F-01…F-13, except the hardware/informational F-05/F-06): partial Unicorn emulation, crypto demos, Python rendering and HackRF IQ models. No live attack; default `0xFF`/synthetic keys; TX off by default.
- 🔩 **Cross-checked against the physical PCB** (chip IDs, debug header, LED & UART pinout).
- 🛡️ **13 research findings** (F-01…F-13), including informational F-06, plus a PSIRT notification draft. These are not 13 vendor-confirmed vulnerabilities.

> ⚠️ **Firmware, IDA database and TI SDK symbols are NOT included** (proprietary). Research / educational use only.

---

## Estado de la evidencia

El trabajo se realizó sobre **unidades propias del investigador**, en banco de laboratorio aislado.
Se separan el análisis estático, la emulación de funciones concretas con periféricos sustituidos y
las **pruebas físicas sobre hardware propio**. Sobre esas unidades se han **demostrado físicamente**:
la **extracción de la clave de transporte aprovisionada por NFC sin autenticar** (F-09), el **control
del LED y la entrega de imagen por RF con refresco autónomo del panel** (F-11/F-12), y la **fuga de
identidad de nodo por NFC** (F-13, en 3 unidades). **No** se ha demostrado el **alcance a todo un
parque** (depende de que otras unidades compartan clave y configuración, dato no confirmado), ni la
sustitución OTA de firmware end-to-end sobre el dispositivo. **No se publican** valores de clave,
exploits ni emisores de RF. El repositorio incluye borradores de comunicación, **no constancia de
envío, acuse del fabricante, validación independiente ni CVE**. Véase la
[revisión de consistencia](docs/consistency-review.md).

---

## ⚠️ Aviso legal y ético (léelo)

- **Propósito educativo y de investigación de seguridad**: compartir metodología de ingeniería
  inversa y análisis de seguridad de sistemas embebidos.
- **El firmware NO se incluye**: ni los volcados (`flash/rom/ram_original.bin`), ni la base de
  datos de IDA (`.i64`), ni los símbolos del SDK de TI, por ser propiedad de Hanshow / Texas
  Instruments. Para ejecutar las PoCs necesitas aportar **tu propio** volcado de una unidad **tuya**.
- **Divulgación coordinada**: los hallazgos afectan a un producto real y se acompañan de un
  borrador de notificación al fabricante (`disclosure/`). No uses esto contra dispositivos que no
  te pertenezcan ni contra infraestructura ajena; respeta la legislación de tu jurisdicción sobre
  ingeniería inversa.
- **Alcance real de los scripts**: hay emulación parcial, modelos Python y herramientas SDR. El
  script TX genera IQ y contiene una vía opcional de emisión, desactivada por defecto; el RX
  permite captura. No es correcto describir todo el material como incapaz de interactuar con
  hardware: tener TX desactivado no demuestra inocuidad, compatibilidad ni cumplimiento
  radioeléctrico. La capa física RF ya se **confirmó por captura SDR** (ver
  [validación RF](docs/rf-capture-findings.md)), pero **estos scripts publicados** no incluyen la
  validación de interoperabilidad por radio ni material armado de emisión.
- Trabajo realizado sobre **unidades de laboratorio propias** del investigador (el análisis de
  firmware, sobre una unidad sin aprovisionar). Sin garantías; úsalo bajo tu responsabilidad.

## 📸 El hardware

<p align="center">
  <img src="hardware/pcb_front.png" alt="PCB — cara frontal" width="46%">
  &nbsp;&nbsp;
  <img src="hardware/pcb_back.png" alt="PCB — cara trasera" width="46%">
</p>

<p align="center"><sub>Placa <code>HS_EL5102</code> (caras frontal y trasera). Visibles: MCU <b>CC2640R2F</b> + XTAL 24 MHz, chip NFC <b>FM11NC08S</b>, conector del panel e-paper y la cabecera de debug poblada (JTAG/SWD + UART del bootloader). El análisis se contrastó 1:1 con esta foto — ver §14.1 de <code>docs/firmware-architecture.md</code>.</sub></p>

## Resumen de hallazgos

El firmware **no verifica autenticidad criptográfica**:

- La integridad es solo CRC16 (BIM) y MD5 sin clave (app).
- El AES-128 va en **modo ECB sin MAC** y solo cifra el transporte: toda la seguridad del canal
  cuelga del secreto de una **clave simétrica de transporte** provisionada por radio.

Trece hallazgos (F-01…F-13, incluido F-06 informativo), entre ellos:

- **F-01**: ausencia de firma en la OTA.
- **F-07**: AES-ECB sin MAC.
- **F-09** ⭑: lectura OOB pre-auth en el parser NFC que filtra la clave de transporte — **extracción
  de la clave aprovisionada demostrada sobre hardware propio** (valor no publicado).
- **F-10**: escritura OOB en el mismo parser.
- **F-11** ⭑: suplantación de contenido/precio de pantalla por RF — **entrega de imagen y refresco
  demostrados en banco** sobre unidades propias.
- **F-12**: control de LED/parámetros por RF **sin autenticar** — **LED encendido por RF demostrado**.
- **F-13**: fuga de identidad de nodo por NFC sin autenticar (`cmd 5`) — **demostrada en 3 unidades**.

La cadena **F-09 → clave → F-11** (extraer la clave por NFC y luego suplantar el contenido por RF) se
ha **demostrado en banco sobre las unidades propias del investigador**. El **alcance a un parque**
—que otras unidades compartan clave y configuración— **sigue sin acreditarse**.

Detalle y modelo de amenaza en
[`docs/security-findings.md`](docs/security-findings.md).

## 🧪 PoCs — inicio rápido

Los scripts basados en Unicorn ejecutan **funciones seleccionadas** del firmware con
sustituciones de hardware/RTOS; no emulan el dispositivo completo. El render de imagen y los
scripts HackRF TX/RX son **modelos Python** y no ejecutan firmware. Los primeros requieren **tus
propios** volcados autorizados (`flash_original.bin` @0x0, `rom_original.bin` @0x10000000,
`ram_original.bin` @0x20000000) en la **raíz del repositorio** (los scripts leen el directorio de
trabajo actual). No subas volcados ni secretos a GitHub.

```bash
python3 -m venv .venv
./.venv/bin/pip install unicorn pycryptodome Pillow numpy
./.venv/bin/python pocs/rf_to_epd_poc.py
```

Las PoCs de RF con HackRF son de **síntesis/análisis** de IQ; la de TX **no transmite** por
defecto y usa `0xFF` como clave predeterminada, pero acepta una clave configurable: no está
técnicamente restringida a ese valor ni garantiza funcionar con una etiqueta, y no se ha validado
su interoperabilidad por radio. Índice, alcance y entorno completos en
[`pocs/POCS-README.md`](pocs/POCS-README.md).

## Metodología

Reversing **bottom-up** asistido por agentes de IA (IDA Pro + Hex-Rays vía MCP), con disciplina de
contexto: una función a la vez y estado persistido en el IDB (nombres + comentarios) y en el
[diario de reversing](docs/reversing-log.md). El flujo (hojas → arquitectura → BIM → barrido de
confianza) está en [`docs/CLAUDE.md`](docs/CLAUDE.md) y [`workflow/`](workflow).

## Divulgación

Los documentos de `disclosure/` son **borradores no acreditados como enviados**, no una
divulgación coordinada completada, y sus propuestas de demostración no son pruebas ya realizadas.
Las referencias al canal del fabricante deben verificarse antes de cualquier contacto; no se ha
contactado con terceros durante esta revisión. Los PDF se conservan como versiones históricas: no
incorporan las aclaraciones posteriores de los Markdown. No uses afirmaciones de confidencialidad
o de "no publicación" de esos borradores para describir el estado actual de este repositorio
público.

## Licencia

[MIT](LICENSE), **solo** sobre el trabajo original (análisis, PoCs, herramientas). No cubre ni
incluye el firmware de Hanshow ni la ROM/SDK de Texas Instruments. Marcas y productos, de sus
respectivos dueños.

---

## 🎥 Demostración en vídeo

Captura **en banco** de los resultados de este trabajo sobre una **etiqueta propia**: control por RF
(entrega de imagen y/o LED) emulando el *gateway* con SDR, con el panel refrescando de forma autónoma.

https://github.com/user-attachments/assets/e3e873dc-3342-4a80-ab21-e5db08c38fc8

Si el reproductor no carga, abre el fichero directamente:
**[`videos/VID-20261208-WA0016.mp4`](videos/VID-20261208-WA0016.mp4)**.

> El vídeo **no** contiene identidades de unidad, valores de clave ni comandos de emisión: solo el
> efecto observable sobre hardware propio en laboratorio aislado.
