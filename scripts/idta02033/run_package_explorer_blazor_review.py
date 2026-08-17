#!/usr/bin/env python3
"""Exercise documentation AASX packages through the local Blazor Package Explorer."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
import zipfile


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package-explorer", required=True, type=Path)
    parser.add_argument("--dotnet-root", required=True, type=Path)
    parser.add_argument("--content-root", required=True, type=Path)
    parser.add_argument("--source-webroot", required=True, type=Path)
    parser.add_argument("--canvas-asset", required=True, type=Path)
    parser.add_argument("--inputfile-asset", required=True, type=Path)
    parser.add_argument("--chromium", required=True, type=Path)
    parser.add_argument("--capture-script", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("packages", nargs="+", type=Path)
    return parser.parse_args()


def wait_http(url: str, timeout: float = 25.0) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1):
                return
        except Exception:
            time.sleep(0.25)
    raise RuntimeError(f"timeout waiting for {url}")


def package_ids(package: Path) -> tuple[str, str]:
    with zipfile.ZipFile(package) as archive:
        payload = json.loads(archive.read("aasx/data.json"))
    submodels = payload.get("submodels", [])
    if len(submodels) < 2:
        raise RuntimeError(f"expected target and documentation Submodels in {package}")
    return submodels[0]["id"], submodels[1]["id"]


def main() -> int:
    args = parse_args()
    if args.output_dir.exists():
        raise SystemExit(f"protected output directory already exists: {args.output_dir}")
    args.output_dir.mkdir(parents=True)

    results = []
    with tempfile.TemporaryDirectory(prefix="package-explorer-webroot-") as webroot_name:
        webroot = Path(webroot_name)
        shutil.copytree(args.source_webroot, webroot, dirs_exist_ok=True)
        canvas_target = webroot / "_content/Blazor.Extensions.Canvas/blazor.extensions.canvas.js"
        input_target = webroot / "_content/BlazorInputFile/inputfile.js"
        canvas_target.parent.mkdir(parents=True)
        input_target.parent.mkdir(parents=True)
        shutil.copy2(args.canvas_asset, canvas_target)
        shutil.copy2(args.inputfile_asset, input_target)

        for ordinal, package_arg in enumerate(args.packages, start=1):
            package = package_arg.resolve(strict=True)
            target_id, documentation_id = package_ids(package)
            label = package.stem.replace("IDTA-02033-", "").replace("_documentation", "")
            evidence_path = args.output_dir / f"{ordinal:02d}_{label}.json"
            screenshot_path = args.output_dir / f"{ordinal:02d}_{label}.png"
            log_path = args.output_dir / f"{ordinal:02d}_{label}.server.log"
            env = os.environ.copy()
            env.update({
                "DOTNET_ROOT": str(args.dotnet_root.resolve(strict=True)),
                "ASPNETCORE_URLS": "http://127.0.0.1:5055",
                "ASPNETCORE_CONTENTROOT": str(args.content_root.resolve(strict=True)),
                "ASPNETCORE_WEBROOT": str(webroot),
            })
            with log_path.open("w", encoding="utf-8") as log:
                server = subprocess.Popen(
                    [str(args.package_explorer.resolve(strict=True)), str(package)],
                    env=env, stdout=log, stderr=subprocess.STDOUT,
                )
                try:
                    wait_http("http://127.0.0.1:5055")
                    with tempfile.TemporaryDirectory(
                        prefix=f"package-explorer-chromium-{ordinal:02d}-"
                    ) as browser_profile:
                        browser = subprocess.Popen([
                            str(args.chromium), "--headless=new", "--no-sandbox",
                            "--disable-gpu", "--disable-dev-shm-usage",
                            "--remote-debugging-port=9223",
                            f"--user-data-dir={browser_profile}", "about:blank",
                        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        try:
                            wait_http("http://127.0.0.1:9223/json")
                            completed = subprocess.run([
                                "node", str(args.capture_script.resolve(strict=True)),
                                str(evidence_path), str(screenshot_path), str(package),
                                target_id, documentation_id,
                            ], check=False, text=True, capture_output=True, timeout=45)
                        finally:
                            browser.terminate()
                            try:
                                browser.wait(timeout=10)
                            except subprocess.TimeoutExpired:
                                browser.kill()
                                browser.wait(timeout=5)
                    state = "passed" if completed.returncode == 0 else "failed"
                    if completed.returncode != 0:
                        (args.output_dir / f"{ordinal:02d}_{label}.capture.log").write_text(
                            completed.stdout + completed.stderr, encoding="utf-8"
                        )
                    results.append({
                        "package": str(package),
                        "evidence": evidence_path.name,
                        "screenshot": screenshot_path.name,
                        "serverLog": log_path.name,
                        "state": state,
                    })
                finally:
                    server.terminate()
                    try:
                        server.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        server.kill()
                        server.wait(timeout=5)
            while True:
                with socket.socket() as probe:
                    if probe.connect_ex(("127.0.0.1", 5055)) != 0:
                        break
                time.sleep(0.1)

    state = "passed" if all(item["state"] == "passed" for item in results) else "failed"
    (args.output_dir / "index.json").write_text(json.dumps({
        "schemaVersion": "1.0",
        "surface": "eclipse-aaspe-package-explorer-blazor-linux",
        "repositoryRevision": "839507a6549707b5293db9e6ad2b5c67987bb408",
        "state": state,
        "results": results,
        "limitation": "This is the Linux Blazor fork surface, not the upstream Windows desktop build.",
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if state == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
