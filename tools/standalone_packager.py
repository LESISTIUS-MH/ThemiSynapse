"""ThemiSynapse — 100% Offline Single-File Standalone HTML Packager.

Bundles an entire multi-page offline course directory (HTML pages, PDFs, and
local `wetgeving/` statutes) into ONE portable single-file HTML that works
directly on `file:///` in Chrome, Edge, Firefox, and Safari with:
- Zero external network calls (passes Playwright `offline=True` + route abort)
- Inert `<script type="application/x-ts-gz">` gzipped payloads
- On-demand native browser `DecompressionStream('gzip')` + in-memory caching
- `iframe.srcdoc` mounting with `window.parent.postMessage` link/PDF interception
- Dead Justel external tag stripping for 0-error statute modals

Manifest (`nav.json`):
{
  "title": "Verbintenissenrecht 2027 — Offline Studiepakket",
  "brand": "VERB. 2027",
  "nav": [
    {"key": "01", "label": "01 Inhoud", "path": "01_INHOUD.html"},
    {"key": "wet", "label": "§ Wet", "path": "wetgeving/00_WETGEVING_INDEX.html"}
  ]
}

Usage:
    python tools/standalone_packager.py --src-dir ./OFFLINE_PAKKET --nav ./nav.json --out ./STUDIEPAKKET_STANDALONE.html
"""
from __future__ import annotations

import argparse
import base64
import gzip
import html as htmllib
import json
import mimetypes
import re
from pathlib import Path


def mime_for(rel: str) -> str:
    low = rel.lower()
    if low.endswith((".html", ".htm")):
        return "text/html;charset=utf-8"
    if low.endswith(".pdf"):
        return "application/pdf"
    return mimetypes.guess_type(rel)[0] or "application/octet-stream"


