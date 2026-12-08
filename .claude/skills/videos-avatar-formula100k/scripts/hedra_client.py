#!/usr/bin/env python3
"""
hedra_client.py — Cliente compartido para todos los scripts hedra_*.py de la skill.

Centraliza: auth, upload de assets, lanzamiento de generaciones, polling,
descarga, verificación del modelo realmente usado (anti-fallback silencioso).

NO se llama directo desde la línea de comandos — lo importan los scripts.
"""

from __future__ import annotations

import logging
import os
import sys
import time
from pathlib import Path
from typing import Any

try:
    import requests
    from dotenv import load_dotenv
except ImportError:
    print("ERROR: faltan deps. Instalar con: pip3 install requests python-dotenv", file=sys.stderr)
    sys.exit(1)


HEDRA_BASE_URL = "https://api.hedra.com/web-app/public"

# Model UUIDs validados 2026-05-21 contra GET /models
HEDRA_OMNIA_MODEL_ID = "ab372b84-432f-44f5-bacc-c2542465f712"  # default lip-sync
CHARACTER_3_MODEL_ID = "d1dd37a3-e39a-4854-a298-6510289f9cf2"  # legacy, opt-in
NANO_BANANA_PRO_I2I_MODEL_ID = "c81e401b-6036-4e1f-9165-60eafcee9dd3"
NANO_BANANA_PRO_T2I_MODEL_ID = "96d9d17d-a350-41d7-bb2e-006ff0a099c1"

# Hedra Omnia: 15 cr/s · max 8s · 540p/720p/1080p · aspect 1:1, 16:9, 9:16
# Character-3:  6 cr/s · max 20s · 540p/720p · aspect 1:1, 16:9, 9:16

POLL_INTERVAL_SEC = 3
POLL_TIMEOUT_SEC = 600

log = logging.getLogger("hedra")


def load_env() -> dict[str, str]:
    """Carga .env desde la carpeta de la skill y devuelve un dict de variables."""
    skill_dir = Path(__file__).resolve().parent.parent
    env_file = skill_dir / ".env"
    if not env_file.exists():
        raise FileNotFoundError(
            f"No existe {env_file}\n"
            "Crear con: cp .env.example .env && edita con tus credenciales"
        )
    load_dotenv(env_file)
    return {k: os.getenv(k, "") for k in os.environ}


class HedraError(RuntimeError):
    pass


class HedraClient:
    def __init__(self, api_key: str | None = None):
        if api_key is None:
            load_env()
            api_key = os.getenv("HEDRA_API_KEY", "").strip()
        if not api_key:
            raise HedraError("HEDRA_API_KEY vacía. Ver references/hedra-setup.md")
        self.session = requests.Session()
        self.session.headers["x-api-key"] = api_key

    # ─── HTTP ──────────────────────────────────────────────────────────────
    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{HEDRA_BASE_URL}{path}"
        resp = self.session.request(method, url, timeout=60, **kwargs)
        if not resp.ok:
            try:
                body = resp.json()
            except Exception:
                body = resp.text[:500]
            raise HedraError(f"{method} {path} → {resp.status_code}: {body}")
        return resp

    # ─── Billing / models ─────────────────────────────────────────────────
    def credits(self) -> dict[str, Any]:
        return self._request("GET", "/billing/credits").json()

    def models(self) -> list[dict[str, Any]]:
        return self._request("GET", "/models").json()

    def verify_model_id(self, expected_id: str) -> dict[str, Any]:
        """Confirma que el ai_model_id está vigente. Devuelve el dict del modelo."""
        for m in self.models():
            if m["id"] == expected_id:
                return m
        raise HedraError(
            f"ai_model_id {expected_id} ya no existe en /models. "
            "Hedra puede haberlo renombrado/depreciado. Actualizar constantes."
        )

    # ─── Assets ────────────────────────────────────────────────────────────
    def create_asset(self, name: str, asset_type: str) -> str:
        """asset_type ∈ {image, audio, video, voice}. Devuelve asset_id."""
        resp = self._request("POST", "/assets", json={"name": name, "type": asset_type})
        return resp.json()["id"]

    def upload_asset(self, asset_id: str, file_path: Path) -> None:
        with file_path.open("rb") as f:
            self._request("POST", f"/assets/{asset_id}/upload", files={"file": f})

    def upload_file_as_asset(self, file_path: Path, asset_type: str) -> str:
        """Atajo: crea + sube. Devuelve asset_id."""
        asset_id = self.create_asset(file_path.name, asset_type)
        log.info("  asset creado %s (%s)", asset_id, file_path.name)
        self.upload_asset(asset_id, file_path)
        return asset_id

    # ─── Generations ───────────────────────────────────────────────────────
    def submit(self, body: dict[str, Any]) -> dict[str, Any]:
        """POST /generations. Devuelve la respuesta completa."""
        return self._request("POST", "/generations", json=body).json()

    def poll(self, generation_id: str, timeout_sec: int = POLL_TIMEOUT_SEC) -> dict[str, Any]:
        """Poll hasta status terminal. Devuelve el último response."""
        start = time.time()
        last_status = None
        while time.time() - start < timeout_sec:
            data = self._request("GET", f"/generations/{generation_id}/status").json()
            status = (data.get("status") or "").lower()
            if status != last_status:
                progress = data.get("progress")
                log.info("  %s · status=%s progress=%s", generation_id, status, progress)
                last_status = status
            if status in ("complete", "completed", "succeeded"):
                return data
            if status in ("error", "failed"):
                raise HedraError(
                    f"Generación {generation_id} falló: {data.get('error_message') or data}"
                )
            time.sleep(POLL_INTERVAL_SEC)
        raise HedraError(f"Generación {generation_id} timeout {timeout_sec}s")

    def download(self, status_data: dict[str, Any], output_path: Path) -> None:
        """Descarga el asset generado al path dado."""
        url = (
            status_data.get("download_url")
            or status_data.get("url")
            or status_data.get("streaming_url")
        )
        if not url:
            asset_id = status_data.get("asset_id")
            asset_type = (status_data.get("type") or "image").lower()
            if asset_id:
                asset_list = self._request(
                    "GET", "/assets", params={"type": asset_type, "ids": asset_id}
                ).json()
                if asset_list and isinstance(asset_list, list):
                    asset_obj = asset_list[0].get("asset") or {}
                    url = (
                        asset_obj.get("url")
                        or asset_list[0].get("url")
                        or asset_list[0].get("thumbnail_url")
                    )
        if not url:
            raise HedraError(f"No hay URL en la respuesta de status: {status_data}")
        resp = requests.get(url, stream=True, timeout=120)
        resp.raise_for_status()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)

    def run(self, body: dict[str, Any], output_path: Path | None = None) -> dict[str, Any]:
        """Atajo: submit + poll + (descarga si output_path)."""
        submission = self.submit(body)
        gen_id = submission.get("id") or submission.get("generation_id")
        if not gen_id:
            raise HedraError(f"POST /generations no devolvió id: {submission}")
        log.info("  generation_id=%s", gen_id)
        result = self.poll(gen_id)
        if output_path is not None:
            self.download(result, output_path)
            log.info("  descargado → %s", output_path)
        return result


def setup_logging() -> None:
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
