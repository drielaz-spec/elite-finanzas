#!/usr/bin/env bash
# audio_split.sh — Recorta UN audio de voz real en N chunks (scene-01.mp3 … scene-NN.mp3)
# usando ffmpeg silencedetect. Si no encuentra suficientes pausas, hace split equitativo.
#
# Uso:
#   bash audio_split.sh <audio_in> <out_dir> <N_scenes>
#
# Defaults:
#   silencedetect: noise=-30dB, duration=0.3s
#   hard cap por chunk: 8s (Omnia limit). Si alguno supera, avisa.

set -euo pipefail

AUDIO_IN="${1:?Falta audio_in}"
OUT_DIR="${2:?Falta out_dir}"
N="${3:?Falta N_scenes}"

if ! [[ "$N" =~ ^[0-9]+$ ]] || [ "$N" -lt 1 ]; then
  echo "ERROR: N_scenes debe ser entero ≥ 1" >&2
  exit 2
fi

if [ ! -f "$AUDIO_IN" ]; then
  echo "ERROR: no existe $AUDIO_IN" >&2
  exit 2
fi

mkdir -p "$OUT_DIR"

# Normalizar a mp3 mono 44.1kHz por consistencia
NORM="$OUT_DIR/.voz-norm.mp3"
ffmpeg -y -i "$AUDIO_IN" -ar 44100 -ac 1 -b:a 128k "$NORM" 2>/dev/null

DUR=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$NORM")
echo "→ Audio normalizado: ${DUR}s · target: $N escenas"

# Caso trivial: 1 escena = el audio entero
if [ "$N" -eq 1 ]; then
  cp "$NORM" "$OUT_DIR/scene-01.mp3"
  echo "✓ 1 escena → scene-01.mp3"
  rm -f "$NORM"
  exit 0
fi

# Detectar silencios
SILENCE_LOG="$OUT_DIR/.silences.log"
ffmpeg -i "$NORM" -af silencedetect=noise=-30dB:d=0.3 -f null - 2> "$SILENCE_LOG" || true

# Extraer mid-points de cada silencio (entre silence_start y silence_end)
# Output: una línea por silencio con "mid_seconds duration_seconds"
SILENCES=$(awk '
  /silence_start/ { s=$NF; next }
  /silence_end/   { e=$5; d=$NF; mid=(s+e)/2; print mid, d }
' "$SILENCE_LOG" | sort -k2 -n -r)

N_SILENCES=$(echo "$SILENCES" | grep -c . || true)
NEED=$((N - 1))

echo "→ Silencios detectados: $N_SILENCES · necesito: $NEED"

if [ "$N_SILENCES" -ge "$NEED" ]; then
  # Tomar los NEED silencios más largos, ordenarlos por tiempo ascendente
  CUTS=$(echo "$SILENCES" | head -n "$NEED" | awk '{print $1}' | sort -n)
  MODE="silencedetect"
else
  # Fallback: split equitativo
  CUTS=$(python3 -c "
n = $N
d = $DUR
for i in range(1, n):
    print(d * i / n)
")
  MODE="equitativo (fallback: faltaron silencios)"
fi

echo "→ Modo de split: $MODE"
echo "→ Puntos de corte (s):"
echo "$CUTS" | awk '{printf "    %.2f\n", $1}'

# Construir lista de segmentos: [0 → cut1], [cut1 → cut2], …, [cutN-1 → END]
PREV=0
i=1
MAX_DUR=0
WARN_CHUNKS=""

while IFS= read -r CUT; do
  OUT=$(printf "%s/scene-%02d.mp3" "$OUT_DIR" "$i")
  LEN=$(python3 -c "print(f'{$CUT - $PREV:.3f}')")
  ffmpeg -y -i "$NORM" -ss "$PREV" -to "$CUT" -c copy "$OUT" 2>/dev/null
  ACTUAL=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$OUT")
  printf "  ✓ scene-%02d.mp3 (%.2fs)\n" "$i" "$ACTUAL"
  if (( $(echo "$ACTUAL > 8.0" | bc -l) )); then
    WARN_CHUNKS="$WARN_CHUNKS scene-$(printf %02d $i)(${ACTUAL}s)"
  fi
  PREV=$CUT
  i=$((i + 1))
done <<< "$CUTS"

# Último segmento
OUT=$(printf "%s/scene-%02d.mp3" "$OUT_DIR" "$i")
ffmpeg -y -i "$NORM" -ss "$PREV" -c copy "$OUT" 2>/dev/null
ACTUAL=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$OUT")
printf "  ✓ scene-%02d.mp3 (%.2fs)\n" "$i" "$ACTUAL"
if (( $(echo "$ACTUAL > 8.0" | bc -l) )); then
  WARN_CHUNKS="$WARN_CHUNKS scene-$(printf %02d $i)(${ACTUAL}s)"
fi

rm -f "$NORM" "$SILENCE_LOG"

if [ -n "$WARN_CHUNKS" ]; then
  echo ""
  echo "⚠️  CHUNKS QUE SUPERAN 8s (Omnia los va a truncar):$WARN_CHUNKS"
  echo "    Recomendación: re-grabar con pausas más marcadas, o partir esas escenas en 2."
  exit 3
fi

echo ""
echo "✓ Split listo: $N chunks en $OUT_DIR/"
