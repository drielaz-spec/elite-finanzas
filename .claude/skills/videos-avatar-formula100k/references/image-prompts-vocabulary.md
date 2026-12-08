# Image Prompts — Vocabulario obligatorio para Nano Banana Pro I2I (Hedra)

Este archivo define el vocabulario y las plantillas que la skill USA para los image prompts.
NO improvisar — usar SIEMPRE las plantillas de aquí.

Sin este vocabulario:
- La identidad se deriva (la cara cambia entre ángulos del mismo reel).
- El estilo se rompe (ropa/pelo/maquillaje distintos en escenas consecutivas).
- Los gestos quedan rígidos o poco naturales para lip-sync downstream.

⚠️ **Cambio vs v2 (mayo 2026):**
- Ya NO se pasan 3 selfies como `medias[]`. Se pasa UNA foto-anchor única vía
  `reference_image_ids: [HEDRA_ANCHOR_ASSET_ID]`. Eso lo maneja `hedra_image.py`.
- Ya NO hay `style_anchor` con wardrobe_oscuro/luminoso. Es UN look fijo para todo el run.

---

## ESTRUCTURA SANDWICH OBLIGATORIA — 4 bloques por prompt

Cada prompt que va a `hedra_image.py --prompt` se construye así, en orden:

```
[BLOQUE 1 — IDENTITY EMPHASIS PREFIX]
+
[BLOQUE 2 — STYLE LOCK del run]
+
[BLOQUE 3 — DESCRIPCIÓN DEL ÁNGULO ESPECÍFICO]
+
[BLOQUE 4 — IDENTITY EMPHASIS CLOSING]
```

El anchor ya está adjuntado en `reference_image_ids`, pero el sandwich textual refuerza
la identidad y previene drift estilístico.

---

## BLOQUE 1 — IDENTITY EMPHASIS PREFIX

Plantilla FIJA (no cambiar):

```
IMPORTANT: The woman in the generated image MUST look exactly like the woman in the
reference photo provided — same face, same features, same skin tone, same eyes, same
long straight dark chestnut brown hair (NO waves, NO curls — hair is completely smooth
and straight). Reproduce her face faithfully from the reference photo, pixel by pixel:
same eye shape, same nose, same lip line, same jawline.
```

> **Para alumnas con otro pelo:** reemplazar el segmento
> `long straight dark chestnut brown hair (NO waves, NO curls — hair is completely smooth
> and straight)` por la descripción correcta.

> **Para hombres:** reemplazar `woman` por `man`, ajustar pelo.

---

## BLOQUE 2 — STYLE LOCK del run (UN solo look)

Se decide UNA vez al inicio del run y se inyecta IDÉNTICO en todos los prompts.

```
STYLE LOCK (must match the other clips in this series, identical wardrobe and setting):
<wardrobe>. <hair_style>. <makeup>. Setting: <escenario>. <iluminacion>. <color_grading>.
<lens>. Consistent visual identity across the series — same outfit, same scene, same
lighting in every clip.
```

### Presets de wardrobe por tipo de video

| Tipo de video | wardrobe |
|---|---|
| Educativo casual (default) | "soft cream knit sweater, minimal jewelry" |
| Educativo profesional | "fresh cream blazer over simple cream top, minimal jewelry" |
| Venta / autoridad | "tailored white button-up shirt, gold thin chain" |
| Motivacional / vibras | "oversized beige sweatshirt, no jewelry" |
| Lifestyle / casual day | "cream cotton t-shirt and beige slim jeans, casual" |

**Importante:** elegir UNO solo para todo el run. No cambiar entre escenas.

### Presets de color grading

| Tipo de escena | color_grading |
|---|---|
| Escenas oscuras (golden hour, cocina nocturna) | "cinematic A24 aesthetic, slightly desaturated warm-cool tones, soft film grain" |
| Escenas luminosas (día, oficina con ventana) | "bright cinematic editorial, soft even daylight, no harsh shadows" |
| Escenas neutras (estudio crema, lifestyle) | "natural editorial photography, balanced warm tones, soft skin texture" |

### Lens fijo (no cambiar)

```
prime lenses (35-85mm equivalent), f/2.0-f/2.8, shallow depth of field
```

---

## BLOQUE 3 — DESCRIPCIÓN DEL ÁNGULO (lo único que rota)

Esta es la única parte que cambia entre ángulos del mismo run:

```
<framing>, <pose>, <gesto>. <camera_implicit si aplica>.
```

⚠️ NO escribir escenario ni iluminación aquí — eso ya está en el STYLE LOCK del run.

### Vocabulario de framing

| Framing | Descripción inglesa |
|---|---|
| `extreme-close-up` | "extreme close-up of her face from chin to forehead, almost intimate framing" |
| `close-up` | "close-up of her face and upper chest, shoulders visible" |
| `medium-close-up` | "medium close-up framing from waist up" |
| `medium` | "medium shot from hips up, hands visible in frame" |
| `medium-wide` | "medium-wide shot showing her standing or sitting, full upper body and some surroundings" |

⚠️ Evitar `wide`, `over-the-shoulder` y `profile` — sacan la cara del primer plano y
debilitan el lip-sync de Omnia downstream.

### Vocabulario de pose

