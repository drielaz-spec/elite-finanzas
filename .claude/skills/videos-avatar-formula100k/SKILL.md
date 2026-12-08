---
name: videos-avatar-formula100k
description: "Convierte una idea, un guion o una referencia viral en un VIDEO HABLADO COMPLETO por un avatar AI con tu cara y tu voz REAL grabada, end-to-end. Pipeline: guion humanizado en español neutro, split en escenas, te PIDE 1 audio de voz real + 1-2 fotos, recorta el audio por escena (silencedetect), talking-head con Hedra Omnia alternando las 1-2 fotos, concat con ffmpeg, BORRADOR_RAW.mp4 + MANIFEST.md para handoff a editor-video-formula100k. Activar SIEMPRE que se diga 'haz un video con avatar AI', 'convierte esta idea en video AI', 'guion a video AI', 'video AI con mi cara hablando', 'video AI con mi voz', 'video automático con avatar', '/avatar <idea>', '/video-avatar <idea>', o cualquier variación que combine una idea/guion/referencia con producir un video con avatar AI hablando. 3 modos de input (idea suelta, guion ya escrito, referencia viral por URL). Output: FORMULA100K/VIDEOS-AVATAR/YYYY-MM-DD_<slug>/."
argument-hint: "<idea | ruta-a-guion.md | URL-de-referencia> [--escenas=N] [--aspecto=9:16|1:1|16:9] [--skip-edit]"
metadata:
  version: "4.0.0"
  replaces: "videos-avatar-formula100k@3.1.0 (Hedra+ElevenLabs+I2I)"
  depends-on: ["guionizacion-formula100k", "guionizacion-humanizada"]
  handoff-to: ["editor-video-formula100k"]
  external-apis: ["Hedra (Omnia lip-sync)"]
disable-model-invocation: false
---

# Videos Avatar — FÓRMULA 100K v4.0

Pipeline para convertir una idea/guion/referencia en un video fotorrealista con tu cara
y tu **voz real** hablando. Hedra Omnia para lip-sync, ffmpeg para split de audio y
concat. Sin TTS (probado, robótico). Sin I2I (probado, mete drift).

---

## ⚠️ MIGRACIÓN DESDE v3.1.0

Si vienes de la versión anterior, lo que cambió:

### Qué se ELIMINÓ y por qué

| Eliminado | Razón |
|---|---|
| **ElevenLabs TTS** como motor de voz | Run A/B 2026-05-21: voz real grabada en m4a >> voz clonada. El "casi natural" del clone se notaba. La voz real elimina ese gap completo. |
| **Hedra Nano Banana Pro I2I** para generar imágenes por ángulo | Cada I2I introduce micro-drift de identidad y artefactos (manos extra, ropa rara). La foto literal del usuario es 100% fiel. |
| Concepto de **ángulos por escena** | Con foto literal no hay variaciones I2I; cada escena = 1 clip. Diversidad visual = alternar entre 1-2 fotos. |
| `scripts/hedra_image.py` y `scripts/hedra_upload_anchor.py` | Deprecados — quedan en `scripts/` por si alguien necesita el modo legacy. |
| Flag `--angulos=N` y `--resolucion=Xk` | Sin sentido en el nuevo flow. |

### Qué se MANTUVO

- `scripts/hedra_client.py` + `scripts/hedra_lipsync.py` — Omnia sigue siendo el motor de lip-sync.
- `scripts/concat_clips.sh` — ffmpeg concat igual.
- `scripts/setup_check.sh` — adaptado (ElevenLabs ya no es bloqueante).
- Estructura de carpeta destino.
- Handoff a `editor-video-formula100k`.

### Qué se AGREGÓ

- `scripts/audio_split.sh` — recorta UN audio largo en N chunks vía `ffmpeg silencedetect`.
- `references/movement-prompt-v4.md` — el prompt expresivo + gaze lock canónico que pone Omnia en `--text-prompt`.
- Paso explícito de **pedir al usuario el audio y las fotos** antes de gastar créditos.

---

## ⚠️ LAS 5 LECCIONES (NO REPETIR)

### Lección 1 — Voz REAL > TTS clonado

Probado 2026-05-21 con clone ElevenLabs entrenado con sample real. El resultado fue
"casi humano" pero notoriamente menos vivo que un mp3 grabado en celular. La voz real
elimina ese gap. **Default = voz real obligatoria.** ElevenLabs queda como fallback
documentado pero no automático.

### Lección 2 — Máximo 2 fotos por video, alternadas entre escenas

