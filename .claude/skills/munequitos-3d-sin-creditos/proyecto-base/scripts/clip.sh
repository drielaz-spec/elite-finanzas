#!/usr/bin/env bash
# Uso (desde la carpeta del proyecto): bash scripts/clip.sh <Escena> <cuadroInicial> <cuadroFinal> <salida.mp4> [escala]
# Renderiza cuadro por cuadro (más rápido y estable que «npx remotion render» con este motor) y une con ffmpeg.
# Escala 1 = 1080x1920. Para revisar rápido usa 0.5.
set -euo pipefail
cd "$(dirname "$0")/.."
COMP=${1:?Falta la escena, ej. Ejemplo}; A=${2:?Falta el cuadro inicial}; B=${3:?Falta el cuadro final}; OUT=${4:?Falta el archivo de salida}; SC=${5:-1}
D="out/_cuadros_$COMP"; rm -rf "$D"; mkdir -p "$D" "$(dirname "$OUT")"
F=$(seq -s, "$A" "$B" | sed 's/,$//')
node scripts/stills.mjs "$COMP" "$D/f_" "$F" "$SC" | grep -c '^still' >/dev/null
ffmpeg -loglevel error -y -framerate 30 -start_number "$A" -i "$D/f_%d.jpg" -c:v libx264 -crf 17 -pix_fmt yuv420p "$OUT"
rm -rf "$D"
echo "listo: $OUT"
