#!/usr/bin/env python3
"""Full-height PNG per page with headless Chrome.

Serve a parent directory that has this repo at /monitoring/ (and optionally the
Universal Portal at /), then:

    python3 tools/shots.py http://localhost:8766
"""
import subprocess, sys
from pathlib import Path

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8766/monitoring"
OUT = Path(__file__).resolve().parent.parent / "shots"
OUT.mkdir(exist_ok=True)
FL = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars"]
PAGES = [
    ("", "home", 2800),
    ("provision", "provision", 1600),
    ("provision/monitoring", "provision-monitoring", 2600),
    ("how-it-works", "how-it-works", 2200),
    ("history", "history", 1400),
    ("history/v1", "history-v1", 2800),
    ("history/v2", "history-v2", 2800),
    ("history/v3", "history-v3", 2800),
    ("history/v3/provision", "history-v3-provision", 1600),
]
for slug, name, h in PAGES:
    url = f"{BASE}/{slug}/" if slug else f"{BASE}/"
    dest = OUT / f"{name}.png"
    r = subprocess.run(
        FL + [f"--window-size=1200,{h}", "--virtual-time-budget=5000", f"--screenshot={dest}", url],
        capture_output=True, text=True,
    )
    ok = dest.exists() and dest.stat().st_size > 0
    print("shot", name, "ok" if ok else f"FAIL rc={r.returncode} {r.stderr[-400:]}")
    if not ok:
        sys.exit(1)
