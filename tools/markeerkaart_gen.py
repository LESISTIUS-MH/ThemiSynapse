"""ThemiSynapse — 100% Offline Papieren Wetboek 4-Kleuren Markeerkaart & Artikel-Atlas Generator.

Builds a searchable, Ctrl+P print-ready 4-color highlighter guide + chapter-by-chapter
statutory article atlas for physical exam codices (optionally exports A4 PDF via Playwright).

Usage:
    python tools/markeerkaart_gen.py --spec atlas_spec.json --out 10_MARKEERKAART.html [--pdf 10_MARKEERKAART.pdf]
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
from pathlib import Path


def build_markeerkaart_html(spec: dict) -> str:
    title = spec.get("title", "Papieren Wetboek — 4-Kleuren Markeerkaart & Artikel-Atlas")
    course = spec.get("course", "ThemiSynapse")
    rules = spec.get("codex_rules", [])
    colors = spec.get("colors", [
        {"name": "Geel", "hex": "#FFF200", "meaning": "Kernregels, hoofdtermijnen & basisprincipes"},
        {"name": "Roze / Rood", "hex": "#FCA5A5", "meaning": "Nietigheden, vervaltermijnen & examenvalkuilen"},
        {"name": "Groen", "hex": "#86EFAC", "meaning": "Uitzonderingen, voorwaarden & rechtsmiddelen"},
        {"name": "Blauw", "hex": "#93C5FD", "meaning": "Kruisverwijzingen & nieuwe wetgeving (actueel jaar)"},
    ])
    chapters = spec.get("chapters", [])
    pdf_href = spec.get("pdf_href", "")

    color_cards = "".join(
        f'<div class="c-card"><span class="swatch" style="background:{htmllib.escape(c["hex"])}"></span>'
        f'<div><strong>{htmllib.escape(c["name"])}</strong><div class="c-desc">{htmllib.escape(c["meaning"])}</div></div></div>'
        for c in colors
    )
    rules_html = (
        '<div class="rules-box"><strong>Wetboekregels op het examen:</strong><ul>'
        + "".join(f"<li>{htmllib.escape(r)}</li>" for r in rules)
        + "</ul></div>"
        if rules else ""
    )

    ch_blocks = []
    for ch in chapters:
        rows = []
        for it in ch.get("articles", []):
            col_hex = it.get("hex", "#FFF200")
            art_html = (
                f'<a class="art-link" href="{htmllib.escape(it["href"])}">{htmllib.escape(it["art"])}</a>'
                if it.get("href") else f'<span class="art-code">{htmllib.escape(it["art"])}</span>'
            )
            q_str = (ch["title"] + " " + it["art"] + " " + it.get("label", "") + " " + it.get("xref", "")).lower()
            rows.append(
                f'<tr data-q="{htmllib.escape(q_str)}">'
                f'<td><span class="dot" style="background:{htmllib.escape(col_hex)}"></span>{art_html}</td>'
                f'<td>{htmllib.escape(it.get("label", ""))}</td>'
                f'<td class="xref">{htmllib.escape(it.get("xref", "—"))}</td></tr>'
            )
        ch_blocks.append(
            f'<section class="ch-card"><h2>{htmllib.escape(ch["title"])}</h2>'
            f'<table><thead><tr><th>Artikel &amp; Kleur</th><th>Kernpunt</th><th>Toegelaten kruisverwijzing</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></section>'
        )

    dl_btn = f'<a class="sp-pdf-dl" href="{htmllib.escape(pdf_href)}" download>⬇ PDF</a>' if pdf_href else ""

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — {htmllib.escape(course)}</title>
<style>
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#EFECE4; color:#141413; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; }}
  header.sp-topbar {{ position:sticky; top:0; z-index:80; background:rgba(250,247,240,0.96); border-bottom:1.5px solid #141413; }}
  .sp-nav-row {{ max-width:1280px; margin:0 auto; padding:6px 12px; display:flex; align-items:center; justify-content:space-between; gap:8px; }}
  .sp-nav-links {{ display:flex; align-items:center; gap:4px; flex-wrap:nowrap; overflow-x:auto; }}
  .sp-brand {{ text-decoration:none; color:#141413; font-weight:800; font-size:11px; background:#FFF200; padding:5.5px 8px; border-radius:6px; border:1.5px solid #141413; white-space:nowrap; }}
  .sp-pill {{ text-decoration:none; color:#57534E; font:600 11.2px/1 sans-serif; padding:5.5px 7px; border-radius:6px; border:1px solid rgba(20,20,19,0.14); background:#FFFDF8; white-space:nowrap; }}
  .sp-pill.active {{ background:#141413; color:#FFFDF8; }}
  .sp-sub-row {{ max-width:1280px; margin:0 auto; padding:0 12px 7px; display:flex; align-items:center; justify-content:space-between; gap:8px; }}
  #q {{ width:320px; max-width:100%; padding:6px 10px; border:1.5px solid #141413; border-radius:7px; background:#FFFDF8; font-size:13px; }}
  .sp-pdf-dl {{ text-decoration:none; background:#141413; color:#FFF200; border:1.5px solid #141413; padding:6px 10px; border-radius:7px; font:700 11.5px/1 sans-serif; }}
  .ctrl-btn {{ background:#FAF7F0; border:1.5px solid #141413; border-radius:7px; padding:6px 10px; font:700 11.5px/1 sans-serif; cursor:pointer; }}
  main {{ max-width:1120px; margin:22px auto 64px; padding:0 18px; display:flex; flex-direction:column; gap:20px; }}
  .hero {{ background:#FAF7F0; border:2px solid #141413; border-radius:16px; padding:24px 28px; box-shadow:5px 5px 0 #141413; }}
  .hero h1 {{ margin:0 0 6px; font-size:25px; }}
  .color-grid {{ display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; margin-top:16px; }}
  .c-card {{ display:flex; align-items:center; gap:12px; background:#FFFDF8; border:1.5px solid #141413; border-radius:10px; padding:11px 14px; }}
  .swatch {{ width:24px; height:24px; border-radius:6px; border:1.5px solid #141413; flex-shrink:0; }}
  .c-desc {{ font-size:12.8px; color:#57534E; margin-top:2px; }}
  .rules-box {{ margin-top:16px; background:#FEF2F2; border:1.5px solid #B91C1C; border-radius:10px; padding:12px 16px; font-size:13.4px; }}
  .rules-box ul {{ margin:6px 0 0; padding-left:18px; }}
  .ch-card {{ background:#FAF7F0; border:2px solid #141413; border-radius:14px; overflow:hidden; box-shadow:4px 4px 0 #141413; }}
  .ch-card h2 {{ margin:0; background:#141413; color:#FFF200; padding:10px 16px; font-size:15px; }}
  table {{ width:100%; border-collapse:collapse; }}
  th {{ text-align:left; font-size:11px; text-transform:uppercase; color:#57534E; padding:9px 14px; border-bottom:1.5px solid rgba(20,20,19,0.14); }}
  td {{ padding:9px 14px; border-bottom:1px solid rgba(20,20,19,0.1); font-size:13.4px; vertical-align:top; }}
  .dot {{ display:inline-block; width:11px; height:11px; border-radius:3px; border:1.2px solid #141413; margin-right:7px; vertical-align:middle; }}
  .art-code, .art-link {{ font:800 12px/1 ui-monospace,Consolas,monospace; color:#141413; font-variant-numeric:tabular-nums; }}
  .art-link:hover {{ color:#9B1C1C; }}
  .xref {{ font:700 11.5px/1.3 ui-monospace,Consolas,monospace; color:#24364B; }}
  @media print {{ header.sp-topbar {{ display:none !important; }} body {{ background:#FFF; }} .hero, .ch-card {{ box-shadow:none; break-inside:avoid; }} }}
</style>
</head>
<body>
<header class="sp-topbar">
  <div class="sp-nav-row"><nav class="sp-nav-links" aria-label="Hoofdnavigatie"><a class="sp-brand" href="START_HIER.html">THEMISYNAPSE</a></nav></div>
  <div class="sp-sub-row">
    <input id="q" type="search" placeholder="Zoek artikel, begrip of kruisverwijzing (/)…" autocomplete="off" />
    <div style="display:flex;gap:6px;">{dl_btn}<button class="ctrl-btn" onclick="window.print()">Print</button></div>
  </div>
</header>
<main>
  <section class="hero">
    <h1>{htmllib.escape(title)}</h1>
    <div style="font-size:13.5px;color:#57534E;">{htmllib.escape(course)} · 100% Offline &amp; Printklaar</div>
    <div class="color-grid">{color_cards}</div>
    {rules_html}
  </section>
  {"".join(ch_blocks)}
</main>
<script>
const q = document.getElementById('q');
q.addEventListener('input', () => {{
  const v = q.value.trim().toLowerCase();
  document.querySelectorAll('tbody tr').forEach(tr => {{ tr.style.display = (!v || tr.dataset.q.includes(v)) ? '' : 'none'; }});
}});
window.addEventListener('keydown', e => {{ if (e.key === '/' && e.target !== q) {{ e.preventDefault(); q.focus(); }} }});
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build an offline 4-color Wetboek Markeerkaart / Atlas HTML.")
    ap.add_argument("--spec", type=Path, required=True, help="Path to atlas_spec.json")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML path")
    ap.add_argument("--pdf", type=Path, default=None, help="Optional A4 PDF output path")
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    html_out = build_markeerkaart_html(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html_out, encoding="utf-8")
    print(f"MARKEERKAART_BUILT: {args.out} ({len(html_out):,} chars)")

    if args.pdf:
        from playwright.sync_api import sync_playwright
        args.pdf.parent.mkdir(parents=True, exist_ok=True)
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            pg = b.new_page()
            pg.goto(args.out.resolve().as_uri(), wait_until="load")
            pg.pdf(path=str(args.pdf), format="A4", print_background=True,
                   margin={"top": "11mm", "bottom": "11mm", "left": "9mm", "right": "9mm"})
            b.close()
        print(f"MARKEERKAART_PDF_BUILT: {args.pdf} ({args.pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
