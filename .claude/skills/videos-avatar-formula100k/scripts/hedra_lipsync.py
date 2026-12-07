#!/usr/bin/env python3
"""
hedra_lipsync.py — Genera un sub-clip talking-head con Hedra Omnia (default)
o Character-3 (legacy, opt-in con --model character3).

Reemplaza al viejo hedra_render.py (ahora usa hedra_client.HedraClient compartido).

Uso:
  python3 hedra_lipsync.py \
    --image /path/to/portrait.png \
    --audio /path/to/audio.mp3 \
    --output /path/to/clip.mp4 \
    --aspect 9:16 \
    --resolution 720p \
    --text-prompt "Medium shot, cozy home office, warm conversational tone"

Modelos:
  omnia       (default) — Hedra Omnia, 15 cr/s, max 8s, lip-sync state-of-the-art
  character3  (opt-in)  — Hedra Character-3, 6 cr/s, max 20s, más barato

Exit codes: 0 ok · 2 args · 3 api · 4 generación
"""

import argparse
import sys
from pathlib import Path

from hedra_client import (
    CHARACTER_3_MODEL_ID,
    HEDRA_OMNIA_MODEL_ID,
    HedraClient,
    HedraError,
    log,
    setup_logging,
)


MODEL_CHOICES = {
    "omnia": {
        "id": HEDRA_OMNIA_MODEL_ID,
        "name": "Hedra Omnia",
        "max_duration_sec": 8,
        "resolutions": ("540p", "720p", "1080p"),
    },
    "character3": {
        "id": CHARACTER_3_MODEL_ID,
        "name": "Character-3",
        "max_duration_sec": 20,
        "resolutions": ("540p", "720p"),
    },
}


def main() -> int:
    setup_logging()
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True, type=Path)
    p.add_argument("--audio", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--aspect", choices=["16:9", "9:16", "1:1"], default="9:16")
    p.add_argument("--resolution", choices=["540p", "720p", "1080p"], default="720p")
    p.add_argument("--model", choices=list(MODEL_CHOICES), default="omnia",
                   help="omnia (default) o character3 (legacy más barato).")
    p.add_argument("--text-prompt", required=True,
                   help="Descripción breve del ángulo (framing + escenario + acción).")
    p.add_argument("--duration-sec", type=float, default=None,
                   help="Duración fija opcional. Por defecto = duración del audio.")
    args = p.parse_args()

    for f in (args.image, args.audio):
        if not f.exists():
            log.error("No existe: %s", f)
            return 2

    model = MODEL_CHOICES[args.model]
    if args.resolution not in model["resolutions"]:
        log.error("%s no soporta %s. Resoluciones válidas: %s",
                  model["name"], args.resolution, ", ".join(model["resolutions"]))
        return 2
    if args.duration_sec is not None and args.duration_sec > model["max_duration_sec"]:
        log.error("%s tope %ss, pediste %.2fs.",
                  model["name"], model["max_duration_sec"], args.duration_sec)
        return 2

    client = HedraClient()
    client.verify_model_id(model["id"])

    log.info("Subiendo imagen %s …", args.image.name)
    image_id = client.upload_file_as_asset(args.image, "image")

    log.info("Subiendo audio %s …", args.audio.name)
    audio_id = client.upload_file_as_asset(args.audio, "audio")

    body = {
        "type": "video",
        "ai_model_id": model["id"],
        "start_keyframe_id": image_id,
        "audio_id": audio_id,
        "generated_video_inputs": {
            "text_prompt": args.text_prompt,
            "resolution": args.resolution,
            "aspect_ratio": args.aspect,
        },
    }
    if args.duration_sec is not None:
        body["generated_video_inputs"]["duration_ms"] = int(args.duration_sec * 1000)

    log.info("%s (%s @ %s) …", model["name"], args.resolution, args.aspect)
    client.run(body, output_path=args.output)
    size_mb = args.output.stat().st_size / (1024 * 1024)
    log.info("✓ %s (%.2f MB)", args.output, size_mb)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HedraError as e:
        log.error("Hedra API: %s", e)
        sys.exit(3)
    except KeyboardInterrupt:
        sys.exit(130)
