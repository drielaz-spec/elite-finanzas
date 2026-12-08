#!/usr/bin/env bash
# elevenlabs_tts.sh — Genera un MP3 con tu voz clonada en ElevenLabs.
#
# Uso:
#   bash elevenlabs_tts.sh <output.mp3> <texto a narrar>
#
# Lee config de: $SKILL_DIR/.env
# Variables esperadas:
#   ELEVENLABS_API_KEY
#   ELEVENLABS_VOICE_ID
#   ELEVENLABS_MODEL_ID         (default: eleven_multilingual_v2)
#   ELEVENLABS_STABILITY        (default: 0.40)
#   ELEVENLABS_SIMILARITY_BOOST (default: 0.85)
#   ELEVENLABS_STYLE            (default: 0.50)
#   ELEVENLABS_USE_SPEAKER_BOOST(default: true)
#
# Requiere: curl, jq
#
# Exit codes: 0 ok · 2 config · 3 deps · 4 api · 5 args

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$SKILL_DIR/.env"

if [[ $# -lt 2 ]]; then
  echo "ERROR: uso: elevenlabs_tts.sh <output.mp3> <texto>" >&2
  exit 5
fi
OUTPUT="$1"; shift
TEXT="$*"
[[ -z "$TEXT" ]] && { echo "ERROR: texto vacío." >&2; exit 5; }

for cmd in curl jq; do
  command -v "$cmd" &>/dev/null || { echo "ERROR: instala $cmd (brew install $cmd)" >&2; exit 3; }
done

[[ ! -f "$ENV_FILE" ]] && { echo "ERROR: $ENV_FILE no existe." >&2; exit 2; }
set -a; source "$ENV_FILE" 2>/dev/null || true; set +a

API_KEY="${ELEVENLABS_API_KEY:-}"
VOICE_ID="${ELEVENLABS_VOICE_ID:-}"
MODEL_ID="${ELEVENLABS_MODEL_ID:-eleven_multilingual_v2}"
STABILITY="${ELEVENLABS_STABILITY:-0.40}"
SIMILARITY="${ELEVENLABS_SIMILARITY_BOOST:-0.85}"
STYLE="${ELEVENLABS_STYLE:-0.50}"
SPEAKER_BOOST="${ELEVENLABS_USE_SPEAKER_BOOST:-true}"

[[ -z "$API_KEY" || "$API_KEY" == "sk_xxx"* ]] && { echo "ERROR: ELEVENLABS_API_KEY vacía en $ENV_FILE" >&2; exit 2; }
[[ -z "$VOICE_ID" || "$VOICE_ID" == "xxx"* ]] && { echo "ERROR: ELEVENLABS_VOICE_ID vacío en $ENV_FILE" >&2; exit 2; }

PAYLOAD="$(jq -n \
  --arg text "$TEXT" --arg model "$MODEL_ID" \
  --argjson stab "$STABILITY" --argjson sim "$SIMILARITY" \
  --argjson sty "$STYLE" --argjson sb "$SPEAKER_BOOST" \
  '{text: $text, model_id: $model,
    voice_settings: {stability: $stab, similarity_boost: $sim, style: $sty, use_speaker_boost: $sb}}')"

mkdir -p "$(dirname "$OUTPUT")"
HTTP_CODE="$(curl -sS -o "$OUTPUT" -w "%{http_code}" \
  -X POST "https://api.elevenlabs.io/v1/text-to-speech/${VOICE_ID}" \
  -H "xi-api-key: ${API_KEY}" -H "Content-Type: application/json" -H "Accept: audio/mpeg" \
  -d "$PAYLOAD")"

if [[ "$HTTP_CODE" != "200" ]]; then
  echo "ERROR: ElevenLabs HTTP $HTTP_CODE" >&2
  [[ -s "$OUTPUT" ]] && { cat "$OUTPUT" >&2; rm -f "$OUTPUT"; }
  exit 4
fi
[[ ! -s "$OUTPUT" ]] && { echo "ERROR: MP3 vacío." >&2; exit 4; }

SIZE_KB=$(( $(stat -f%z "$OUTPUT" 2>/dev/null || stat -c%s "$OUTPUT") / 1024 ))
echo "✓ Generado: $OUTPUT (${SIZE_KB} KB)"
