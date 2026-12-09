# Revisión de consistencia documental

Fecha: 2026-11-15. Base revisada: commit `690666b` de `main`.

## Alcance

Revisión estática de la portada, índice de PoCs, informe de hallazgos, borradores de
divulgación y su correspondencia con los scripts, la arquitectura y los extractos del IDB.
No es una nueva auditoría del firmware ni una validación independiente de los hallazgos.

No se dispone aquí de los volcados originales ni del IDB completo. No se han ejecutado
PoCs, emitido RF, conectado hardware, extraído claves ni contactado con el fabricante.
La revisión no cambia los algoritmos ni añade capacidades de ataque.

## Correcciones

| Tema | Incongruencia | Tratamiento |
|---|---|---|
| Alcance de RF | La portada negaba generadores transmitibles, pero TX genera IQ y contiene emisión opcional; RX contiene captura | Aviso ajustado a las capacidades existentes, sin modificar los scripts |
| Clave por defecto | Se decía que TX no admitía claves de campo, pero su argumento de clave es configurable | Se distingue valor por defecto de restricción técnica |
| Tipo de pruebas | Se atribuía emulación de firmware a los ocho scripts | Cinco usan Unicorn; render, TX y RX son Python sin ejecución del firmware *(ampliado después a 9 scripts / 6 con Unicorn al añadir la PoC de F-12)* |
| Fidelidad TX | Se presentaban solo parámetros PHY como pendientes, aunque el constructor de sesión contiene simplificaciones didácticas respecto a la documentación | Se documenta que tampoco está validada la fidelidad de aplicación; no se completa el generador |
| Evidencia física NFC | Un SELECT pre-auth se presentaba junto a la fuga de clave, dando pie a leer ambos como confirmados físicamente | Se separan primer SELECT físico descrito, lectura OOB emulada y extracción aprovisionada no demostrada |
| Alcance entre etiquetas | Se afirmaba falsificación de precios a escala sin conocer el ámbito de claves | Impacto condicionado a clave, configuración y compatibilidad RF reales |
| AES en F-01 | Figuraba una duda ECB/CTR ya resuelta por el dispatcher descrito en el mismo informe | Se alinea F-01 con F-07, sin afirmar que Unicorn emule CRYPTO |
| Once hallazgos | El total podía confundirse con once vulnerabilidades confirmadas | Se mantiene F-01 a F-11 y se explicita F-06 informativo, sin confirmación del fabricante *(ampliado después a F-13; ver [Actualización 2026-12-09](#actualización-2026-12-09--validación-física-sobre-hardware-propio))* |
| Estado de publicación | El informe público seguía llamándose borrador interno no publicado | Estado actualizado y borradores de notificación identificados como tales |
| Instrucciones locales | La portada cambiaba a `pocs/`, pero los scripts buscan dumps en el directorio de trabajo | Ejecución documentada desde la raíz; no se cambian los scripts |
| Inferencia RX | Se afirmaba ausencia de falsos positivos por CRC16 y corrección general por selftest | Se acota a un ensayo sintético y a candidatos sujetos a corroboración |

## Límites que siguen abiertos

- La extracción efectiva de una clave aprovisionada, el envío RF y la actualización de
  pantalla física no se acreditan con la emulación parcial publicada.
- El SELECT físico se conserva como resultado descrito por el análisis previo. No hay una
  captura bruta incluida que permita verificarlo de forma independiente.
- El alcance de claves compartidas y la configuración de unidades en producción siguen
  sin confirmar. La foto de una cabecera accesible no prueba el estado de todo el producto.
- Las severidades son propuestas del análisis. No se aporta constancia de asignación de
  CVE, aceptación del fabricante ni validación independiente.
- Los volcados y el IDB no están distribuidos. La reproducibilidad completa exige material
  propio autorizado; comprobar sintaxis o leer código no sustituye reproducir los resultados.
- Los scripts, comentarios de código y el diario de reversing se conservan sin cambios.
  Sus afirmaciones históricas de confirmación deben leerse con estas limitaciones, no como
  evidencia nueva. El diario es un registro de trabajo, no un inventario auditado del IDB.
- Los PDF de `disclosure/` se conservan como **versiones históricas**, sin regenerar. No
  incluyen estas aclaraciones y no están listos para enviarse como reflejo del estado actual.
  Los Markdown incorporan un aviso visible al principio. No consta envío ni embargo acordado.

## Fuentes dentro del repositorio

- [Portada](../README.md).
- [Índice y alcance de PoCs](../pocs/POCS-README.md).
- [Hallazgos](security-findings.md).
- [Arquitectura](firmware-architecture.md) y [extractos del IDB](idb-excerpts.md).
- [Código TX](../pocs/rf_hackrf_tx_poc.py), [RX](../pocs/rf_hackrf_rx_poc.py) y
  [render Python](../pocs/epd_hola_mundo_poc.py), inspeccionados sin ejecutarlos.
- [Notificación en borrador](../disclosure/psirt-notification-draft.md) y
  [guion propuesto](../disclosure/psirt-demo-guion.md).

Esta revisión corrige la presentación de la evidencia, no certifica que los hallazgos sean
explotables ni los descarta. Una validación física futura debe registrar condiciones,
resultados positivos y negativos y ámbito exacto, sin publicar secretos.

## Actualización 2026-12-09 — validación física sobre hardware propio

Desde la revisión del 2026-11-15 se han realizado **pruebas físicas sobre las unidades propias del
investigador** (banco de laboratorio aislado) que **superan** varios de los "límites abiertos"
anteriores. Lo demostrado, calibrado a lo que realmente ocurrió:

| Antes (2026-11-15) | Ahora (demostrado en banco, hardware propio) |
|---|---|
| Extracción de clave aprovisionada **no acreditada** (solo primer SELECT) | **F-09 demostrado**: extracción de la **clave de transporte real** de una unidad **aprovisionada** por el camino NFC pre-auth (READ BINARY OOB), sin challenge-response AES. **El valor de la clave NO se publica.** |
| Envío RF y actualización de pantalla física **no acreditados** | **F-11/F-12 demostrados**: control del **LED por RF** y **entrega de imagen por RF con refresco autónomo del panel** (el propio comando 0x80 dispara el refresco); además actualización **repetible y multi-etiqueta** con confirmación por el canal de respuesta. |
| — | **F-13 demostrado** en **3 unidades**: fuga de identidad de nodo por NFC sin autenticar (`cmd 5`). |

**Límites que siguen abiertos:** el **alcance a un parque** (que otras unidades compartan clave y
configuración) **no se ha demostrado**; tampoco la **sustitución OTA de firmware end-to-end** sobre el
dispositivo. No consta validación independiente, aceptación del fabricante ni CVE. **No se publican**
valores de clave, exploits, emisores de RF ni identidades de unidades; la mecánica se documenta en
[`rf-control-mechanism.md`](rf-control-mechanism.md) y
[`nfc-identity-leak-mechanism.md`](nfc-identity-leak-mechanism.md).
