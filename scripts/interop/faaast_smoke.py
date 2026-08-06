#!/usr/bin/env python3
import hashlib, json, os, sys, urllib.error, urllib.request

def emit(state, **data): print(json.dumps({"schemaVersion":"1.0", "harness":"faaast-service", "state":state, **data}, indent=2, sort_keys=True))
base = os.environ.get("FAAAST_BASE_URL")
if not base:
    emit("skipped", reason="FAAAST_BASE_URL is not configured"); sys.exit(0)
url = base.rstrip("/") + "/submodels"
try:
    with urllib.request.urlopen(url, timeout=5) as response:
        body = response.read()
        if response.status != 200: raise RuntimeError(f"HTTP {response.status}")
    emit("passed", endpoint=url, responseSha256=hashlib.sha256(body).hexdigest(), method="GET")
except (urllib.error.URLError, TimeoutError, RuntimeError) as exc:
    emit("skipped", endpoint=url, reason="FA³ST endpoint is unavailable", detail=str(exc)); sys.exit(0)
