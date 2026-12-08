#!/usr/bin/env python3
"""
hedra_upload_anchor.py — Sube tu foto-anchor como asset Hedra (UNA vez por vida).

Uso:
  python3 hedra_upload_anchor.py --image /path/to/anchor.jpg [--write-env]

Después de correr esto, todas las generaciones de imagen reusan el mismo
anchor_id sin volver a subirlo. La cara queda anclada a esa foto única.

Si --write-env, escribe HEDRA_ANCHOR_ASSET_ID=<id> al .env.

Exit codes: 0 ok · 1 setup · 2 args · 3 api
"""

import argparse
import sys
from pathlib import Path

from hedra_client import HedraClient, HedraError, setup_logging, log

SKILL_ENV = Path(__file__).resolve().parent.parent / ".env"


def write_anchor_to_env(anchor_id: str, anchor_path: Path) -> None:
    if not SKILL_ENV.exists():
        log.error(".env no existe")
        return
    lines = SKILL_ENV.read_text().splitlines()
    # Quote paths with spaces so `source .env` desde bash no se rompa
    anchor_path_str = str(anchor_path)
    if " " in anchor_path_str and not (anchor_path_str.startswith('"') and anchor_path_str.endswith('"')):
        anchor_path_str = f'"{anchor_path_str}"'
    updates = {
        "HEDRA_ANCHOR_ASSET_ID": anchor_id,
        "FACE_ANCHOR": anchor_path_str,
    }
    out = []
    seen = set()
    for ln in lines:
        replaced = False
        for k, v in updates.items():
            if ln.startswith(f"{k}="):
                out.append(f"{k}={v}")
                seen.add(k)
                replaced = True
                break
        if not replaced:
            out.append(ln)
    missing = set(updates) - seen
    if missing:
        out.append("")
        out.append("# Anchor de identidad subido a Hedra (hedra_upload_anchor.py)")
        for k in missing:
            out.append(f"{k}={updates[k]}")
    SKILL_ENV.write_text("\n".join(out) + "\n")
    log.info("✓ Escrito en %s: %s", SKILL_ENV, list(updates.keys()))


def main() -> int:
    setup_logging()
    p = argparse.ArgumentParser()
    p.add_argument("--image", required=True, type=Path)
    p.add_argument("--write-env", action="store_true")
    args = p.parse_args()

    if not args.image.exists():
        log.error("No existe: %s", args.image)
        return 2

    client = HedraClient()

    log.info("Subiendo %s como asset image (anchor) …", args.image.name)
    anchor_id = client.upload_file_as_asset(args.image, "image")
    log.info("✓ HEDRA_ANCHOR_ASSET_ID=%s", anchor_id)

    if args.write_env:
        write_anchor_to_env(anchor_id, args.image.resolve())
    else:
        log.info("Para guardarlo: re-correr con --write-env")
        log.info("O agregar manualmente:  HEDRA_ANCHOR_ASSET_ID=%s", anchor_id)

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HedraError as e:
        log.error("Hedra API: %s", e)
        sys.exit(3)
    except KeyboardInterrupt:
        sys.exit(130)
