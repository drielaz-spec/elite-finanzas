# Hedra — Setup completo (Hedra-only pipeline)

Esta skill corre la parte visual del pipeline dentro de Hedra: imágenes con Nano
Banana Pro y lip-sync con **Hedra Omnia** (default). La voz vive en ElevenLabs
porque el clone de Hedra sonó robótico (ver `elevenlabs-setup.md`).

Character-3 sigue disponible como modo legacy de lip-sync (`--model character3`)
para clips >8s o cuando quieras ahorrar créditos.

---

## 1. Crear cuenta + plan

1. Ir a **https://www.hedra.com/** y registrarse.
2. Elegir plan **Creator $30/mes** (mínimo para clonación de voz ILIMITADA).
   - Basic $15/mes tacha la clonación → no sirve para este flujo.
   - Creator: 154 generaciones Omnia/mes + 7h ElevenLabs (a través de Hedra) + voz clonada ilimitada.

## 2. Generar API key

1. Login → https://www.hedra.com/app/api
2. "Generate New API Key" → nombre `formula100k-skill`.
3. **Copiar inmediatamente** (no se vuelve a mostrar).

## 3. Llenar `.env` (campos manuales)

```bash
cp .env.example .env
chmod 600 .env
```

Editar `.env` con tu editor favorito:

```bash
HEDRA_API_KEY=<la_key_que_copiaste>
FACE_ANCHOR=/ruta/absoluta/foto-anchor.jpg
SELFIES_FOLDER="/ruta/a/tu/carpeta/selfies"   # opcional, otras skills lo usan
```

## 4. Subir anchor + clonar voz (1 vez por vida)

```bash
cd ~/.claude/skills/videos-avatar-formula100k

# Subir tu foto-anchor → llena HEDRA_ANCHOR_ASSET_ID en .env
python3 scripts/hedra_upload_anchor.py \
  --image "$FACE_ANCHOR" \
  --write-env

```

> **Voz NO se hace en Hedra.** Probamos el clone manual en la UI de Hedra el
> 2026-05-21 con sample real de 86s y sonó robótico. La voz vive en ElevenLabs API
> directa — ver `references/elevenlabs-setup.md`.

Después de ambos comandos, tu `.env` tendrá los 4 valores listos:

```
HEDRA_API_KEY=...
FACE_ANCHOR=/...
HEDRA_ANCHOR_ASSET_ID=...   # ← llenado solo
HEDRA_VOICE_ID=...           # ← llenado solo
```

## 5. Validar

```bash
bash scripts/setup_check.sh
```

Debe salir 7 ✓ verdes y "Todo listo".

---

## Cómo Hedra cobra

- **Nano Banana Pro I2I:** 15 créditos por imagen generada.
- **Hedra Omnia (lip-sync, default):** 15 créditos/segundo a 720p · ×0.5 a 540p · ×1.4 a 1080p · max 8s/clip.
- **Character-3 (lip-sync, legacy `--model character3`):** 6 créditos/segundo · max 20s/clip.

Video típico con Omnia (6 escenas × 2 ángulos × 5s = 60s @720p):
| Asset | Cantidad | Créditos |
|---|---|---|
| Imágenes Nano Banana Pro I2I | 12 | 180 |
| Lip-sync Omnia 720p | 60s × 15 cr | 900 |
| **Total Hedra** | | **~1,080 créditos ≈ $6 dentro del plan Creator** |

(Voz va por ElevenLabs aparte, no consume créditos Hedra.)

Plan Creator $30/mes = 5,400 créditos ≈ 5 videos típicos con Omnia, o 12 con Character-3.

---

## Anti-fallback: por qué Hedra es seguro

A diferencia de Higgsfield (que en mayo 2026 ruteaba silenciosamente
`nano_banana_pro → nano_banana_2`), en Hedra pasas el UUID exacto del modelo
en `ai_model_id`. Si el UUID está vigente, Hedra ejecuta ESE modelo. Si no, te
devuelve error explícito 400.

El script `hedra_image.py` además verifica que el `ai_model_id` del response
coincida con el solicitado y aborta con exit code 5 si no.

---

## Errores comunes

| Error | Solución |
|---|---|
| `401 Unauthorized` | Regenerar key en https://www.hedra.com/app/api |
| `402 Insufficient Credits` | Top-up en https://www.hedra.com/app/billing o subir de plan |
| `429 Too Many Requests` | Esperar 60s. Plan Creator tiene rate más bajo que Pro. |
| `400 invalid audio` | Audio corrupto o muy corto. Re-clonar con sample limpio 30-60s. |
| `400 invalid image` | Anchor en formato raro. Usar JPG/PNG estándar 9:16 o cuadrado. |
| Lip-sync boca rígida | El `--text-prompt` está vacío. Pasar descripción de la acción. |
| FALLBACK DETECTADO (exit 5) | El modelo solicitado se reemplazó por uno distinto. Re-checkar el UUID en `hedra_client.py`. |

---

## Rotar la API key

1. Generar nueva en https://www.hedra.com/app/api
2. Editar `.env`, reemplazar `HEDRA_API_KEY=...`
3. Eliminar la vieja del dashboard

El `HEDRA_VOICE_ID` y `HEDRA_ANCHOR_ASSET_ID` siguen siendo válidos porque
están atados al workspace, no a la key.