Una sola foto sirve pero se siente repetitivo. 3+ fotos meten drift (cada cambio se ve
como un personaje distinto, aunque sean tomas del mismo entorno). **Sweet spot = 2 fotos**
del mismo escenario, alternándose escena a escena (A-B-A-B-A-B). Una foto puede tener
manos visibles para gestos extra de Omnia; la otra puede ser más cerrada para variedad.

### Lección 3 — Foto NO debe estar demasiado cerca al lente

Probado A/B 2026-05-21: "PRUEBA 2" (medium close) ganó vs "PRUEBA 3"
(close-up). El close-up forzado se sintió invasivo en 9:16. **Regla:** medium shot
o medium close-up, con espacio entre la cara y los bordes del frame.

### Lección 4 — Prompt expresivo + gaze lock obligatorio

Sin instrucciones explícitas Omnia anima boca pero la cara queda inexpresiva (vibe
"video corporativo"). El prompt canónico está en `references/movement-prompt-v4.md` —
copiar verbatim a TODO `--text-prompt`. Incluye gaze lock para evitar la mirada
bizca/perdida típica de Omnia con fotos a través de lentes.

### Lección 5 — Verificar que Hedra ejecutó el modelo correcto

Run 2026-05-20 con Higgsfield ruteó silenciosamente `nano_banana_pro → nano_banana_2`.
Hedra no debería hacerlo porque pasamos UUID exacto, pero el cliente verifica el
`ai_model_id` del response. Si no coincide, aborta con exit 5.

---

## DEPENDENCIAS

| Dependencia | Cómo se usa |
|---|---|
| **Hedra API** (Creator $30/mes mínimo) | Lip-sync con Omnia (15 cr/s, max 8s/clip). Config en `.env`. |
| **El audio de voz real del usuario** | Bloqueante — la skill lo pide antes de empezar. Cualquier formato (m4a, wav, mp3) — ffmpeg lo normaliza. |
| **1-2 fotos del usuario** | Bloqueantes — la skill las pide antes de empezar. Idealmente del mismo escenario con luz consistente. |
| **Skill `guionizacion-formula100k`** | Solo si el input es una IDEA sin estructura. |
| **Skill `guionizacion-humanizada`** | Para que el guion no suene a robot. |
| **`ffmpeg`** | Split de audio + concat de clips. `brew install ffmpeg` la primera vez. |
| **Python deps** | `pip3 install requests python-dotenv` |
| **ElevenLabs API** _(opcional, fallback)_ | Solo si la alumna NO puede grabar voz real ese día. Mantenido en `scripts/elevenlabs_tts.sh` pero NO es default. |

---

## PASO 0 — FIRST-RUN SETUP

```bash
bash "$SKILL_DIR/scripts/setup_check.sh"
```

Valida: `.env`, `HEDRA_API_KEY`, `ffmpeg`, `python3 + requests + python-dotenv`.
`ELEVENLABS_*` y `HEDRA_ANCHOR_ASSET_ID` ya no son bloqueantes en v4 (warn-only).

---

## INPUT — 3 MODOS (igual que v3)

| Modo | Cómo se ve | Qué hace la skill |
|---|---|---|
| **IDEA SUELTA** | Texto corto ("un reel sobre cómo encontrar tu nicho") | Llama a `guionizacion-formula100k` |
| **GUION YA ESCRITO** | Ruta a .md o texto largo estructurado | Solo lo divide en escenas |
| **REFERENCIA VIRAL** | URL de IG/TikTok/YouTube | Transcribe + reescribe en tu voz |

---

## OUTPUT — Estructura de carpeta

```
$HOME/Documents/FORMULA100K/VIDEOS-AVATAR/YYYY-MM-DD_<slug>/
├── BORRADOR_RAW.mp4         ← ⭐ video final concatenado, talking-head sin overlays
├── GUION.md                 ← guion humanizado completo
├── MANIFEST.md              ← para handoff a editor-video-formula100k
├── voz-original.mp3         ← audio del usuario normalizado a mp3 (full)
├── fotos/
│   ├── foto-A.<ext>         ← copia local de la foto principal del usuario
│   └── foto-B.<ext>         ← (opcional) segunda foto
├── audios/
│   └── scene-NN.mp3         ← chunks split del audio original
├── clips/
│   └── scene-NN.mp4         ← talking-head Hedra Omnia
└── concat-list.txt          ← input para ffmpeg
```

---

## PIPELINE — 9 PASOS

### Paso 1 — Setup check

No avanzar hasta que `setup_check.sh` devuelva OK.

### Paso 2 — Detectar modo de input y normalizar a `GUION.md`

Como en v3: IDEA → `guionizacion-formula100k`; GUION → parsing; REFERENCIA → transcribe+reescribe.
Todos terminan en `GUION.md` humanizado en español neutro.

