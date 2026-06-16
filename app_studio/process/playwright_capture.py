"""process/playwright_capture.py — real CaptureFn over headless Chromium (Phase 5 → 6).

The "Interceptor bridge" that visual_proof.py expects, implemented locally with Playwright's
sync API. It drives a real browser to a target URL, screenshots the rendered page, and returns
``(png_bytes, trace_bytes)`` for content-binding by ``capture_visual_proof``.

HONESTY (load-bearing): if Playwright or its browser is not installed, ``playwright_capture``
RAISES. ``capture_visual_proof`` catches that and reports the proof ``available=False`` →
g12 reports ``VISUAL_PROOF_UNAVAILABLE`` (a distinct non-pass), never a fabricated green. A
real green requires a real screenshot whose on-disk bytes still hash to what was recorded.

``serve_dir`` is a tiny static file server so a built frontend (e.g. a generated app's
``dist/``) can be screenshotted from a real ``http://`` URL, not a ``file://`` path.
"""
from __future__ import annotations

import json
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from .visual_proof import VisualProofRequest

_NAV_TIMEOUT_MS = 30_000
_VIEWPORT = {"width": 1280, "height": 800}


def playwright_capture(request: VisualProofRequest) -> tuple[bytes, bytes]:
    """Drive headless Chromium to ``request.target``; return ``(png_bytes, trace_json_bytes)``.

    Raises (ImportError if Playwright is absent, or a Playwright error if no browser is
    installed / navigation fails). The caller turns any raise into an honest UNAVAILABLE.
    """
    from playwright.sync_api import sync_playwright  # local: optional dependency

    if not request.target:
        raise ValueError("playwright_capture: empty target — no URL to screenshot")

    steps: list[dict[str, object]] = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        try:
            page = browser.new_page(viewport=_VIEWPORT)
            response = page.goto(request.target, wait_until="networkidle", timeout=_NAV_TIMEOUT_MS)
            steps.append({
                "action": "goto",
                "target": request.target,
                "status": response.status if response is not None else None,
            })
            for s in request.steps:
                steps.append({"action": "note", "step": s})
            page.wait_for_load_state("networkidle")
            title = page.title()
            final_url = page.url
            png = page.screenshot(full_page=True, type="png")
        finally:
            browser.close()

    trace = {
        "processId": request.process_id,
        "target": request.target,
        "finalUrl": final_url,
        "title": title,
        "steps": steps,
        "engine": "playwright/chromium",
    }
    trace_bytes = json.dumps(trace, indent=2, sort_keys=True).encode("utf-8")
    return png, trace_bytes


class _QuietHandler(SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler that does not spam stderr with request logs."""

    def log_message(self, *args: object) -> None:  # noqa: D401 - silence access log
        return


@contextmanager
def serve_dir(directory: str | Path, host: str = "127.0.0.1") -> Iterator[str]:
    """Serve ``directory`` over HTTP on an ephemeral port; yield the base URL.

    Requires an ``index.html`` at the root (a real built frontend). The server runs on a
    daemon thread and is shut down on context exit.
    """
    root = Path(directory).resolve()
    if not (root / "index.html").exists():
        raise FileNotFoundError(f"no index.html under {root} — nothing to serve")
    handler = partial(_QuietHandler, directory=str(root))
    httpd = HTTPServer((host, 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://{host}:{port}/"
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)
