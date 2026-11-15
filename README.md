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
> **A full bottom-up teardown of a retail Electronic Shelf Label — from raw flash bytes to a pre-auth key leak that chains into over-the-air price spoofing.**
>
> One unprovisioned lab tag. No vendor docs. Pure static + emulated reverse engineering.

### ✨ Highlights

- 🔬 **~520 functions** (app + bootloader/BIM) named & typed in **IDA Pro / Hex-Rays**, bottom-up.
- 📡 **Proprietary dual-PHY RF** (2-FSK GenFSK + BLE5) reversed **to the byte** — framing, AES-ECB session block, node-salted CRC.
- 🖼️ **E-paper image + OTA pipeline**: AES-128 encrypted **but cryptographically unsigned** → attacker-controlled content is accepted.
- 🔑 **Pre-auth NFC out-of-bounds read leaks the transport key** (F-09) → chains straight into **display / price spoofing** (F-11).
- 🧪 **8 educational PoCs** — Unicorn emulation + HackRF IQ synth/analysis. No live attack; default `0xFF` keys; TX off by default.
- 🔩 **Cross-checked against the physical PCB** (chip IDs, debug header, LED & UART pinout).
- 🛡️ **11 security findings** (F-01…F-11) with a coordinated-disclosure PSIRT draft.

> ⚠️ **Firmware, IDA database and TI SDK symbols are NOT included** (proprietary). Research / educational use only.

---

**Resumen (ES).** Ingeniería inversa, **bottom-up e iterativa**, del firmware de una etiqueta electrónica
de estantería (ESL) de Hanshow basada en el SoC **Texas Instruments CC2640R2F** (ARM Cortex-M3, Thumb-2):
arranque y gestor BIM, RTOS, bucle de eventos, protocolo RF propietario dual-PHY, pipeline de pantalla
e-paper, frontend NFC, y la cadena de **actualización de imagen/OTA**. Incluye el análisis completo,
once hallazgos de seguridad, PoCs educativas y correlación con el hardware físico (foto del PCB).

---

## ⚠️ Aviso legal y ético (léelo)

- **Propósito educativo y de investigación de seguridad.** Material publicado para compartir
  metodología de ingeniería inversa y análisis de seguridad de sistemas embebidos.
- **El firmware NO se incluye.** Los volcados (`flash/rom/ram_original.bin`), la base de datos de IDA
  (`.i64`) y los exportes de símbolos del SDK de TI **no** forman parte de este repositorio por ser
  propiedad de Hanshow / Texas Instruments. Para ejecutar los PoCs necesitas aportar **tu propio**
  volcado de una unidad **tuya**.
- **Divulgación coordinada.** Los hallazgos afectan a un producto real. Se acompañan de un borrador de
  notificación al fabricante (`disclosure/`). No uses esto contra dispositivos que no te pertenezcan ni
  contra infraestructura ajena; respeta la legislación de tu jurisdicción sobre ingeniería inversa.
- **Sin material directamente accionable.** No se publican claves, imágenes modificadas funcionales ni
  generadores de tramas RF transmitibles. Las PoCs corren en **emulación** sobre un dump **no
  provisionado** (claves por defecto / imaginarias) y **no** se comunican con hardware real.
- Trabajo realizado sobre una **única unidad de laboratorio sin aprovisionar**. Sin garantías; úsalo
  bajo tu responsabilidad.

---

## El objetivo en una línea

MCU **TI CC2640R2F** · rol: **ESL** (pantalla e-paper 2.13″ 122×250, SSD1675-class) · RF propietario
**dual-PHY** (2-FSK GenFSK + BLE5) sobre **TI-RTOS** (sin stack BLE/ICall) · NFC **Type-4** sobre SPI
(chip **Fudan FM11NC08S**) · OTA/imagen **cifrada AES-128** pero **sin firma**. Placa `HS_EL5102`.

## 📸 El hardware

<p align="center">
  <img src="hardware/pcb_front.png" alt="PCB — cara frontal" width="46%">
  &nbsp;&nbsp;
  <img src="hardware/pcb_back.png" alt="PCB — cara trasera" width="46%">
</p>

<p align="center"><sub>Placa <code>HS_EL5102</code> (caras frontal y trasera). Visibles: MCU <b>CC2640R2F</b> + XTAL 24 MHz, chip NFC <b>FM11NC08S</b>, conector del panel e-paper y la cabecera de debug poblada (JTAG/SWD + UART del bootloader). El análisis se contrastó 1:1 con esta foto — ver §14.1 de <code>docs/firmware-architecture.md</code>.</sub></p>

## Resumen de hallazgos

El firmware **no verifica autenticidad criptográfica**: la integridad es solo CRC16 (BIM) y MD5 sin
clave (app); el AES-128 va en **modo ECB sin MAC** y solo cifra el transporte. Toda la seguridad del
canal cuelga del secreto de una **clave simétrica de transporte** provisionada por radio.

