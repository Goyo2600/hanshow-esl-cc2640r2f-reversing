---
description: Analiza, nombra y tipa la siguiente función hoja sin resolver del firmware CC2640R2F (bottom-up), graba el resultado en el IDB y en reversing-log.md.
argument-hint: "[nº de funciones | 0xDIRECCION]  (por defecto 1)"
---

Trabajas sobre el firmware del TI CC2640R2F a través del servidor MCP `ida`. Sigue el método descrito en @CLAUDE.md.

**Alcance de esta ejecución:** `$ARGUMENTS`
- Vacío → procesa **1** función.
- Un número N → repite el ciclo para **N** funciones hoja.
- Una dirección `0x...` → procesa **esa** función concreta.

**Antes de empezar:** asegúrate de que hay una base abierta (`open_database` solo si no lo está). No reabras si ya hay una sesión activa.

Para cada función, ejecuta este ciclo con `execute_python`:

1. **Selecciona el objetivo.** Si te dieron una dirección, úsala. Si no, elige la mejor **función hoja sin nombrar**: una `sub_*` cuyas llamadas salientes apunten **todas** a funciones ya nombradas (biblioteca / ROM / resueltas). Entre las candidatas, prioriza la que tenga más xrefs entrantes o esté junto a código ya resuelto. Si no quedan hojas limpias, coge la `sub_*` con menos callees sin resolver y dilo explícitamente.

2. **Analiza.** Decompila a pseudocódigo Hex-Rays (y desensambla si hace falta). Revisa callers, callees, strings y constantes. Si se parece a una llamada del SDK, confírmalo con la tool `reference` antes de nombrar.

3. **Propón.** Un nombre según la convención de @CLAUDE.md, un prototipo (tipos de argumentos y retorno) y, si aplica, los **structs del SDK** que intervienen.

4. **Aplica al IDB.** Renombra la función, fija el prototipo/tipos, define y aplica los structs necesarios, y añade un **comentario** en la función con: propósito en una frase + nivel de confianza.

5. **Registra** en `reversing-log.md` (créalo si no existe) una línea con este formato:
   `0xDIRECCION | sub_antiguo -> nombre_nuevo | confianza alta/media/baja | notas / preguntas abiertas`

6. **Reporta** una línea por función: dirección, nombre nuevo y confianza. **No** vuelques el pseudocódigo completo salvo que se pida.

**Reglas:** una función a la vez, consultas acotadas, **no parchees bytes**, verifica xrefs antes de renombrar. Al terminar el lote, resume en 2-3 líneas qué quedó pendiente para la próxima pasada.
