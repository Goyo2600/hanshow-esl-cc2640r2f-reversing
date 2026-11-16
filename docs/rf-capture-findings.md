# RF capture — protocolo validado sobre hardware real

> Validación **en el aire**, con una **HackRF One**, de la capa física que se había deducido por
> reversing estático. Captura **pasiva** (solo recepción) de un *heartbeat* de una etiqueta propia de
> laboratorio. No se transmite nada. Cierra los 4 parámetros que en `pocs/rf_hackrf_tx_poc.py` estaban
> marcados `[VERIFICAR]`.
>
> **EN:** On-air validation (HackRF One, RX only) of the physical layer deduced via static reversing.
> Passive capture of a tag heartbeat — closes the 4 parameters previously marked `[VERIFICAR]`.

## Resultado

| Parámetro | Valor (medido del aire) | Cómo |
|---|---|---|
| Frecuencia del *heartbeat* | **2401 MHz** (canal 2) | detección de energía por bloques |
| Canal de datos (gateway→tag) | 174 → **2487 MHz** | anunciado en el propio frame (bytes de canal `0xAE`) |
| Modulación / tasa | **2-GFSK, 100 kbaud**, MSB-first, polaridad normal | demod FM + barrido de fase |
| Preámbulo | **`AA AA AA AA`** (4 B) | — |
| Sync word | **`0x52567853`** (32 b) — coincide con `g_node_radio_ids[2:6]` | anclaje por correlación (Hamming **0/32**) |
| Whitening | **OFF** (frame legible en claro) | de-whiten innecesario |
| CRC del radio | **CRC-16/AUG-CCITT** (poly `0x1021`, init `0x1D0F`, sin reflexión, sin xorout), 26 B de payload, **big-endian** | fuerza bruta de variantes + validación cruzada |
| Trama | `sync(4) + payload 26B (CTRL 0x81…) + CRC(2)` | — |
| Cadencia observada | ~44 s entre *heartbeats* | marcas de tiempo de las ráfagas |

## Método (resumen honesto, incluidos los callejones)

1. `hackrf_sweep` **falló** (`Pipe error`): fuerza 20 Msps y el bus USB compartido no los sostiene.
   → se descartó el barrido y se pasó a **captura a frecuencia fija** con `hackrf_transfer`.
2. Primeros intentos en **2487 MHz** (canal 174 del dump): **vacíos**. Un control en la banda WiFi
   (2437 MHz) confirmó que la cadena RX **sí** oye 2.4 GHz → el problema no era la antena, sino que la
   etiqueta **no emite** en 2487 (ese es su canal de *datos*, no el de *heartbeat*).
3. Con la frecuencia correcta (**2401 MHz**) y una captura larga (~4 min, el *heartbeat* es esporádico),
   se capturó la ráfaga. Demodulación 2-FSK (discriminador FM, 20 muestras/símbolo a 2 Msps).
4. **Anclaje por sync word**: en vez de fiarse del detector de preámbulo, se correlacionó el stream
   demodulado contra el sync conocido `0x52567853` probando fase, polaridad y orden de bits →
   match **Hamming 0/32**, que fija alineación, polaridad (normal) y orden (MSB-first) de golpe.
5. **CRC**: búsqueda exhaustiva de variantes CRC-16 sobre los bytes exactos → **AUG-CCITT init 0x1D0F**,
   y se **verificó en 5/5** *heartbeats* distintos de la captura (payloads y CRCs distintos, todos
   cuadran). Es el CRC que la investigación pública previa no había logrado fijar.

## Qué valida del reversing estático

- La **sync word sale de `g_node_radio_ids`** (lo deducido en §7 / `firmware-architecture.md`): el valor
  on-air `0x52567853` son exactamente los bytes `[2:6]` de ese global.
- Tramas de **26 bytes** (= `SESSION_LEN`/`HEARTBEAT_LEN`).
- El **canal 174 (2487 MHz)** del dump es el canal de **datos**, coherente con el campo de canal del
  frame — no el de *heartbeat*.
- 2-GFSK a 100/500 kbaud (aquí el *heartbeat* usa 100 kbaud, el modo 0 deducido).

## Reproducir

Herramientas en `pocs/`: la captura y el análisis se hicieron con `rf_hackrf_rx_poc.py`
(`capture` / `analyze`) más un anclaje por sync word. Los parámetros confirmados están ya en
`PHY_PARAMS` de `pocs/rf_hackrf_tx_poc.py`. Requiere tu **propia** etiqueta y una antena de 2.4 GHz
(la captura original se hizo en campo cercano con una antena sub-GHz, subóptima pero suficiente a pocos
cm). Nada de esto transmite hacia la etiqueta: es escucha pasiva para documentar el protocolo.