| Pose | Descripción inglesa |
|---|---|
| `sentada` | "sitting comfortably, slight forward lean" |
| `de-pie` | "standing tall, relaxed posture" |
| `apoyada` | "leaning casually against a counter / windowsill" |
| `cruzada` | "arms loosely crossed, weight on one leg" |

### Vocabulario de gesto

| Gesto | Descripción inglesa |
|---|---|
| `manos-abiertas` | "both hands open and slightly raised, expressive" |
| `señala` | "right hand pointing slightly off-camera, as if making a point" |
| `toca-pelo` | "left hand gently touching her hair behind the ear" |
| `mira-al-lado` | "looking slightly off-camera to the right, contemplative" |
| `sonrie` | "warm genuine smile, eyes slightly crinkled" |
| `pensativa` | "hand resting near chin, thoughtful expression" |
| `sostiene-prop` | "holding a phone / coffee cup / notebook casually in one hand" |

### Vocabulario de escenario (UNO solo para todo el run)

⚠️ Recordatorio Lección 1: este escenario se fija en el STYLE LOCK y NO cambia entre
escenas. Lo listamos como referencia para elegir el del run.

| Escenario | Descripción inglesa |
|---|---|
| `estudio-crema` | "soft minimalist studio with cream walls and a single warm pendant lamp, no clutter" |
| `oficina-cálida` | "cozy home office with wooden desk, beige curtains, plants, warm tones" |
| `cocina-blanca` | "bright modern kitchen with white tiles, marble counter, morning light from a side window" |
| `dormitorio-suave` | "cozy bedroom with linen bedding, soft natural light, no clutter" |

### Vocabulario de iluminación (también del STYLE LOCK)

| Iluminación | Descripción inglesa |
|---|---|
| `golden-hour` | "warm golden hour light streaming from a side window, long shadows" |
| `softbox-frontal` | "soft frontal lighting, even and flattering, no harsh shadows" |
| `natural-ventana` | "natural daylight from a large window, soft and diffused" |
| `cinematic-side-light` | "single soft side light, cinematic, slight rim light on the hair" |

### Camera-implicit (para sugerir movimiento)

| Camera implicit | Descripción inglesa |
|---|---|
| `static` | (default — no se escribe nada) |
| `subtle push-in` | "composition feels like a slow camera push-in, slightly tight framing" |
| `low-angle` | "shot from a slightly low angle looking up at her" |
| `high-angle` | "shot from a slightly high angle looking down at her" |

---

## BLOQUE 4 — IDENTITY EMPHASIS CLOSING

Plantilla FIJA (no cambiar):

```
Her face MUST be a faithful match to the reference photo. Same outfit, same setting,
same lighting as the rest of the series.
```

(Reemplazar `Her` por `His` para hombres.)

---

## EJEMPLO COMPLETO — un ángulo armado

Ejemplo: run en cocina-blanca con luz natural, ángulo 1 (medium + sentada +
manos-abiertas):

```
IMPORTANT: The woman in the generated image MUST look exactly like the woman in the
reference photo provided — same face, same features, same skin tone, same eyes, same
long straight dark chestnut brown hair (NO waves, NO curls — hair is completely smooth
and straight). Reproduce her face faithfully from the reference photo, pixel by pixel:
same eye shape, same nose, same lip line, same jawline.

STYLE LOCK (must match the other clips in this series, identical wardrobe and setting):
soft cream knit sweater, minimal jewelry. Long straight dark chestnut hair center-parted.
Natural minimal makeup. Setting: bright modern kitchen with white tiles, marble counter,
morning light from a side window. Natural daylight from a large window, soft and
diffused. Natural editorial photography, balanced warm tones, soft skin texture. Prime
lenses (35-85mm equivalent), f/2.0-f/2.8, shallow depth of field. Consistent visual
identity across the series — same outfit, same scene, same lighting in every clip.

Medium shot from hips up, hands visible in frame. Sitting comfortably with slight
forward lean. Both hands open and slightly raised, expressive.

Her face MUST be a faithful match to the reference photo. Same outfit, same setting,
same lighting as the rest of the series.
```

---

## TIPS DE DEPURACIÓN

Si una imagen sale mal, revisa en este orden:

1. **¿Identidad mala?** → Verifica que `HEDRA_ANCHOR_ASSET_ID` en `.env` apunta a la
   foto correcta (`GET /assets/{id}` o reupload). Bumpear a `--resolution 2k`. Si
   persiste, mejorar la foto-anchor (frontal, ojos a cámara, luz pareja, sin lentes).
2. **¿Estilo inconsistente entre escenas?** → El STYLE LOCK no se inyectó idéntico.
   Re-armar todos los prompts del run con EL MISMO bloque 2 verbatim.
3. **¿Pose rígida / no natural?** → Cambiar gesto a una combinación validada.
4. **¿Ojos cerrados o mirada extraña?** → El gesto `pensativa` o `mira-al-lado` puede
   inducir eso. Cambiar a `manos-abiertas` con `sonrie`.
5. **¿Hedra devuelve exit code 5 (fallback)?** → El UUID de Nano Banana Pro cambió o
   tu plan no lo incluye. Correr `GET /models` con tu key y actualizar
   `NANO_BANANA_PRO_I2I_MODEL_ID` en `hedra_client.py`.
