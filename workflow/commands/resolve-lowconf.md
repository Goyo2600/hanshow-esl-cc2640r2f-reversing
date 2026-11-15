---
description: Repaso final de las funciones _lowconf del CC2640R2F con la arquitectura ya completa; asciende las que ahora encajan y marca _hard las irresolubles, para que el pool converja.
argument-hint: "[nº de funciones | 0xDIRECCION]  (por defecto 10)"
---

Trabajas sobre el firmware ESL del TI CC2640R2F a través del servidor MCP `ida`. La arquitectura está **completa**: lee @CLAUDE.md y apóyate en `firmware-architecture.md` (arranque, interrupciones, tareas, bucle de eventos, camino RF, máquina de estados). Muchas `_lowconf` quedaron dudosas por falta de contexto de caller que **ahora ya existe**.

**Máquina de estados (clave para converger):**
- `*_lowconf` = pendiente de este repaso final.
- sin sufijo = resuelta con nombre firme.
- `*_hard` = **ya revisada a fondo con la arquitectura completa** y aun así irresoluble sin información externa (firmware del gateway, capturas RF, datos de otro dispositivo). Sale del pool. NO se vuelve a procesar.

**Antes de empezar:** asegúrate de que hay una base abierta (`open_database` solo si no lo está).

**Alcance:** `$ARGUMENTS` — vacío → 10; un número N → N; una dirección `0x...` → esa.

Con `execute_python`, enumera **solo** las funciones cuyo nombre **termina en `_lowconf`**, ordenadas por nº de callers (desc). Para las primeras según el alcance, una a una:

1. **Re-examina con la arquitectura completa.** Decompila; mira callers, callees, strings, tipos. Sitúala en el mapa: ¿cuelga de un estado de la FSM, de un handler de beacon/sesión, del camino RF, del bucle de eventos, de un driver (EPD, NV, SSI, ADC, watchdog)? Usa los globales ya nombrados (`g_proto_*`, `g_app_rtos`, `g_node_radio_ids`, etc.) y `reference` para la API de IDA cuando haga falta.
2. **Decide y aplica en el IDB:**
   - **Ascender:** si ahora el propósito está claro, renombra **quitando `_lowconf`** (nombre firme, confianza alta/media) y aplica tipos/structs si procede.
   - **Marcar `_hard`:** si tras el análisis a fondo sigue sin resolverse, renombra **`_lowconf` → `_hard`** y comenta *exactamente qué información externa haría falta* para cerrarla. NO la dejes en `_lowconf`.
   - Actualiza el comentario con el nivel de confianza en ambos casos.
3. **Registra** en `reversing-log.md` (append, nunca editar líneas viejas):
   `RESOLVE 0xDIRECCION | nombre_antes -> nombre_despues | confianza alta/media/baja/hard | nota`

Al terminar el lote, imprime **en la última línea** exactamente este formato (lo usa el bucle para parar):
`LOWCONF_RESTANTES: <nº de funciones que SIGUEN con sufijo _lowconf en el IDB>`

**Reglas:** una función a la vez, consultas acotadas, **no parchees bytes**, verifica xrefs antes de renombrar. Ojo con fronteras truncadas por thunks ROM mal marcados `__noreturn` (ver @CLAUDE.md). Un nombre firme equivocado contamina; ante la duda real, a `_hard`, no a un nombre inventado.