### Paso 3 — Dividir en ESCENAS

- Una escena = unidad narrativa con cambio de **concepto**.
- Duración objetivo: **5-8 segundos** por escena (Omnia tope 8s).
- ~2.5 palabras/segundo en español neutro → 8s ≈ 20 palabras.
- Default: **5-8 escenas** (35-55s total).
- Si una escena supera 8s, partir en 2 escenas.

Mostrar al usuario el GUION.md propuesto antes de pedir audio/fotos. Una sola
confirmación cubre el guion completo.

### Paso 4 — PEDIR voz + fotos al usuario (BLOQUEANTE)

⚠️ **Este paso NO se salta.** No gastar créditos sin tener los assets.

Mostrar al usuario, en un único `AskUserQuestion` o mensaje, lo siguiente:

> **Necesito 2 cosas antes de generar el video:**
>
> 1. **Audio:** graba la voz leyendo el guion completo de corrido. Pausa
>    natural (~0.5s) entre escenas — eso ayuda al split automático. Cualquier
>    formato (m4a/wav/mp3). Mándame la ruta absoluta del archivo.
>
> 2. **Fotos:** 1 o 2 fotos del mismo escenario, en medium shot (NO close-up
>    al lente). Si mandas 2, se van a alternar A-B-A-B entre escenas para dar
>    variedad. Mándame la(s) ruta(s) absoluta(s).

Si el usuario manda solo 1 foto: usar esa en todas las escenas. Si manda 2: alternar.
Si manda 3+: pedirle que elija solo 2 (regla rígida).

Copiar los archivos a `$DEST/fotos/` y `$DEST/voz-original.mp3` (convirtiendo a mp3 si hace falta).

### Paso 5 — Recortar el audio en N chunks

```bash
bash "$SKILL_DIR/scripts/audio_split.sh" \
  "$DEST/voz-original.mp3" \
  "$DEST/audios" \
  N
```

El script usa `ffmpeg silencedetect` (umbral -30dB, mínimo 0.3s) para encontrar pausas
naturales. Pica las N-1 pausas más prominentes y genera `scene-01.mp3 … scene-NN.mp3`.

Si detecta menos de N-1 pausas válidas, hace split por duración equitativa y avisa.

Verificar después: ningún chunk supera 8s (Omnia hard cap). Si alguno sí, mostrar
error y pedir re-grabar la escena correspondiente con más pausa.

### Paso 6 — Asignar foto a cada escena

- 1 foto → todas las escenas usan esa.
- 2 fotos → alternar A-B-A-B-A-B según índice de escena (impar=A, par=B).

Guardar el mapeo en una variable de bash (no requiere YAML/JSON).

### Paso 7 — Generar talking-head clips (Hedra Omnia)

Por cada escena:

```bash
python3 "$SKILL_DIR/scripts/hedra_lipsync.py" \
  --image "$DEST/fotos/foto-X.png" \
  --audio "$DEST/audios/scene-NN.mp3" \
  --output "$DEST/clips/scene-NN.mp4" \
  --aspect 9:16 \
  --resolution 720p \
  --text-prompt "$(cat $SKILL_DIR/references/movement-prompt-v4.md)"
```

El prompt expresivo + gaze lock está en `references/movement-prompt-v4.md` y se copia
verbatim. NO inventar variaciones — el prompt canónico fue validado A/B.

Ejecutar las N llamadas en paralelo. Hedra Creator rate-limita ~10 req/min;
si pasa, el cliente reintenta con backoff.

**Pricing Omnia:** 15 créditos/segundo @ 720p. Un reel de 40s ≈ 600 créditos ≈ $3.

### Paso 8 — Concatenar con ffmpeg

```bash
bash "$SKILL_DIR/scripts/concat_clips.sh" \
  "$DEST/concat-list.txt" \
  "$DEST/BORRADOR_RAW.mp4"
```

### Paso 9 — Generar MANIFEST.md + abrir Finder + handoff

Manifest keyword-based con header sugerido + énfasis (extraídos de **negritas** del guion).

Después:
1. `open "$DEST"`.
2. Tabla resumen: N escenas, foto asignada, duración, status.
3. Costo total en créditos Hedra.
4. Siguiente paso: `/editor-video-formula100k $DEST/BORRADOR_RAW.mp4` (omitir si `--skip-edit`).

---

## REGLAS OBLIGATORIAS (v4)

