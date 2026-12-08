#!/usr/bin/env python3
"""
hedra_image.py — Genera UNA imagen con Nano Banana Pro I2I + tu foto-anchor.

Uso típico:
  python3 hedra_image.py \
    --prompt "<prompt sandwich>" \
    --anchor-id <HEDRA_ANCHOR_ASSET_ID> \
    --output /path/to/scene-NN-angle-K.png \
    --aspect 9:16 \
    --resolution 1k

Si --anchor-id falta, lo lee de HEDRA_ANCHOR_ASSET_ID en .env.
Verifica que el modelo realmente ejecutado fue Nano Banana Pro (no fallback).

Exit codes: 0 ok · 1 setup · 2 args · 3 api · 4 generación · 5 modelo erróneo
"""

import argparse
import os
import sys
from pathlib import Path

from hedra_client import (
    HedraClient,
    HedraError,
    NANO_BANANA_PRO_I2I_MODEL_ID,
    load_env,
    log,
    setup_logging,
)


def main() -> int:
    setup_logging()
    p = argparse.ArgumentParser()
    p.add_argument("--prompt", required=True)
    p.add_argument("--anchor-id", default=None,
                   help="HEDRA_ANCHOR_ASSET_ID (default: lee de .env)")
    p.add_argument("--output", required=True, type=Path)
    p.add_argument("--aspect", choices=["9:16", "1:1", "16:9", "4:5", "3:4"], default="9:16")
    p.add_argument("--resolution", choices=["1k", "2k", "4k"], default="1k")
    p.add_argument("--enhance-prompt", action="store_true",
                   help="Deja que Hedra refine el prompt (desactivado por default — queremos control total).")
    args = p.parse_args()

    load_env()
    anchor_id = args.anchor_id or os.getenv("HEDRA_ANCHOR_ASSET_ID", "").strip()
    if not anchor_id:
        log.error("HEDRA_ANCHOR_ASSET_ID no está en .env y no se pasó --anchor-id.")
        log.error("Corre: python3 hedra_upload_anchor.py --image <foto> --write-env")
        return 2

    client = HedraClient()

    # Verificar que el modelo Nano Banana Pro I2I sigue existiendo
    model = client.verify_model_id(NANO_BANANA_PRO_I2I_MODEL_ID)
    log.info("Modelo verificado: %s (%s)", model["slug"], model["name"])

    body = {
        "type": "image_to_image",
        "ai_model_id": NANO_BANANA_PRO_I2I_MODEL_ID,
        "text_prompt": args.prompt,
        "reference_image_ids": [anchor_id],
        "aspect_ratio": args.aspect,
        "resolution": args.resolution.upper(),
        "enhance_prompt": args.enhance_prompt,
        "batch_size": 1,
    }

    log.info("Generando imagen i2i (anchor=%s, %s, %s) …",
             anchor_id[:8], args.aspect, args.resolution)
    result = client.run(body, output_path=args.output)

    # Anti-fallback: el ai_model_id que volvió tiene que ser el mismo que pedimos
    used_model = result.get("ai_model_id") or result.get("model_id")
    if used_model and used_model != NANO_BANANA_PRO_I2I_MODEL_ID:
        log.error("FALLBACK DETECTADO: pedí %s, Hedra ejecutó %s",
                  NANO_BANANA_PRO_I2I_MODEL_ID, used_model)
        return 5

    size_kb = args.output.stat().st_size // 1024
    log.info("✓ %s (%d KB)", args.output, size_kb)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HedraError as e:
        log.error("Hedra API: %s", e)
        sys.exit(3)
    except KeyboardInterrupt:
        sys.exit(130)