Once hallazgos (F-01…F-11): ausencia de firma (F-01), copia del BIM sin bounds (F-02), escritura OOB
por índice de bloque en OTA (F-03), sin anti-rollback (F-04), interfaces de depuración abiertas (F-05),
ruta de flash externa muerta (F-06, informativo), AES-ECB sin MAC (F-07), canal NFC privilegiado con
auth ECB débil (F-08), **lectura OOB en el parser NFC que filtra la clave de transporte sin
autenticar** (F-09 ⭑), escritura OOB en el mismo parser (F-10), y **suplantación de
contenido/precio de pantalla por RF** (F-11 ⭑). La cadena **F-09 → clave → F-11** permite falsificar
precios a escala. Detalle y modelo de amenaza en [`docs/security-findings.md`](docs/security-findings.md).

## Estructura del repositorio

```
docs/
  firmware-architecture.md   Arquitectura completa: arranque, RTOS, RF, FSM del protocolo,
                             BIM, pipeline EPD (§12), NFC (§13), evidencia física (§14).
  security-findings.md       Los 11 hallazgos (F-01…F-11): severidad, precondición, impacto, cadena.
  reversing-log.md           Diario append-only de todo el naming (dirección, antiguo→nuevo, confianza).
  idb-excerpts.md            Muestras de pseudocódigo decompilado de funciones clave.
  CLAUDE.md                  Memoria operativa / metodología del flujo de reversing con agentes.
pocs/
  POCS-README.md             Índice, alcance y entorno de las PoCs.
  nfc_f09_poc.py             Fuga de clave por el parser APDU NFC sin autenticar (F-09).
  ota_f01_poc.py             La OTA no verifica firma: acepta imágenes con solo clave+MD5 (F-01).
  epd_hola_mundo_poc.py      Render "Hola mundo" al formato nativo del panel.
  epd_delivery_poc.py        Entrega de imagen a la EPD (transporte → aceptación → slot → píxeles).
  rf_commands_poc.py         Espacio de comandos RF (beacon/sesión/OTA) + gate de clave.
  rf_to_epd_poc.py           Camino RF → actualización de imagen EPD por la FSM real (F-11).
  rf_hackrf_tx_poc.py        Síntesis de trama 2-FSK para HackRF (lab; no emite por defecto).
  rf_hackrf_rx_poc.py        Captura/análisis RX con HackRF: deduce la capa física de una trama real.
  esl_slot*.png              Imágenes de etiqueta extraídas del dump.
hardware/
  pcb_front.png / pcb_back.png   Fotos del PCB (dos caras): BOM, conector EPD, cabecera de debug.
disclosure/
  psirt-notification-draft.md/.pdf   Borrador de notificación al fabricante (divulgación coordinada).
  psirt-demo-guion.md/.pdf           Guion de demostración controlada (dos ramas de impacto).
workflow/
  reverse-*.sh, commands/*.md        Scripts y slash-commands del flujo de reversing con agentes.
```

## PoCs — cómo ejecutarlas

Las PoCs ejecutan el **código real** del firmware en **emulación (Unicorn)**. Necesitan que **aportes
tu propio** volcado (`flash_original.bin` @0x0, `rom_original.bin` @0x10000000,
`ram_original.bin` @0x20000000) en el directorio de trabajo.

```bash
python3 -m venv .venv
./.venv/bin/pip install unicorn pycryptodome Pillow numpy
cd pocs && ../.venv/bin/python rf_to_epd_poc.py
```

Las dos PoCs de RF con HackRF (`rf_hackrf_tx/rx_poc.py`) son de **síntesis/análisis** de IQ; la de TX
**no transmite** por defecto y usa la clave por defecto `0xFF` (solo "hablaría" con una unidad de
laboratorio sin aprovisionar). Ver [`pocs/POCS-README.md`](pocs/POCS-README.md).

## Metodología

Reversing **bottom-up** asistido por agentes de IA (IDA Pro + Hex-Rays vía MCP), con disciplina de
contexto: una función a la vez, estado persistido en el IDB (nombres + comentarios) y en
[`docs/reversing-log.md`](docs/reversing-log.md). El flujo (hojas → arquitectura → BIM → barrido de
confianza) está en [`docs/CLAUDE.md`](docs/CLAUDE.md) y [`workflow/`](workflow).

## Divulgación

Hanshow publica una política de divulgación (`security@hanshow.com`). El material de este repositorio
se preparó para una divulgación coordinada y **omite** deliberadamente lo directamente accionable. Si
reutilizas el análisis, mantén esa disciplina.

## Licencia

[MIT](LICENSE), **solo** sobre el trabajo original (análisis, PoCs, herramientas). No cubre ni incluye
el firmware de Hanshow ni la ROM/SDK de Texas Instruments. Marcas y productos, de sus respectivos dueños.
