#!/usr/bin/env bash
# Barrido final: repasa las funciones _lowconf del firmware ESL CC2640R2F con la
# arquitectura ya completa. Cada una se asciende a nombre firme o se marca _hard
# (irresoluble sin info externa), de modo que el pool _lowconf drena a 0.
# Sesión fresca por lote; estado en el IDB + reversing-log.md. Ejecútalo desde
# la raíz del proyecto. Para antes con el sentinel LOWCONF_RESTANTES: 0.
set -euo pipefail

# --- Config -------------------------------------------------------------
BATCH=10
MAX_ITERS=40
MODEL="sonnet"
LOG="reversing-log.md"
IDA_TOOLS="mcp__plugin_ida-mcp_ida,Edit,Write"   # servidor IDA completo + escritura del log
# ------------------------------------------------------------------------

touch "$LOG"

for i in $(seq 1 "$MAX_ITERS"); do
  echo "=== Lowconf lote $i/$MAX_ITERS ($(date +%H:%M:%S)) ==="

  out=$(claude -p "/resolve-lowconf $BATCH" \
          --model "$MODEL" \
          --allowedTools "$IDA_TOOLS" \
          --output-format json)

  echo "$out" | jq -r '.result'
  echo "$out" | jq -r '"  coste lote: $" + (.total_cost_usd | tostring)' 2>/dev/null || true

  # Parada por el sentinel que imprime /resolve-lowconf en su última línea
  restantes=$(echo "$out" | jq -r '.result' \
    | grep -oE 'LOWCONF_RESTANTES: *[0-9]+' | grep -oE '[0-9]+' | tail -1)
  echo "  _lowconf restantes: ${restantes:-desconocido}"

  if [ "${restantes:-X}" = "0" ]; then
    echo "Sin _lowconf pendientes → fin."
    break
  fi
done

echo "Hecho. Revisa $LOG: líneas RESOLVE (ascendidas) y las marcadas _hard (necesitan info externa)."
