#!/usr/bin/env bash
# Pasada de consolidación: revisa las funciones _maybe (confianza baja) del
# CC2640R2F con el contexto ya enriquecido y sube su confianza. Sesión fresca
# por lote; estado en el IDB + reversing-log.md. Ejecútalo desde la raíz del
# proyecto. Para antes con: el sentinel MAYBE_RESTANTES: 0.
set -euo pipefail

# --- Config -------------------------------------------------------------
BATCH=10
MAX_ITERS=60
MODEL="sonnet"
LOG="reversing-log.md"
IDA_TOOLS="mcp__plugin_ida-mcp_ida,Edit,Write"
# ------------------------------------------------------------------------

touch "$LOG"

for i in $(seq 1 "$MAX_ITERS"); do
  echo "=== Verify lote $i/$MAX_ITERS ($(date +%H:%M:%S)) ==="

  out=$(claude -p "/verify-maybe $BATCH" \
          --model "$MODEL" \
          --allowedTools "$IDA_TOOLS" \
          --output-format json)

  echo "$out" | jq -r '.result'
  echo "$out" | jq -r '"  coste lote: $" + (.total_cost_usd | tostring)' 2>/dev/null || true

  # Parada por el sentinel que imprime /verify-maybe en su última línea
  restantes=$(echo "$out" | jq -r '.result' \
    | grep -oE 'MAYBE_RESTANTES: *[0-9]+' | grep -oE '[0-9]+' | tail -1)
  echo "  _maybe restantes: ${restantes:-desconocido}"

  if [ "${restantes:-X}" = "0" ]; then
    echo "Sin _maybe pendientes → fin."
    break
  fi
done

echo "Hecho. Revisa $LOG: las líneas VERIFY (ascendidas) y las que sigan en _maybe."
