"""Minimal MapExporter REST client (Python standard library only)."""

import json
import os
import urllib.error
import urllib.request

API_BASE = "https://api.mapexporter.app/api/external/maps"
SUCCESS = 10000
# Search with extra=true, reviews and photos can take a few minutes server-side.
TIMEOUT_SECONDS = 200


class MapExporterError(Exception):
    pass


def call(endpoint: str, body: dict) -> dict:
    """POST to /search, /reviews or /photos and return the `data` object."""
    api_key = os.environ.get("MAPEXPORTER_API_KEY")
    if not api_key:
        raise MapExporterError("Set MAPEXPORTER_API_KEY (see .env.example).")
    request = urllib.request.Request(
        f"{API_BASE}/{endpoint}",
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # The API's edge rejects urllib's default "Python-urllib/x.y" agent (HTTP 403, error 1010).
            "User-Agent": "mapexporter-examples/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        # 401 means a missing or invalid API key; the body is still {code, data, msg}.
        payload = json.load(exc)
    # Business errors (quota exhausted, validation, ...) come back as HTTP 200
    # with a non-10000 code and a human-readable msg.
    if payload.get("code") != SUCCESS:
        raise MapExporterError(f"{endpoint}: code={payload.get('code')} msg={payload.get('msg')}")
    return payload["data"]