1. **Voz real obligatoria.** TTS solo si el usuario pide explícito el fallback.
2. **Máximo 2 fotos** por video. Si el usuario manda más, pedirle que elija 2.
3. **Foto en medium / medium close-up.** Nada de close-up forzado al lente.
4. **Prompt canónico verbatim** desde `references/movement-prompt-v4.md`. No inventar.
5. **Gaze lock incluido** en el prompt (ya viene en el canónico).
6. **Pausas en la grabación** (~0.5s entre escenas) — recomendárselas al usuario en el Paso 4.
7. **Cada chunk de audio ≤ 8s** (Omnia hard cap). Si no, re-grabar.
8. **Español neutro** en TODO texto narrado (afecta el guion que la alumna lee).
9. **NO usar bancos de stock** para nada.
10. **`.env` con `chmod 600`**, nunca hardcodear keys.
11. **NO subir a redes automáticamente** — la alumna sube manual.
12. **CTAs validados** en la última escena (palabra 1-2 sílabas, priming triple, vacío de información).

---

## ARGUMENTOS OPCIONALES

| Flag | Default | Función |
|---|---|---|
| `--escenas=N` | auto (5-8) | Forzar número de escenas |
| `--aspecto=9:16\|1:1\|16:9` | `9:16` | Aspect ratio del output |
| `--skip-edit` | false | No sugiere handoff a `editor-video-formula100k` |
| `--solo=scene-N` | todos | Regenerar solo cierta escena (asume mismo $DEST) |
| `--tts-fallback` | false | Usa ElevenLabs en lugar de pedir voz real (sólo emergencia) |

---

## EJEMPLOS DE INVOCACIÓN

```
/videos-avatar-formula100k "un reel sobre por qué no estás creciendo en Instagram"
```
→ IDEA. Desarrolla guion 40-50s, 6 escenas, te pide audio + 1-2 fotos.

```
/videos-avatar-formula100k ~/Documents/FORMULA100K/GUIONES/mi_guion.md
```
→ GUION. Splitea + te pide audio + fotos.

```
/videos-avatar-formula100k https://www.tiktok.com/@usuario/video/123 --escenas=5
```
→ REFERENCIA. Transcribe + reescribe en tu voz + te pide audio + fotos.

```
/videos-avatar-formula100k --solo=scene-3
```
→ Asume run reciente en `$DEST`. Regenera solo esa escena (mismos assets ya en carpeta).

---

## ERRORES Y FALLBACKS

| Error | Acción |
|---|---|
| Usuario no manda audio | Esperar. NO continuar sin él. Si insiste en saltarlo, ofrecer `--tts-fallback`. |
| Usuario manda 3+ fotos | Pedirle que elija 2. NO usar las 3. |
| Chunk de audio > 8s | Mostrar cuál escena, sugerir re-grabar con más pausa. |
| `silencedetect` no encuentra pausas suficientes | Fallback a split equitativo + warn. |
| `.env` no existe | Cargar `.env.example`, walk-through del setup. NO continuar. |
| `HEDRA_API_KEY` inválida (401) | Regenerar en https://www.hedra.com/app/api |
| Hedra rate limit (429) | Cliente espera + backoff automático. |
| Hedra `402 Insufficient Credits` | Top-up en https://www.hedra.com/app/billing |
| Lip-sync con boca rígida | Verificar que `--text-prompt` cargó bien el archivo canónico. |
| Mirada drift / bizca | Verificar gaze lock en el prompt. Cambiar la foto por una con ojos más directos al lente. |
| Carpeta destino ya existe | Pedir confirmación; si no, agregar sufijo `_v2`. |

---

## NO HACER (v4)

- NO generar imágenes I2I por escena (eliminado).
- NO usar más de 2 fotos por video.
- NO usar close-ups invasivos al lente.
- NO usar TTS (ElevenLabs/Hedra) salvo `--tts-fallback` explícito.
- NO inventar variaciones del prompt expresivo — usar el canónico verbatim.
- NO mezclar escenarios diferentes en las 2 fotos (rompe la coherencia visual).
- NO usar argentinismos (vos, tenés, copiá, acá, plata, dale, che).
- NO subir a IG/TikTok/YouTube (la alumna sube manual).
- NO hardcodear API keys.
- NO usar imágenes de bancos de stock.

---

## HANDOFF A `editor-video-formula100k`

```
/editor-video-formula100k <ruta-al-BORRADOR_RAW.mp4>
```

El editor toma `BORRADOR_RAW.mp4` + `MANIFEST.md` y produce `BORRADOR_AUTO.mp4` con la
estética FÓRMULA 100K (header grande, caja blanca de énfasis, overlays, B-roll).

Si la alumna prefiere CapCut o no quiere el editor: pasa `--skip-edit`.
