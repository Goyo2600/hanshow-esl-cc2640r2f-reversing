# Reversing de una etiqueta electrónica de estantería (ESL) — TI CC2640R2F

<p align="center">
  <img src="https://img.shields.io/badge/target-TI%20CC2640R2F-E10600" alt="target">
  <img src="https://img.shields.io/badge/arch-ARM%20Cortex--M3%20·%20Thumb--2-1f6feb" alt="arch">
  <img src="https://img.shields.io/badge/security%20findings-11-d0021b" alt="findings">
  <img src="https://img.shields.io/badge/PoCs-8-2ea043" alt="pocs">
  <img src="https://img.shields.io/badge/tooling-IDA%20Pro%20·%20Hex--Rays-8957e5" alt="ida">
  <img src="https://img.shields.io/badge/license-MIT-3fb950" alt="license">
</p>

> ## 🏷️ TL;DR
> **Bottom-up reverse engineering of a retail Electronic Shelf Label: firmware architecture, security findings and an emulated NFC-to-display threat chain.**
>
> One unprovisioned lab tag. AI-assisted static analysis and partial firmware emulation, with PCB correlation and a reported hardware NFC SELECT check. No demonstrated end-to-end RF attack or provisioned-key extraction in the published evidence.

![Resumen: análisis estático, emulación parcial y hardware](docs/overview.svg)

Ingeniería inversa **bottom-up e iterativa** del firmware de una etiqueta electrónica de
estantería (ESL) de Hanshow basada en el SoC **TI CC2640R2F** (ARM Cortex-M3, Thumb-2):
arranque y gestor BIM, RTOS, protocolo RF propietario dual-PHY, pipeline de pantalla e-paper,
frontend NFC y cadena de **actualización de imagen/OTA**. Análisis sobre una **única unidad de
laboratorio sin aprovisionar**, asistido por agentes de IA, con emulación parcial y correlación
con el hardware físico.

**El objetivo en una línea.** MCU **TI CC2640R2F** · rol: **ESL** (pantalla e-paper 2.13″ 122×250,
SSD1675-class) · RF propietario **dual-PHY** (2-FSK GenFSK + BLE5) sobre **TI-RTOS** (sin stack
BLE/ICall) · NFC **Type-4** sobre SPI (chip **Fudan FM11NC08S**) · OTA/imagen **cifrada AES-128**
pero **sin firma**. Placa `HS_EL5102`.

## 🗺️ Explora el proyecto

| Sección | Qué encontrarás |
| --- | --- |
| 📐 [Arquitectura del firmware](docs/firmware-architecture.md) | Arranque, RTOS, RF dual-PHY, FSM del protocolo, BIM, pipeline EPD (§12), NFC (§13) y evidencia física (§14) |
| 🛡️ [Hallazgos de seguridad](docs/security-findings.md) | Los 11 hallazgos (F-01…F-11, incluido F-06 informativo): severidad, precondición, impacto y cadena |
| 🧪 [PoCs educativas](pocs/POCS-README.md) | Índice, alcance y entorno de las 8 PoCs: emulación Unicorn parcial, render Python y modelos HackRF TX/RX |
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
- 🖼️ **E-paper image + OTA pipeline**: the analyzed paths lack a signature/MAC. Acceptance logic is exercised in emulation; AES and hardware interactions are modeled or stubbed.
- 🔑 **Pre-auth NFC out-of-bounds read** (F-09): synthetic-key disclosure in emulation, with a conditional chain to **display / price spoofing** (F-11). Provisioned hardware extraction and the complete over-the-air chain are not demonstrated here.
- 🧪 **8 educational PoCs** — Partial Unicorn emulation + Python rendering and HackRF IQ models. No live attack; default `0xFF` keys; TX off by default.
- 🔩 **Cross-checked against the physical PCB** (chip IDs, debug header, LED & UART pinout).
- 🛡️ **11 research findings** (F-01…F-11), including informational F-06, plus a PSIRT notification draft. These are not 11 vendor-confirmed vulnerabilities.

> ⚠️ **Firmware, IDA database and TI SDK symbols are NOT included** (proprietary). Research / educational use only.

---

## Estado de la evidencia

El análisis corresponde a **una unidad sin aprovisionar**. Se separan el análisis estático, la
emulación de funciones concretas con periféricos sustituidos y las pruebas físicas descritas.
La comprobación NFC física documentada se limita a activación y primer `SELECT` sin autenticación;
**no demuestra la extracción de una clave de una unidad aprovisionada ni la cadena RF completa**.
El alcance entre etiquetas depende de si comparten clave y configuración, dato no confirmado.
El repositorio incluye borradores de comunicación, **no constancia de envío, acuse del fabricante,
validación independiente ni CVE**. Véase la [revisión de consistencia](docs/consistency-review.md).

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
  radioeléctrico, y los parámetros PHY pendientes y la ausencia de validación RF real limitan
  sus conclusiones.
- Trabajo realizado sobre una **única unidad de laboratorio sin aprovisionar**. Sin garantías;
  úsalo bajo tu responsabilidad.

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

Once hallazgos (F-01…F-11, incluido F-06 informativo), entre ellos:

- **F-01**: ausencia de firma en la OTA.
- **F-07**: AES-ECB sin MAC.
- **F-09** ⭑: lectura OOB pre-auth en el parser NFC que filtra la clave de transporte.
- **F-10**: escritura OOB en el mismo parser.
- **F-11** ⭑: suplantación de contenido/precio de pantalla por RF.

La cadena **F-09 → clave → F-11** permite falsificar precios **como impacto potencial**,
condicionado a la extracción efectiva de la clave, a la compatibilidad RF y al ámbito real de
claves compartidas. No se ha acreditado ese alcance en campo.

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
