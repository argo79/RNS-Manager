#!/usr/bin/env python3
"""update_check.py - Verifica aggiornamenti tramite GitHub Releases API.

Controllo di sola lettura (semiautomatico): confronta la versione locale con
l'ultima release pubblicata su GitHub e restituisce i dettagli per notificare
l'utente. Non esegue download/installazione automatica.
"""

import json
import time
import urllib.request

UPDATE_REPO = "argo79/RNS-Manager"
UPDATE_API_URL = f"https://api.github.com/repos/{UPDATE_REPO}/releases/latest"
UPDATE_CACHE_TTL = 60.0  # secondi
UPDATE_TIMEOUT = 5.0

_cache = {"ts": 0.0, "data": None}


def parse_version(value):
    """Converte 'v1.4.5' in tupla (1, 4, 5). Ignora eventuali suffissi."""
    text = str(value or "").strip().lstrip("vV")
    parts = []
    for chunk in text.split("."):
        digits = ""
        for ch in chunk:
            if ch.isdigit():
                digits += ch
            else:
                break
        parts.append(int(digits) if digits else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def _build_result(current_version, app_url, latest_tag=None, release_url=None, error=None):
    result = {
        "current": current_version,
        "latest": None,
        "update_available": False,
        "tag": None,
        "url": f"{app_url}/releases/latest" if app_url else UPDATE_API_URL,
        "error": error,
    }
    if latest_tag:
        result["tag"] = latest_tag
        result["latest"] = latest_tag.lstrip("vV")
        if parse_version(latest_tag) > parse_version(current_version):
            result["update_available"] = True
    if release_url:
        result["url"] = release_url
    return result


def check_for_update(current_version, app_url, force=False, fetcher=None):
    """Consulta GitHub e confronta le versioni. Non solleva mai eccezioni."""
    now = time.time()
    cached = _cache.get("data")
    if (
        not force
        and cached is not None
        and cached.get("current") == current_version
        and now - _cache.get("ts", 0.0) < UPDATE_CACHE_TTL
    ):
        return cached

    try:
        opener = fetcher or urllib.request.urlopen
        request_obj = urllib.request.Request(
            UPDATE_API_URL,
            headers={
                "User-Agent": f"RNS-Manager/{current_version}",
                "Accept": "application/vnd.github+json",
            },
        )
        with opener(request_obj, timeout=UPDATE_TIMEOUT) as response:
            payload = json.loads(response.read().decode("utf-8"))
        result = _build_result(
            current_version,
            app_url,
            latest_tag=payload.get("tag_name"),
            release_url=payload.get("html_url"),
        )
    except Exception as exc:  # rete assente, timeout, JSON non valido...
        result = _build_result(current_version, app_url, error=str(exc))

    if result.get("error") is None:
        _cache["ts"] = now
        _cache["data"] = result
    return result