def package_standalone(src_dir: Path, nav_spec: dict, out_path: Path) -> dict:
    title = nav_spec.get("title", "ThemiSynapse — Offline Studiepakket (Standalone)")
    brand = nav_spec.get("brand", "THEMISYNAPSE")
    nav_items = nav_spec["nav"]
    assert nav_items, "nav list cannot be empty"

    files: list[Path] = []
    for item in nav_items:
        p = src_dir / item["path"]
        assert p.exists(), f"Missing nav file: {p}"
        files.append(p)
    files.extend(sorted(src_dir.glob("*.pdf")))
    wet_dir = src_dir / "wetgeving"
    if wet_dir.exists():
        for p in sorted(wet_dir.rglob("*")):
            if p.is_file() and p.name not in ("manifest.json",):
                files.append(p)

    seen: set[str] = set()
    entries: list[tuple[str, str, str]] = []
    for p in files:
        rel = p.relative_to(src_dir).as_posix()
        if rel in seen:
            continue
        seen.add(rel)
        raw = p.read_bytes()
        if rel.startswith("wetgeving/") and rel.endswith(".html") and rel != "wetgeving/00_WETGEVING_INDEX.html":
            txt = raw.decode("utf-8", errors="replace")
            txt = re.sub(r"<link\b[^>]*>", "", txt, flags=re.I)
            txt = re.sub(r"<script\b[^>]*>.*?</script>", "", txt, flags=re.I | re.S)
            txt = re.sub(r"<img\b[^>]*>", "", txt, flags=re.I)
            raw = txt.encode("utf-8")
        gz = gzip.compress(raw, compresslevel=6)
        entries.append((rel, mime_for(rel), base64.b64encode(gz).decode("ascii")))

    script_tags = "\n".join(
        f'<script type="application/x-ts-gz" data-path="{htmllib.escape(rel)}" data-mime="{htmllib.escape(mime)}">{b64}</script>'
        for rel, mime, b64 in entries
    )
    nav_btns = "".join(
        f'<button class="sp-pill{" active" if i == 0 else ""}" data-key="{htmllib.escape(it["key"])}" data-path="{htmllib.escape(it["path"])}">{htmllib.escape(it["label"])}</button>'
        for i, it in enumerate(nav_items)
    )
    first_path = nav_items[0]["path"]

    doc = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{ height: 100%; overflow: hidden; background: #EFECE4; color: #141413; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; }}
  body {{ display: flex; flex-direction: column; }}
  header.shell-bar {{
    flex-shrink: 0; background: #FAF7F0; border-bottom: 2px solid #141413;
    padding: 6px 12px; display: flex; align-items: center; gap: 8px; z-index: 50;
  }}
  .shell-links {{ display: flex; align-items: center; gap: 4px; flex-wrap: nowrap; overflow-x: auto; }}
  .sp-brand {{
    color: #141413; font-weight: 800; font-size: 11px; letter-spacing: 0.04em; text-transform: uppercase;
    background: #FFF200; padding: 5.5px 8px; border-radius: 6px; border: 1.5px solid #141413;
    white-space: nowrap; flex-shrink: 0; cursor: pointer;
  }}
  .sp-pill {{
    color: #57534E; font: 600 11.2px/1 system-ui, sans-serif;
    padding: 6px 8px; border-radius: 6px; border: 1px solid rgba(20,20,19,0.16);
    background: #FFFDF8; white-space: nowrap; flex-shrink: 0; cursor: pointer;
  }}
  .sp-pill:hover {{ color: #141413; border-color: #141413; background: #F4EFE3; }}
  .sp-pill.active {{ background: #141413; color: #FFFDF8; border-color: #141413; }}
  #frame-wrap {{ flex: 1; position: relative; min-height: 0; }}
  iframe#app-frame {{ width: 100%; height: 100%; border: 0; display: block; background: #EFECE4; }}
  #loader {{ position: absolute; inset: 0; display: none; align-items: center; justify-content: center; background: rgba(239,236,228,0.85); font-weight: 700; font-size: 14px; z-index: 20; }}
  #loader.show {{ display: flex; }}
  #modal-wrap {{ position: fixed; inset: 0; z-index: 120; display: none; flex-direction: column; background: rgba(20,20,19,0.65); padding: 18px; }}
  #modal-wrap.open {{ display: flex; }}
  .modal-card {{ flex: 1; background: #FFFDF8; border: 2px solid #141413; border-radius: 12px; overflow: hidden; display: flex; flex-direction: column; }}
  .modal-head {{ background: #141413; color: #FAF7F0; padding: 8px 14px; display: flex; align-items: center; justify-content: space-between; font-size: 13px; font-weight: 700; }}
  .modal-actions {{ display: flex; gap: 8px; }}
  .m-btn {{ background: #FFF200; color: #141413; border: 1.5px solid #141413; border-radius: 6px; padding: 5px 10px; font: 700 12px/1 sans-serif; cursor: pointer; text-decoration: none; }}
  .m-btn.close {{ background: #DC2626; color: #FFF; }}
  iframe#modal-frame {{ flex: 1; width: 100%; border: 0; background: #FFF; }}
</style>
</head>
<body>
<header class="shell-bar">
  <nav class="shell-links" aria-label="Hoofdnavigatie">
    <button class="sp-brand" id="btn-home">{htmllib.escape(brand)}</button>
    {nav_btns}
  </nav>
</header>
<div id="frame-wrap">
  <div id="loader">Pagina laden…</div>
  <iframe id="app-frame" title="Studiepakket inhoud"></iframe>
</div>
<div id="modal-wrap" aria-hidden="true">
  <div class="modal-card">
    <div class="modal-head">
      <span id="modal-title">Document</span>
      <div class="modal-actions">
        <a id="modal-dl" class="m-btn" href="#" download>⬇ Download</a>
        <button id="modal-close" class="m-btn close">✕ Sluiten</button>
      </div>
    </div>
    <iframe id="modal-frame" title="Lokaal document"></iframe>
  </div>
</div>
{script_tags}
<script>
const PAYLOADS = new Map();
document.querySelectorAll('script[type="application/x-ts-gz"]').forEach(el => {{
  PAYLOADS.set(el.dataset.path, {{ el, mime: el.dataset.mime }});
}});
const BLOB_CACHE = new Map(), TEXT_CACHE = new Map();
function b64ToBytes(b64) {{
  const bin = atob(b64.trim()), out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}}
async function gunzipBytes(u8) {{
  const ds = new DecompressionStream('gzip');
  const ab = await new Response(new Blob([u8]).stream().pipeThrough(ds)).arrayBuffer();
  return new Uint8Array(ab);
}}
async function getText(path) {{
  if (TEXT_CACHE.has(path)) return TEXT_CACHE.get(path);
  const entry = PAYLOADS.get(path); if (!entry) return null;
  const txt = new TextDecoder('utf-8').decode(await gunzipBytes(b64ToBytes(entry.el.textContent)));
  TEXT_CACHE.set(path, txt); return txt;
}}
async function getBlobUrl(path) {{
  if (BLOB_CACHE.has(path)) return BLOB_CACHE.get(path);
  const entry = PAYLOADS.get(path); if (!entry) return null;
  const url = URL.createObjectURL(new Blob([await gunzipBytes(b64ToBytes(entry.el.textContent))], {{ type: entry.mime }}));
  BLOB_CACHE.set(path, url); return url;
}}
function resolveRel(basePath, href) {{
  if (!href || /^(https?:|mailto:|javascript:|data:|blob:|#)/i.test(href)) return null;
  const [clean] = href.split('#');
  const [p] = clean.split('?');
  const dir = basePath.includes('/') ? basePath.slice(0, basePath.lastIndexOf('/') + 1) : '';
  const parts = (dir + p).split('/'), out = [];
  for (const seg of parts) {{ if (!seg || seg === '.') continue; if (seg === '..') out.pop(); else out.push(seg); }}
  return out.join('/');
}}
const appFrame = document.getElementById('app-frame');
const loader = document.getElementById('loader');
const modalWrap = document.getElementById('modal-wrap');
const modalFrame = document.getElementById('modal-frame');
const modalTitle = document.getElementById('modal-title');
const modalDl = document.getElementById('modal-dl');
const navBtns = [...document.querySelectorAll('.shell-links .sp-pill')];
const navPaths = new Set(navBtns.map(b => b.dataset.path));
let currentPath = {json.dumps(first_path)};

function injectBridge(html, path) {{
  const bridge = `<style>header.sp-topbar{{display:none!important;}}</style><script>(function(){{
    document.addEventListener('click',function(e){{
      const a=e.target.closest('a[href]'); if(!a)return;
      const href=a.getAttribute('href'); if(!href||href.startsWith('#'))return;
      if(/^(https?:|mailto:)/i.test(href))return;
      e.preventDefault();
      window.parent.postMessage({{type:'ts-nav',from:${{JSON.stringify(path)}},href:href,dl:a.hasAttribute('download')}},'*');
    }},true);
  }})();<\\/script>`;
  return html.includes('</head>') ? html.replace('</head>', bridge + '</head>') : (bridge + html);
}}
async function openPage(path) {{
  loader.classList.add('show');
  currentPath = path;
  navBtns.forEach(b => b.classList.toggle('active', b.dataset.path === path));
  const raw = await getText(path);
  if (raw !== null) appFrame.srcdoc = injectBridge(raw, path);
  loader.classList.remove('show');
}}
async function openModal(path, forceDl) {{
  const blobUrl = await getBlobUrl(path); if (!blobUrl) return;
  if (forceDl) {{ const a = document.createElement('a'); a.href = blobUrl; a.download = path.split('/').pop(); a.click(); return; }}
  modalTitle.textContent = path.split('/').pop();
  modalDl.href = blobUrl; modalDl.download = path.split('/').pop();
  if (path.endsWith('.html')) {{ modalFrame.removeAttribute('src'); modalFrame.srcdoc = await getText(path); }}
  else {{ modalFrame.removeAttribute('srcdoc'); modalFrame.src = blobUrl; }}
  modalWrap.classList.add('open');
}}
document.getElementById('modal-close').onclick = () => {{ modalWrap.classList.remove('open'); modalFrame.removeAttribute('srcdoc'); modalFrame.src = 'about:blank'; }};
navBtns.forEach(b => b.onclick = () => openPage(b.dataset.path));
document.getElementById('btn-home').onclick = () => openPage({json.dumps(first_path)});
window.addEventListener('message', (ev) => {{
  const m = ev.data; if (!m || m.type !== 'ts-nav') return;
  const resolved = resolveRel(m.from || currentPath, m.href);
  if (!resolved || !PAYLOADS.has(resolved)) return;
  if (!m.dl && navPaths.has(resolved)) openPage(resolved);
  else openModal(resolved, !!m.dl);
}});
openPage({json.dumps(first_path)});
</script>
</body>
</html>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(doc, encoding="utf-8")
    return {"out": str(out_path), "files": len(entries), "size_bytes": out_path.stat().st_size}


def main() -> None:
    ap = argparse.ArgumentParser(description="Package a course folder into 1 offline standalone HTML.")
    ap.add_argument("--src-dir", type=Path, required=True, help="Directory with course HTMLs, PDFs & wetgeving/")
    ap.add_argument("--nav", type=Path, required=True, help="Path to nav.json")
    ap.add_argument("--out", type=Path, required=True, help="Output single-file HTML path")
    args = ap.parse_args()
    spec = json.loads(args.nav.read_text(encoding="utf-8"))
    res = package_standalone(args.src_dir, spec, args.out)
    print(f"STANDALONE_PACKAGED_OK: {res}")


if __name__ == "__main__":
    main()
