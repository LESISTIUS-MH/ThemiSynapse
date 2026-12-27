"""ThemiSynapse — Editorial Vox Schema Page + Exam Questions + Verbatim Statutes + PDF Generator.

Generates a 100% offline chapter study/schema page enforcing all 4 UI readability rules:
1. Asymmetric Heading Spacing (2:1-3:1 vertical rhythm)
2. Line-Per-Item Enumeration (<ol>/<ul>, never inline '(1) ..., (2) ...')
3. Balanced 2x2 Meta-Grid & Zero Raw Markdown
4. Schema-Type Fit (embeds caller's structural organogram, timeline, matrix, or decision-tree SVGs)

Optionally extracts verbatim consolidated statute articles from a local `wetgeving/`
directory and renders a print-clean A4 PDF via headless Chromium Playwright.

Usage:
    python tools/schema_page_gen.py --spec schema_spec.json --out 05_SCHEMA.html [--wet-dir wetgeving] [--pdf 05_SCHEMA.pdf]
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
from pathlib import Path


def extract_local_article(wet_dir: Path, rel_path: str, art_no: str, max_chars: int = 950) -> str:
    p = wet_dir / rel_path
    if not p.exists():
        return f"Art. {art_no} (lokaal bestand niet gevonden: {rel_path})."
    txt = p.read_text(encoding="utf-8", errors="ignore")
    txt = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", txt)
    plain = htmllib.unescape(re.sub(r"<[^>]+>", "\n", txt))
    plain = re.sub(r"[ \t]+", " ", plain)
    plain = re.sub(r"\n{2,}", "\n", plain)
    esc = re.escape(str(art_no))
    m = re.search(rf"(?:^|\n)\s*Art\.\s*{esc}\b[\.\s].*?(?=\n\s*Art\.\s*\d|\Z)", plain, flags=re.S | re.I)
    if not m:
        return f"Art. {art_no} (zie {rel_path})."
    chunk = re.sub(r"\[\d+\s*|\s*\]\d+", "", m.group(0).strip())
    chunk = re.sub(r"\s+", " ", chunk).strip()
    if len(chunk) > max_chars:
        cut = chunk[:max_chars].rsplit(".", 1)[0]
        chunk = (cut + ".") if len(cut) > 120 else (chunk[:max_chars] + "…")
    return chunk


def fmt_inline(text: str) -> str:
    """Convert lightweight inline tokens (**bold**, *italic*, [[§ art.]]) into clean HTML (zero raw markdown)."""
    s = htmllib.escape(text)
    s = re.sub(r"\[\[([^\]]+)\]\]", r'<span class="art-chip">\1</span>', s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def build_schema_html(spec: dict, wet_dir: Path | None = None) -> str:
    title = spec["title"]
    kicker = spec.get("kicker", "THEMISYNAPSE · SCHEMA")
    lead = spec.get("lead", "")
    sub_label = spec.get("sub_label", title)
    pdf_href = spec.get("pdf_href", "")

    # Balanced 2x2 meta-grid
    meta_cards = []
    for m in spec.get("meta_cards", []):
        lis = "".join(f"<li>{fmt_inline(b)}</li>" for b in m.get("bullets", []))
        meta_cards.append(
            f'<div class="meta-box">'
            f'<div class="meta-k">{htmllib.escape(m.get("kicker", ""))}</div>'
            f'<div class="meta-t">{htmllib.escape(m.get("title", ""))}</div>'
            f'<ul>{lis}</ul></div>'
        )
    meta_html = f'<div class="meta-grid">{"".join(meta_cards)}</div>' if meta_cards else ""

    # Prose sections (Line-Per-Item)
    sec_html = []
    for sec in spec.get("sections", []):
        sec_html.append(f'<h2>{htmllib.escape(sec["heading"])}</h2>')
        if sec.get("intro"):
            sec_html.append(f'<p>{fmt_inline(sec["intro"])}</p>')
        if sec.get("items"):
            tag = "ol" if sec.get("ordered", True) else "ul"
            lis = "".join(f"<li>{fmt_inline(it)}</li>" for it in sec["items"])
            sec_html.append(f"<{tag}>{lis}</{tag}>")

    # Embedded SVGs (Schema-Type Fit)
    svgs = spec.get("svgs", [])
    schema_title = spec.get("schema_title", "Structuurschema's")
    svg_blocks = "".join(
        f'<div class="svg-wrap">{svg}</div>' for svg in svgs
    )

    # Exam Questions section (Deelproef + Eindexamen MC groen/rood + Open paars)
    ex = spec.get("exam_questions")
    exam_html = ""
    if ex:
        parts = [
            f'<section class="exam-card" id="vorige-examenvragen">',
            f'<div class="exam-head"><h2>{htmllib.escape(ex.get("title", "Vorige Examenvragen"))}</h2>'
            f'<span class="exam-badge">{htmllib.escape(ex.get("badge", "GECHECKT OP HUIDIG RECHT"))}</span></div>',
        ]
        if ex.get("intro"):
            parts.append(f'<p class="exam-intro">{fmt_inline(ex["intro"])}</p>')
        if ex.get("deelproef"):
            dp_rows = "".join(
                f'<div class="dp-err">{fmt_inline(err)}</div>'
                for err in ex["deelproef"].get("errors", [])
            )
            parts.append(
                f'<div class="exam-sub"><span class="pill-dp">DEELPROEF</span><h3>{htmllib.escape(ex["deelproef"].get("title", "Aktefouten & Valkuilen"))}</h3></div>'
                f'<div class="dp-box">{dp_rows}</div>'
            )
        if ex.get("mc_questions") or ex.get("open_questions"):
            parts.append('<div class="exam-sub"><span class="pill-ex">EINDEXAMEN</span><h3>Vorige Examenvragen (Groen = Juist · Rood = Fout)</h3></div>')
        for q in ex.get("mc_questions", []):
            opts_html = []
            for o in q.get("options", []):
                cls = "opt-ok" if o.get("correct") else "opt-bad"
                tag = "JUIST" if o.get("correct") else "FOUT"
                opts_html.append(
                    f'<div class="q-opt {cls}"><span class="opt-tag">{tag}</span>'
                    f'<div><strong>{fmt_inline(o["text"])}</strong>'
                    f'<div class="opt-why">{fmt_inline(o.get("why", ""))}</div></div></div>'
                )
            parts.append(
                f'<div class="q-card"><div class="q-kicker">{htmllib.escape(q.get("kicker", "VRAAG"))}</div>'
                f'<div class="q-stem">{fmt_inline(q["stem"])}</div>{"".join(opts_html)}</div>'
            )
        for oq in ex.get("open_questions", []):
            parts.append(
                f'<div class="open-card"><div class="open-kicker">OPEN VRAAG · {htmllib.escape(oq.get("kicker", ""))}</div>'
                f'<div class="q-stem">{fmt_inline(oq["question"])}</div>'
                f'<div class="open-ans">{fmt_inline(oq["answer"])}</div></div>'
            )
        parts.append("</section>")
        exam_html = "\n".join(parts)

    # Verbatim statutes
    law_blocks = []
    for st in spec.get("statutes", []):
        if st.get("text"):
            qtxt = st["text"]
        elif wet_dir and st.get("file") and st.get("art"):
            qtxt = extract_local_article(wet_dir, st["file"], st["art"])
        else:
            qtxt = st.get("fallback", "")
        law_blocks.append(
            f'<div class="law-item" id="{htmllib.escape(st.get("id", ""))}">'
            f'<h3>{htmllib.escape(st["title"])}</h3>'
            f'<blockquote class="law-quote">{htmllib.escape(qtxt)}</blockquote></div>'
        )
    laws_html = (
        f'<section class="laws-card" id="wetteksten">'
        f'<h2>Wetteksten (officiële geconsolideerde tekst)</h2>{"".join(law_blocks)}</section>'
        if law_blocks else ""
    )

    dl_btn = (
        f'<a class="sp-pdf-dl" href="{htmllib.escape(pdf_href)}" download>⬇ Download PDF</a>'
        if pdf_href else ""
    )

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)}</title>
<style>
  :root {{
    --paper: #EFECE4; --card: #FAF7F0; --ink: #141413; --muted: #57534E;
    --crimson: #9B1C1C; --navy: #24364B; --vox: #FFF200; --line: rgba(20,20,19,0.14);
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; scroll-padding-top: 84px; }}
  body {{ margin: 0; background: var(--paper); color: var(--ink); font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Inter, sans-serif; font-size: 16px; line-height: 1.68; }}
  header.sp-topbar {{ position: sticky; top: 0; z-index: 80; background: rgba(250,247,240,0.96); border-bottom: 1.5px solid var(--ink); }}
  .sp-nav-row {{ max-width: 1360px; margin: 0 auto; padding: 6px 12px; display: flex; align-items: center; justify-content: space-between; gap: 6px; }}
  .sp-nav-links {{ display: flex; align-items: center; gap: 4px; flex-wrap: nowrap; overflow-x: auto; }}
  .sp-brand {{ text-decoration: none; color: var(--ink); font-weight: 800; font-size: 11px; background: var(--vox); padding: 5.5px 8px; border-radius: 6px; border: 1.5px solid var(--ink); white-space: nowrap; }}
  .sp-pill {{ text-decoration: none; color: var(--muted); font: 600 11.2px/1 sans-serif; padding: 5.5px 7px; border-radius: 6px; border: 1px solid rgba(20,20,19,0.14); background: #FFFDF8; white-space: nowrap; }}
  .sp-pill.active {{ background: var(--ink); color: #FFFDF8; border-color: var(--ink); }}
  .sp-sub-row {{ max-width: 1360px; margin: 0 auto; padding: 0 12px 7px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }}
  .ctrl-group {{ display: flex; align-items: center; gap: 6px; }}
  .sp-pdf-dl {{ text-decoration: none; background: var(--ink); color: var(--vox); border: 1.5px solid var(--ink); padding: 6px 10px; border-radius: 7px; font: 700 11.5px/1 sans-serif; white-space: nowrap; }}
  .ctrl-btn {{ cursor: pointer; background: var(--card); color: var(--ink); border: 1.5px solid var(--ink); border-radius: 7px; padding: 5.5px 11px; font-size: 12px; font-weight: 700; white-space: nowrap; }}
  .wrap {{ max-width: 1220px; margin: 24px auto 72px; padding: 0 20px; display: flex; flex-direction: column; gap: 28px; }}
  .article-card, .schema-card, .exam-card, .laws-card {{ background: var(--card); border: 2px solid var(--ink); border-radius: 16px; padding: 32px 38px; box-shadow: 5px 5px 0 var(--ink); }}
  .kicker {{ font: 800 11.5px/1 ui-monospace, Consolas, monospace; color: var(--muted); letter-spacing: 0.05em; margin-bottom: 6px; }}
  .article-card h1 {{ margin: 0 0 10px; font-size: 30px; color: var(--crimson); line-height: 1.18; }}
  .lead {{ font-size: 16.5px; color: #292524; margin: 0 0 20px; max-width: 74ch; }}
  /* Rule 1: Asymmetric Heading Spacing (2:1-3:1) */
  .article-card h2 {{ margin: 34px 0 10px; font-size: 21px; padding-top: 18px; border-top: 1px solid rgba(20,20,19,0.12); }}
  .article-card p {{ margin: 0 0 14px; max-width: 74ch; }}
  /* Rule 2: Line-Per-Item Enumeration */
  .article-card ol, .article-card ul {{ margin: 8px 0 14px; padding-left: 22px; display: flex; flex-direction: column; gap: 9px; max-width: 74ch; }}
  .article-card ol + p, .article-card ul + p {{ margin-top: 24px; padding-top: 18px; border-top: 1px solid rgba(20,20,19,0.11); }}
  /* Rule 3: Balanced 2x2 Meta-Grid */
  .meta-grid {{ display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; margin: 20px 0 24px; }}
  .meta-box {{ background: #FFFDF8; border: 1.5px solid var(--ink); border-radius: 10px; padding: 14px 16px; }}
  .meta-k {{ font: 800 11px/1 ui-monospace, Consolas, monospace; color: var(--muted); text-transform: uppercase; margin-bottom: 5px; }}
  .meta-t {{ font-weight: 800; font-size: 15px; margin-bottom: 6px; }}
  .meta-box ul {{ margin: 0; padding-left: 16px; gap: 4px; font-size: 13.2px; }}
  .art-chip {{ font: 700 0.85em/1 ui-monospace, Consolas, monospace; background: #F4EFE2; border: 1px solid rgba(20,20,19,0.22); padding: 1px 6px; border-radius: 4px; white-space: nowrap; }}
  .schema-card h2, .laws-card h2 {{ margin: 0 0 18px; font-size: 22px; }}
  .svg-wrap {{ width: 100%; overflow-x: auto; margin-bottom: 22px; }}
  .svg-wrap:last-child {{ margin-bottom: 0; }}
  .svg-wrap svg {{ width: 100%; height: auto; display: block; }}
  /* Exam questions */
  .exam-head {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; border-bottom: 2px solid var(--ink); padding-bottom: 12px; margin-bottom: 16px; }}
  .exam-head h2 {{ margin: 0; font-size: 22px; }}
  .exam-badge {{ background: var(--vox); border: 1.5px solid var(--ink); border-radius: 6px; padding: 4px 9px; font: 800 11px/1 ui-monospace, Consolas, monospace; }}
  .exam-sub {{ display: flex; align-items: center; gap: 10px; margin: 24px 0 12px; }}
  .exam-sub h3 {{ margin: 0; font-size: 17px; }}
  .pill-dp {{ background: #FEE2E2; color: #991B1B; border: 1.5px solid #B91C1C; border-radius: 6px; padding: 3px 8px; font: 800 11px/1 ui-monospace, Consolas, monospace; }}
  .pill-ex {{ background: #DBEAFE; color: #1E3A8A; border: 1.5px solid #1D4ED8; border-radius: 6px; padding: 3px 8px; font: 800 11px/1 ui-monospace, Consolas, monospace; }}
  .dp-box {{ border: 2px solid #9B1C1C; border-radius: 12px; padding: 14px; background: #FFFDF8; display: flex; flex-direction: column; gap: 8px; }}
  .dp-err {{ background: #FEF2F2; border: 1px solid #FECACA; border-radius: 8px; padding: 10px 12px; font-size: 13.8px; color: #7F1D1D; }}
  .q-card {{ background: #FFFDF8; border: 1.5px solid var(--ink); border-radius: 12px; padding: 16px 18px; margin-bottom: 14px; }}
  .q-kicker {{ font: 800 11px/1 ui-monospace, Consolas, monospace; color: var(--muted); margin-bottom: 6px; }}
  .q-stem {{ font-weight: 800; font-size: 15.5px; margin-bottom: 10px; }}
  .q-opt {{ display: flex; align-items: flex-start; gap: 10px; padding: 9px 11px; border-radius: 8px; margin-bottom: 7px; font-size: 13.6px; }}
  .opt-ok {{ background: #F0FDF4; border: 1.5px solid #16A34A; }}
  .opt-bad {{ background: #FEF2F2; border: 1.5px solid #DC2626; }}
  .opt-tag {{ font: 800 10px/1 ui-monospace, Consolas, monospace; padding: 3px 6px; border-radius: 4px; flex-shrink: 0; margin-top: 2px; }}
  .opt-ok .opt-tag {{ background: #16A34A; color: #FFF; }}
  .opt-bad .opt-tag {{ background: #DC2626; color: #FFF; }}
  .opt-why {{ margin-top: 3px; color: #3F3D38; font-size: 13px; }}
  .open-card {{ background: #FAF5FF; border: 2px solid #6B21A8; border-radius: 12px; padding: 16px 18px; margin-bottom: 14px; }}
  .open-kicker {{ font: 800 11px/1 ui-monospace, Consolas, monospace; color: #6B21A8; margin-bottom: 6px; }}
  .open-ans {{ font-size: 14px; line-height: 1.58; color: #1E1D1B; }}
  /* Laws */
  .law-item {{ margin-bottom: 18px; }}
  .law-item h3 {{ margin: 0 0 6px; font-size: 15.5px; color: var(--navy); }}
  .law-quote {{ margin: 0; padding: 12px 16px; background: #FFFDF8; border-left: 4px solid var(--ink); border-radius: 6px; font-family: Georgia, serif; font-size: 14.2px; line-height: 1.6; }}
  @media print {{ header.sp-topbar {{ display: none !important; }} body {{ background: #FFF; }} .article-card, .schema-card, .exam-card, .laws-card {{ box-shadow: none; break-inside: avoid; }} }}
</style>
</head>
<body>
<header class="sp-topbar">
  <div class="sp-nav-row">
    <nav class="sp-nav-links" aria-label="Hoofdnavigatie"><a class="sp-brand" href="START_HIER.html">THEMISYNAPSE</a></nav>
  </div>
  <div class="sp-sub-row">
    <div style="font-size:12px;color:#57534E;font-weight:600;">{htmllib.escape(sub_label)}</div>
    <div class="ctrl-group">{dl_btn}<button class="ctrl-btn" onclick="window.print()">Print</button></div>
  </div>
</header>
<main class="wrap">
  <article class="article-card">
    <div class="kicker">{htmllib.escape(kicker)}</div>
    <h1>{htmllib.escape(title)}</h1>
    <p class="lead">{fmt_inline(lead)}</p>
    {meta_html}
    {"".join(sec_html)}
  </article>
  <section class="schema-card" id="schema">
    <h2>{htmllib.escape(schema_title)}</h2>
    {svg_blocks}
  </section>
  {exam_html}
  {laws_html}
</main>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build an Editorial Vox Schema Page (+ optional A4 PDF).")
    ap.add_argument("--spec", type=Path, required=True, help="JSON specification for the schema page")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML path")
    ap.add_argument("--wet-dir", type=Path, default=None, help="Optional local wetgeving/ directory")
    ap.add_argument("--pdf", type=Path, default=None, help="Optional output A4 PDF path (requires playwright)")
    args = ap.parse_args()

    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    html_out = build_schema_html(spec, wet_dir=args.wet_dir)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html_out, encoding="utf-8")
    print(f"SCHEMA_PAGE_BUILT: {args.out} ({len(html_out):,} chars)")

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
        print(f"SCHEMA_PDF_BUILT: {args.pdf} ({args.pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
