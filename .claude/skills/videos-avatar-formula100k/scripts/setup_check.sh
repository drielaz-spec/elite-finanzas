#!/usr/bin/env bash
# setup_check.sh — Valida que todo está listo para correr videos-avatar-formula100k (v3.1).
#
# Stack: Hedra (imagen + lip-sync) · ElevenLabs (voz)
#
# Exit codes:
#   0 → todo OK
#   1 → falta .env
#   2 → HEDRA_API_KEY no configurada o inválida
#   3 → falta FACE_ANCHOR (o el archivo no existe)
#   4 → falta HEDRA_ANCHOR_ASSET_ID (correr hedra_upload_anchor.py)
#   5 → ELEVENLABS_API_KEY / VOICE_ID faltantes
#   6 → ffmpeg no instalado
#   7 → python deps faltantes
#   8 → jq no instalado

set -uo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="$SKILL_DIR/.env"

green()  { printf '\033[32m%s\033[0m\n' "$*"; }
red()    { printf '\033[31m%s\033[0m\n' "$*"; }
yellow() { printf '\033[33m%s\033[0m\n' "$*"; }

echo "→ Setup check para videos-avatar-formula100k (Hedra imagen+lipsync · ElevenLabs voz)"
echo "   Skill dir: $SKILL_DIR"
echo ""

# ─── 1. .env existe ────────────────────────────────────────────────────────
if [[ ! -f "$ENV_FILE" ]]; then
  red "✗ Falta $ENV_FILE"
  yellow "  Solución: cp .env.example .env && edítalo"
  exit 1
fi
green "✓ .env existe"

set -a; source "$ENV_FILE" 2>/dev/null || true; set +a

# ─── 2. HEDRA_API_KEY configurada y válida ─────────────────────────────────
if [[ -z "${HEDRA_API_KEY:-}" ]]; then
  red "✗ HEDRA_API_KEY vacía en $ENV_FILE"
  yellow "  Genérala en https://www.hedra.com/app/api"
  exit 2
fi
CREDS_JSON=$(/usr/bin/curl -sS -w "\n%{http_code}" "https://api.hedra.com/web-app/public/billing/credits" -H "x-api-key: $HEDRA_API_KEY" 2>/dev/null)
CREDS_BODY=$(echo "$CREDS_JSON" | sed '$d')
CREDS_CODE=$(echo "$CREDS_JSON" | tail -1)
if [[ "$CREDS_CODE" != "200" ]]; then
  red "✗ HEDRA_API_KEY inválida (HTTP $CREDS_CODE)"
  yellow "  Regenera la key en https://www.hedra.com/app/api"
  exit 2
fi
REMAINING=$(echo "$CREDS_BODY" | python3 -c "import sys,json; print(json.load(sys.stdin).get('remaining', '?'))" 2>/dev/null || echo "?")
green "✓ HEDRA_API_KEY OK · créditos restantes: $REMAINING"

# ─── 3. FACE_ANCHOR existe en disco ─────────────────────────────────
if [[ -z "${FACE_ANCHOR:-}" ]]; then
  red "✗ FACE_ANCHOR no configurada"
  exit 3
fi
if [[ ! -f "$FACE_ANCHOR" ]]; then
  red "✗ La foto-anchor no existe: $FACE_ANCHOR"
  exit 3
fi
green "✓ FACE_ANCHOR: $(basename "$FACE_ANCHOR")"

# ─── 4. HEDRA_ANCHOR_ASSET_ID poblado ──────────────────────────────────────
if [[ -z "${HEDRA_ANCHOR_ASSET_ID:-}" ]]; then
  red "✗ HEDRA_ANCHOR_ASSET_ID vacío"
  yellow "  Correr UNA vez:"
  yellow "    python3 \"$SKILL_DIR/scripts/hedra_upload_anchor.py\" --image \"\$FACE_ANCHOR\" --write-env"
  exit 4
fi
green "✓ HEDRA_ANCHOR_ASSET_ID: ${HEDRA_ANCHOR_ASSET_ID:0:8}…"

# ─── 5. ElevenLabs configurado ─────────────────────────────────────────────
if [[ -z "${ELEVENLABS_API_KEY:-}" ]] || [[ "$ELEVENLABS_API_KEY" == sk_xxx* ]]; then
  red "✗ ELEVENLABS_API_KEY vacía o placeholder"
  yellow "  Ver references/elevenlabs-setup.md"
  exit 5
fi
if [[ -z "${ELEVENLABS_VOICE_ID:-}" ]] || [[ "$ELEVENLABS_VOICE_ID" == xxx* ]]; then
  red "✗ ELEVENLABS_VOICE_ID vacío"
  exit 5
fi
green "✓ ElevenLabs OK (voice_id: ${ELEVENLABS_VOICE_ID:0:8}…)"

# ─── 6. ffmpeg ─────────────────────────────────────────────────────────────
if ! command -v ffmpeg &>/dev/null; then
  red "✗ ffmpeg no instalado"
  yellow "  Solución macOS: brew install ffmpeg"
  exit 6
fi
FFMPEG_VERSION=$(ffmpeg -version 2>&1 | head -1 | awk '{print $3}')
green "✓ ffmpeg $FFMPEG_VERSION"

# ─── 7. jq (para elevenlabs_tts.sh) ────────────────────────────────────────
if ! command -v jq &>/dev/null; then
  red "✗ jq no instalado (requerido por elevenlabs_tts.sh)"
  yellow "  Solución: brew install jq"
  exit 8
fi
green "✓ jq $(jq --version | sed 's/jq-//')"

# ─── 8. python3 + deps ─────────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
  red "✗ python3 no instalado"
  exit 7
fi
PY_VERSION=$(python3 --version | awk '{print $2}')
if ! python3 -c "import requests, dotenv" 2>/dev/null; then
  red "✗ Faltan deps de Python (requests, python-dotenv)"
  yellow "  Solución: pip3 install requests python-dotenv"
  exit 7
fi
green "✓ python3 $PY_VERSION + requests + python-dotenv"

echo ""
green "═══════════════════════════════════════════════"
green "  Todo listo. Puedes correr videos-avatar-formula100k."
green "═══════════════════════════════════════════════"
exit 0
