"""Build only the public static files for GitHub Pages."""
import argparse
import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKER = "        <!-- CLOUDFLARE_WEB_ANALYTICS -->"
PUBLIC_FILES = (
    "CNAME", "robots.txt", "sitemap.xml", "404.html", "css/style.css",
    "img/Logo.ico", "img/Logo.jpg", "img/Logo.svg", "img/Share.jpg",
    "LICENSE", "LICENSE-SCOPE.md", "NOTICE",
)


def build(output: Path, token: str, require_analytics: bool = False):
    # Validate before writing anything; do not print the token.
    if not token and require_analytics:
        raise ValueError("CLOUDFLARE_WEB_ANALYTICS_TOKEN is required for production")
    if token and not re.fullmatch(r"[0-9a-f]{32}", token):
        raise ValueError("CLOUDFLARE_WEB_ANALYTICS_TOKEN has invalid format")
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    if html.count(MARKER) != 1 or "static.cloudflareinsights.com/beacon.min.js" in html:
        raise ValueError("Expected a single unconfigured analytics marker")
    replacement = ""
    if token:
        beacon = json.dumps({"token": token}, separators=(",", ":"))
        replacement = (
            '        <script defer src="https://static.cloudflareinsights.com/beacon.min.js" '
            f"data-cf-beacon='{beacon}'></script>"
        )
    output.mkdir(parents=True, exist_ok=False)
    for name in PUBLIC_FILES:
        dest = output / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    (output / "index.html").write_text(html.replace(MARKER, replacement), encoding="utf-8")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--require-analytics", action="store_true")
    args = parser.parse_args()
    try:
        build(ROOT / "dist", os.environ.get("CLOUDFLARE_WEB_ANALYTICS_TOKEN", ""), args.require_analytics)
    except (ValueError, OSError):
        # Don't echo a malformed credential or path-related exception.
        raise SystemExit("Static build failed; check output directory and analytics variable configuration.")
