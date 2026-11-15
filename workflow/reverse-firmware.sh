#!/usr/bin/env bash
# Automatiza el reversing bottom-up del firmware CC2640R2F con Claude Code.
# Cada iteración es una SESIÓN FRESCA (sin --continue): el contexto se resetea
# por lote y el estado persiste en reversing-log.md + el IDB. Ejecútalo desde
# la raíz del proyecto (donde están CLAUDE.md y .claude/commands/next-leaf.md).
set -euo pipefail

# --- Config -------------------------------------------------------------
BATCH=15                 # funciones por lote
MAX_ITERS=40             # tope de lotes (red de seguridad)
MODEL="sonnet"
LOG="reversing-log.md"

# Allowlist a NIVEL DE SERVIDOR: autoriza TODAS las tools del MCP de IDA
# (list_databases, open_database, execute_python, reference, y las demás 6).
# Si alguna tool siguiera denegada, sustituye esta línea por la lista
# explícita de los 6 nombres exactos (los ves con /mcp), separados por comas.
IDA_TOOLS="mcp__plugin_ida-mcp_ida,Edit,Write"
# ------------------------------------------------------------------------

touch "$LOG"             # asegura que exista: evita errores y paradas en falso
empty_streak=0           # lotes consecutivos sin progreso

for i in $(seq 1 "$MAX_ITERS"); do
  before=$(wc -l < "$LOG")
  echo "=== Lote $i/$MAX_ITERS ($(date +%H:%M:%S)) ==="

  out=$(claude -p "/next-leaf $BATCH" \
          --model "$MODEL" \
          --allowedTools "$IDA_TOOLS" \
          --output-format json)

  echo "$out" | jq -r '.result'
  echo "$out" | jq -r '"  coste lote: $" + (.total_cost_usd | tostring)' 2>/dev/null || true

  # Parada: dos lotes seguidos sin añadir líneas al log → no quedan hojas
  after=$(wc -l < "$LOG")
  if [ "$after" -le "$before" ]; then
    empty_streak=$((empty_streak + 1))
    echo "  (lote sin progreso: $empty_streak)"
    [ "$empty_streak" -ge 2 ] && { echo "Dos lotes sin progreso → fin."; break; }
  else
    empty_streak=0
  fi
done

echo "Hecho. Revisa $LOG, en especial las entradas de confianza baja."
