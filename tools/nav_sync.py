"""ThemiSynapse — Unified Single-Row Topbar Sync & START_HIER.html Dashboard Generator.

Reads `nav.json` (`title`, `brand`, `nav: [{key, label, path, desc?}]`) and:
1. Syncs a consistent, single-row `<nav class="sp-nav-links">` across every listed HTML page
   (automatically prefixing `../` for pages inside subdirectories like `wetgeving/`).
2. Generates a clean 100% offline `START_HIER.html` landing dashboard with clickable cards.

Usage:
    python tools/nav_sync.py --dir ./OFFLINE_PAKKET --nav ./nav.json
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
from pathlib import Path


def make_nav(brand: str, nav_items: list[dict], active_path: str, in_subdir: bool) -> str:
    prefix = "../" if in_subdir else ""
    parts = [f'<a class="sp-brand" href="{prefix}START_HIER.html">{htmllib.escape(brand)}</a>']
    for it in nav_items:
        p = it["path"]
        is_act = (p == active_path)
        cls = "sp-pill active" if is_act else "sp-pill"
        href = p.split("/", 1)[1] if (in_subdir and "/" in p and p.split("/")[0] == active_path.split("/")[0]) else (prefix + p)
        parts.append(f'<a class="{cls}" href="{htmllib.escape(href)}">{htmllib.escape(it["label"])}</a>')
    return '<nav class="sp-nav-links" aria-label="Hoofdnavigatie">' + "".join(parts) + "</nav>"


def build_start_hier(spec: dict) -> str:
    title = spec.get("title", "ThemiSynapse — Studiepakket")
    brand = spec.get("brand", "THEMISYNAPSE")
    subtitle = spec.get("subtitle", "100% Offline Vak-Brein & Studiepakket")
    cards = "".join(
        f'<a class="card" href="{htmllib.escape(it["path"])}">'
        f'<div class="tag">{htmllib.escape(it["label"])}</div>'
        f'<div class="desc">{htmllib.escape(it.get("desc", it["path"]))}</div></a>'
        for it in spec["nav"]
    )
    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — Start</title>
<style>
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#EFECE4; color:#141413; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; padding:28px 20px 60px; }}
  .wrap {{ max-width:1080px; margin:0 auto; }}
  .hero {{ background:#FAF7F0; border:2px solid #141413; border-radius:16px; padding:26px 30px; box-shadow:5px 5px 0 #141413; margin-bottom:22px; }}
  .badge {{ display:inline-block; background:#FFF200; border:1.5px solid #141413; border-radius:6px; padding:4px 9px; font:900 11.5px/1 ui-monospace,Consolas,monospace; margin-bottom:10px; }}
  h1 {{ margin:0 0 6px; font-size:28px; }}
  .sub {{ color:#57534E; font-size:14.5px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:14px; }}
  .card {{ text-decoration:none; color:#141413; background:#FAF7F0; border:2px solid #141413; border-radius:12px; padding:16px 18px; box-shadow:4px 4px 0 #141413; display:flex; flex-direction:column; gap:6px; transition:transform 0.12s; }}
  .card:hover {{ transform:translate(-2px,-2px); background:#FFFDF8; }}
  .tag {{ font:800 15px/1.2 sans-serif; }}
  .desc {{ font-size:12.8px; color:#57534E; line-height:1.42; }}
</style>
</head>
<body>
<div class="wrap">
  <section class="hero">
    <span class="badge">{htmllib.escape(brand)}</span>
    <h1>{htmllib.escape(title)}</h1>
    <div class="sub">{htmllib.escape(subtitle)}</div>
  </section>
  <div class="grid">{cards}</div>
</div>
</body>
</html>
"""


def sync_nav(base_dir: Path, spec: dict) -> dict:
    brand = spec.get("brand", "THEMISYNAPSE")
    nav_items = spec["nav"]
    synced = 0
    for it in nav_items:
        rel = it["path"]
        p = base_dir / rel
        if not p.exists():
            continue
        txt = p.read_text(encoding="utf-8", errors="ignore")
        new_nav = make_nav(brand, nav_items, rel, in_subdir=("/" in rel))
        txt2, n = re.subn(r'<nav class="sp-nav-links"[^>]*>.*?</nav>', new_nav, txt, count=1, flags=re.S)
        if n == 1:
            p.write_text(txt2, encoding="utf-8")
            synced += 1
    start_path = base_dir / "START_HIER.html"
    start_path.write_text(build_start_hier(spec), encoding="utf-8")
    return {"synced_pages": synced, "start_page": str(start_path)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Sync unified topbar & generate START_HIER.html.")
    ap.add_argument("--dir", type=Path, required=True, help="Course HTML directory")
    ap.add_argument("--nav", type=Path, required=True, help="Path to nav.json")
    args = ap.parse_args()
    spec = json.loads(args.nav.read_text(encoding="utf-8"))
    res = sync_nav(args.dir, spec)
    print(f"NAV_SYNC_OK: {res}")


if __name__ == "__main__":
    main()
