---
description: Revisa funciones de confianza baja (sufijo _maybe) del CC2640R2F con el contexto ya enriquecido; asciende las que ahora se entienden y saca del pool las que no, para que la pasada converja.
argument-hint: "[nº de funciones | 0xDIRECCION]  (por defecto 10)"
---

Trabajas sobre el firmware del TI CC2640R2F a través del servidor MCP `ida`. Sigue las convenciones de @CLAUDE.md.

**Objetivo:** consolidar nombres provisionales. La pasada bottom-up dejó funciones con sufijo `_maybe` y confianza baja; ahora sus callers ya están resueltos y muchas se pueden fijar.

**Máquina de estados (clave para que la pasada avance):**
- `*_maybe` = pendiente de revisar.
- sin sufijo = ascendida con nombre firme.
- `*_lowconf` = **ya revisada** pero sigue sin resolverse — sale del pool para no volver a procesarse.

**Antes de empezar:** asegúrate de que hay una base abierta (`open_database` solo si no lo está).

**Alcance:** `$ARGUMENTS` — vacío → 10; un número N → N; una dirección `0x...` → esa.

Con `execute_python`, enumera **solo** las funciones cuyo nombre **termina en `_maybe`** (las pendientes), ordenadas por nº de callers (desc). Para las primeras según el alcance, una a una:

1. **Re-examina con el contexto actual.** Decompila; mira callers (ya nombrados), callees, strings, tipos. Confirma contra el SDK con `reference` si encaja.
2. **Decide y aplica en el IDB:**
   - **Ascender:** si el propósito está claro, renombra **quitando `_maybe`** y deja nombre firme (confianza alta/media).
   - **Sacar del pool:** si sigue sin estar claro, renombra cambiando el sufijo **`_maybe` → `_lowconf`** y anota en el comentario *qué falta* por resolver. NO la dejes en `_maybe`.
   - En ambos casos actualiza el comentario con el nivel de confianza.
3. **Registra** en `reversing-log.md` una línea (append, nunca edites líneas viejas):
   `VERIFY 0xDIRECCION | nombre_antes -> nombre_despues | confianza alta/media/baja | nota`

Al terminar el lote, imprime **en la última línea** exactamente este formato (lo usa el bucle para parar):
`MAYBE_RESTANTES: <nº de funciones que SIGUEN con sufijo _maybe en el IDB>`

**Reglas:** una función a la vez, consultas acotadas, **no parchees bytes**, verifica xrefs antes de renombrar. Un `_maybe` mal ascendido es peor que uno pasado a `_lowconf`: ante la duda, a `_lowconf`, no al nombre firme.
