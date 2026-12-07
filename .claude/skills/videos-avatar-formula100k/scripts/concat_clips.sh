#!/usr/bin/env bash
# concat_clips.sh — Concatena sub-clips MP4 en un único BORRADOR_RAW.mp4 con ffmpeg.
#
# Uso:
#   bash concat_clips.sh <concat-list.txt> <output.mp4>
#
# Formato de concat-list.txt:
#   file 'clips/scene-01-angle-1.mp4'
#   file 'clips/scene-01-angle-2.mp4'
#   file 'clips/scene-02-angle-1.mp4'
#   ...
#
# Notas:
# - Re-codifica (no copy) para garantizar compatibilidad entre clips de
#   distintos motores (Hedra 720p vs Higgsfield Wan 1080p, etc).
# - libx264 preset=fast, CRF=20 = balance calidad/tiempo razonable.
# - +faststart pone el moov atom al inicio (mejor para preview/streaming).
#
# Exit codes:
#   0 → MP4 generado
#   1 → ffmpeg no instalado
#   2 → args inválidos / archivo de concat list no existe
#   3 → ffmpeg falló

set -euo pipefail

if ! command -v ffmpeg &>/dev/null; then
  echo "ERROR: ffmpeg no instalado. Solución: brew install ffmpeg" >&2
  exit 1
fi

if [[ $# -lt 2 ]]; then
  echo "ERROR: uso: concat_clips.sh <concat-list.txt> <output.mp4>" >&2
  exit 2
fi

CONCAT_LIST="$1"
OUTPUT="$2"

if [[ ! -f "$CONCAT_LIST" ]]; then
  echo "ERROR: no existe $CONCAT_LIST" >&2
  exit 2
fi

mkdir -p "$(dirname "$OUTPUT")"

echo "→ Concatenando con ffmpeg…"
echo "  Input list: $CONCAT_LIST"
echo "  Output:     $OUTPUT"

# Cambiar al directorio del concat list para que los paths relativos funcionen
CONCAT_DIR="$(cd "$(dirname "$CONCAT_LIST")" && pwd)"
CONCAT_FILE="$(basename "$CONCAT_LIST")"

(
  cd "$CONCAT_DIR"
  ffmpeg -y -hide_banner -loglevel error -stats \
    -f concat -safe 0 -i "$CONCAT_FILE" \
    -c:v libx264 -preset fast -crf 20 \
    -c:a aac -b:a 192k \
    -movflags +faststart \
    "$OUTPUT"
)

if [[ ! -s "$OUTPUT" ]]; then
  echo "ERROR: el output está vacío después de ffmpeg" >&2
  exit 3
fi

SIZE_MB=$(awk "BEGIN {printf \"%.2f\", $(stat -f%z "$OUTPUT" 2>/dev/null || stat -c%s "$OUTPUT") / 1048576}")
echo "✓ Generado: $OUTPUT (${SIZE_MB} MB)"
