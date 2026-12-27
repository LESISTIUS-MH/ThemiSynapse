"""ThemiSynapse — 100% Offline Praktische Proef / Vind-de-Fouten Akten-Trainer Generator.

Generates an interactive legal-document error-spotting trainer where students click
suspicious clauses inside realistic procedural documents (akten/vonnissen/contracten):
- Real legal errors highlight in crimson + reveal statutory rule & correction
- Distractor clauses highlight in green ('Correct! Geen fout.')
- Live progress bar (`0/N` errors found across all documents) persisted in `localStorage`
- Hint button & 'Toon alle antwoorden' toggle for rapid pre-exam review.

Usage:
    python tools/akte_trainer_gen.py --spec akten_spec.json --out 12_AKTEN_TRAINER.html
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
from pathlib import Path


def build_akte_trainer_html(spec: dict) -> str:
    title = spec.get("title", "Praktische Proef — Vind-de-Fouten Akten-Trainer")
    course = spec.get("course", "ThemiSynapse")
    storage_key = spec.get("storage_key", "themisynapse_akten_v1")
    data_json = json.dumps(spec, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — {htmllib.escape(course)}</title>
<style>
  :root {{ --paper:#EFECE4; --card:#FAF7F0; --ink:#141413; --muted:#57534E; --vox:#FFF200; --err:#B91C1C; --ok:#15803D; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; }}
  header.sp-topbar {{ position:sticky; top:0; z-index:80; background:rgba(250,247,240,0.96); border-bottom:1.5px solid var(--ink); }}
  .sp-nav-row {{ max-width:1280px; margin:0 auto; padding:6px 12px; display:flex; align-items:center; gap:6px; }}
  .sp-nav-links {{ display:flex; align-items:center; gap:4px; flex-wrap:nowrap; overflow-x:auto; }}
  .sp-brand {{ text-decoration:none; color:var(--ink); font-weight:800; font-size:11px; background:var(--vox); padding:5.5px 8px; border-radius:6px; border:1.5px solid var(--ink); white-space:nowrap; }}
  .sp-pill {{ text-decoration:none; color:var(--muted); font:600 11.2px/1 sans-serif; padding:5.5px 7px; border-radius:6px; border:1px solid rgba(20,20,19,0.14); background:#FFFDF8; white-space:nowrap; }}
  .sp-pill.active {{ background:var(--ink); color:#FFFDF8; border-color:var(--ink); }}
  main {{ max-width:1160px; margin:22px auto 64px; padding:0 18px; display:flex; flex-direction:column; gap:18px; }}
  .hero {{ background:var(--card); border:2px solid var(--ink); border-radius:16px; padding:20px 24px; box-shadow:5px 5px 0 var(--ink); display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:12px; }}
  .hero h1 {{ margin:0 0 4px; font-size:23px; }}
  .hero p {{ margin:0; font-size:13.5px; color:var(--muted); }}
  .prog {{ font:800 12.5px/1 ui-monospace,Consolas,monospace; background:var(--vox); border:1.5px solid var(--ink); border-radius:8px; padding:8px 12px; font-variant-numeric:tabular-nums; }}
  .tabs {{ display:flex; flex-wrap:wrap; gap:8px; }}
  .btn {{ border:1.5px solid rgba(20,20,19,0.28); background:#FFFDF8; color:var(--ink); border-radius:8px; padding:7px 12px; font:700 12.5px/1 sans-serif; cursor:pointer; }}
  .btn.active {{ background:var(--ink); color:var(--vox); border-color:var(--ink); }}
  .grid {{ display:grid; grid-template-columns:1.25fr 0.95fr; gap:18px; align-items:start; }}
  @media (max-width:900px) {{ .grid {{ grid-template-columns:1fr; }} }}
  .akte-doc {{ background:#FFFDF8; border:2px solid var(--ink); border-radius:14px; padding:26px 28px; box-shadow:5px 5px 0 var(--ink); font-family:Georgia,serif; font-size:15.5px; line-height:1.78; }}
  .akte-doc h2 {{ font-family:system-ui,sans-serif; margin:0 0 12px; font-size:18px; border-bottom:2px solid var(--ink); padding-bottom:8px; }}
  .clause {{ cursor:pointer; padding:1px 4px; border-radius:4px; border-bottom:1.5px dashed rgba(20,20,19,0.32); transition:background 0.12s; }}
  .clause:hover {{ background:rgba(255,242,0,0.45); }}
  .clause.found-err {{ background:#FEE2E2; border-bottom:2px solid var(--err); color:#7F1D1D; font-weight:700; }}
  .clause.found-ok {{ background:#DCFCE7; border-bottom:2px solid var(--ok); color:#14532D; }}
  .side {{ background:var(--card); border:2px solid var(--ink); border-radius:14px; padding:18px 20px; box-shadow:5px 5px 0 var(--ink); display:flex; flex-direction:column; gap:12px; }}
  .side-head {{ display:flex; justify-content:space-between; align-items:center; gap:8px; }}
  .side h3 {{ margin:0; font-size:16px; }}
  .log-item {{ padding:10px 12px; border-radius:9px; font-size:13.2px; line-height:1.48; }}
  .log-err {{ background:#FEF2F2; border:1.5px solid var(--err); }}
  .log-ok {{ background:#F0FDF4; border:1.5px solid var(--ok); }}
  .art {{ display:inline-block; margin-top:4px; font:700 10.5px/1 ui-monospace,Consolas,monospace; background:#F4EFE2; border:1px solid rgba(20,20,19,0.22); border-radius:4px; padding:2px 6px; }}
</style>
</head>
<body>
<header class="sp-topbar">
  <div class="sp-nav-row"><nav class="sp-nav-links" aria-label="Hoofdnavigatie"><a class="sp-brand" href="START_HIER.html">THEMISYNAPSE</a></nav></div>
</header>
<main>
  <section class="hero">
    <div><h1>{htmllib.escape(title)}</h1><p>Klik op verdachte passages in de akte om alle juridische fouten op te sporen.</p></div>
    <div style="display:flex;gap:8px;align-items:center;">
      <span class="prog" id="tot-prog">0 / 0 fouten gevonden</span>
      <button class="btn" id="btn-reveal">Toon antwoorden</button>
      <button class="btn" id="btn-reset">Reset</button>
    </div>
  </section>
  <div class="tabs" id="akte-tabs"></div>
  <div class="grid">
    <article class="akte-doc" id="akte-doc"></article>
    <aside class="side">
      <div class="side-head"><h3 id="side-title">Gevonden fouten</h3><span id="akte-count" style="font:800 12px/1 ui-monospace,monospace;"></span></div>
      <div id="log-list"></div>
    </aside>
  </div>
</main>
<script type="application/json" id="akten-data">{data_json}</script>
<script>
(function() {{
  const SPEC = JSON.parse(document.getElementById('akten-data').textContent);
  const KEY = {json.dumps(storage_key)};
  const AKTEN = SPEC.akten || [];
  let cur = 0;
  let found = {{}};
  try {{ found = JSON.parse(localStorage.getItem(KEY) || '{{}}'); }} catch(_) {{}}
  const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(found)); }} catch(_) {{}} }};

  const tabs = document.getElementById('akte-tabs');
  const docEl = document.getElementById('akte-doc');
  const logEl = document.getElementById('log-list');
  const totProg = document.getElementById('tot-prog');
  const akteCnt = document.getElementById('akte-count');

  function totalStats() {{
    let total = 0, hit = 0;
    AKTEN.forEach(a => (a.segments || []).forEach(s => {{
      if (s.is_error) {{ total++; if (found[s.id]) hit++; }}
    }}));
    totProg.textContent = `${{hit}} / ${{total}} fouten gevonden`;
  }}

  function render() {{
    totalStats();
    tabs.innerHTML = AKTEN.map((a, i) => `<button class="btn ${{i===cur?'active':''}}" data-i="${{i}}">${{a.title}}</button>`).join('');
    tabs.querySelectorAll('button').forEach(b => b.onclick = () => {{ cur = Number(b.dataset.i); render(); }});

    const a = AKTEN[cur];
    if (!a) return;
    let body = `<h2>${{a.title}}</h2><p>`;
    (a.segments || []).forEach(s => {{
      if (!s.clickable) {{ body += s.text; return; }}
      let cls = 'clause';
      if (found[s.id]) cls += s.is_error ? ' found-err' : ' found-ok';
      body += `<span class="${{cls}}" data-id="${{s.id}}" role="button" tabindex="0">${{s.text}}</span>`;
    }});
    body += '</p>';
    docEl.innerHTML = body;

    docEl.querySelectorAll('.clause').forEach(el => {{
      const click = () => {{ found[el.dataset.id] = true; save(); render(); }};
      el.onclick = click;
      el.onkeydown = (e) => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); click(); }} }};
    }});

    const errs = (a.segments || []).filter(s => s.is_error);
    const hitErrs = errs.filter(s => found[s.id]);
    akteCnt.textContent = `${{hitErrs.length}}/${{errs.length}}`;
    const clicked = (a.segments || []).filter(s => s.clickable && found[s.id]);
    logEl.innerHTML = clicked.length
      ? clicked.map(s =>
          `<div class="log-item ${{s.is_error ? 'log-err' : 'log-ok'}}">` +
          `<strong>${{s.is_error ? '✕ FOUT: ' : '✓ CORRECT: '}}${{s.label || s.text}}</strong><br/>` +
          `${{s.explanation || ''}}` +
          (s.art ? `<br/><span class="art">§ ${{s.art}}</span>` : '') +
          `</div>`
        ).join('')
      : '<p style="font-size:13px;color:#57534E;margin:0;">Klik op een onderstreepte passage links om te testen of er een fout in zit.</p>';
  }}

  document.getElementById('btn-reveal').onclick = () => {{
    (AKTEN[cur]?.segments || []).forEach(s => {{ if (s.is_error) found[s.id] = true; }});
    save(); render();
  }};
  document.getElementById('btn-reset').onclick = () => {{ found = {{}}; save(); render(); }};
  render();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build an offline Vind-de-Fouten Akten-Trainer HTML.")
    ap.add_argument("--spec", type=Path, required=True, help="Path to akten_spec.json")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML path")
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    html_out = build_akte_trainer_html(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html_out, encoding="utf-8")
    print(f"AKTE_TRAINER_BUILT: {args.out} ({len(html_out):,} chars, {len(spec.get('akten', []))} akten)")


if __name__ == "__main__":
    main()
