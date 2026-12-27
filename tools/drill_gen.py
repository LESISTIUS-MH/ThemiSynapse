"""ThemiSynapse — 100% Offline Examen-Simulator & Flashcards Drill Generator.

Generates an interactive Editorial Vox exam drill page with:
- Mode 1: Meerkeuze Examen-Simulator (instant green/red feedback + legal explanation + statute chips)
- Mode 2: Active-Recall Flashcards (flip + 'Gekend / Nog oefenen' mastery tracking)
- Category filters, shuffle, score counter (`tabular-nums`), and `localStorage` persistence.

Usage:
    python tools/drill_gen.py --spec drill_spec.json --out 11_EXAMEN_DRILL.html
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
from pathlib import Path


def build_drill_html(spec: dict) -> str:
    title = spec.get("title", "Examen-Simulator & Actualiteit-Drill")
    course = spec.get("course", "ThemiSynapse")
    storage_key = spec.get("storage_key", "themisynapse_drill_v1")
    data_json = json.dumps(spec, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — {htmllib.escape(course)}</title>
<style>
  :root {{ --paper:#EFECE4; --card:#FAF7F0; --ink:#141413; --muted:#57534E; --vox:#FFF200; --ok:#15803D; --bad:#B91C1C; }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--paper); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; }}
  header.sp-topbar {{ position:sticky; top:0; z-index:80; background:rgba(250,247,240,0.96); border-bottom:1.5px solid var(--ink); }}
  .sp-nav-row {{ max-width:1280px; margin:0 auto; padding:6px 12px; display:flex; align-items:center; justify-content:space-between; gap:8px; }}
  .sp-nav-links {{ display:flex; align-items:center; gap:4px; flex-wrap:nowrap; overflow-x:auto; }}
  .sp-brand {{ text-decoration:none; color:var(--ink); font-weight:800; font-size:11px; background:var(--vox); padding:5.5px 8px; border-radius:6px; border:1.5px solid var(--ink); white-space:nowrap; }}
  .sp-pill {{ text-decoration:none; color:var(--muted); font:600 11.2px/1 sans-serif; padding:5.5px 7px; border-radius:6px; border:1px solid rgba(20,20,19,0.14); background:#FFFDF8; white-space:nowrap; }}
  .sp-pill.active {{ background:var(--ink); color:#FFFDF8; border-color:var(--ink); }}
  main {{ max-width:960px; margin:24px auto 64px; padding:0 18px; display:flex; flex-direction:column; gap:18px; }}
  .hero {{ background:var(--card); border:2px solid var(--ink); border-radius:16px; padding:22px 26px; box-shadow:5px 5px 0 var(--ink); display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:14px; }}
  .hero h1 {{ margin:0 0 4px; font-size:24px; }}
  .hero p {{ margin:0; font-size:13.5px; color:var(--muted); }}
  .stats {{ display:flex; gap:8px; align-items:center; font:800 12px/1 ui-monospace,Consolas,monospace; font-variant-numeric:tabular-nums; }}
  .stat-pill {{ background:#FFFDF8; border:1.5px solid var(--ink); border-radius:8px; padding:7px 10px; }}
  .stat-pill.hi {{ background:var(--vox); }}
  .toolbar {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:10px; }}
  .seg {{ display:inline-flex; gap:4px; background:#E7E2D6; border:1.5px solid var(--ink); border-radius:9px; padding:3px; }}
  .btn {{ border:1.5px solid rgba(20,20,19,0.24); background:#FFFDF8; color:var(--ink); border-radius:7px; padding:6px 11px; font:700 12px/1 sans-serif; cursor:pointer; white-space:nowrap; }}
  .btn.active {{ background:var(--ink); color:var(--vox); border-color:var(--ink); }}
  .btn:hover {{ border-color:var(--ink); }}
  .cats {{ display:flex; flex-wrap:wrap; gap:6px; }}
  .stage {{ background:var(--card); border:2px solid var(--ink); border-radius:16px; padding:24px 28px; box-shadow:5px 5px 0 var(--ink); }}
  .q-meta {{ display:flex; justify-content:space-between; align-items:center; gap:8px; margin-bottom:10px; font:800 11px/1 ui-monospace,Consolas,monospace; color:var(--muted); }}
  .q-stem {{ font-size:18px; font-weight:800; line-height:1.4; margin-bottom:16px; }}
  .opts {{ display:flex; flex-direction:column; gap:9px; }}
  .opt {{ text-align:left; width:100%; background:#FFFDF8; border:1.5px solid rgba(20,20,19,0.28); border-radius:10px; padding:12px 14px; font-size:14.5px; cursor:pointer; line-height:1.45; }}
  .opt:hover:not(:disabled) {{ border-color:var(--ink); background:#F5F1E6; }}
  .opt.ok {{ background:#F0FDF4; border-color:var(--ok); color:#14532D; font-weight:700; }}
  .opt.bad {{ background:#FEF2F2; border-color:var(--bad); color:#7F1D1D; }}
  .expl {{ margin-top:16px; padding:14px 16px; border-radius:10px; border:1.5px solid var(--ink); background:#FFFDF8; font-size:14px; line-height:1.55; display:none; }}
  .expl.show {{ display:block; }}
  .chips {{ display:flex; flex-wrap:wrap; gap:5px; margin-top:8px; }}
  .chip {{ font:700 11px/1 ui-monospace,Consolas,monospace; background:#F4EFE2; border:1px solid rgba(20,20,19,0.22); border-radius:5px; padding:3px 7px; }}
  .nav-foot {{ display:flex; justify-content:space-between; align-items:center; margin-top:18px; padding-top:14px; border-top:1px solid rgba(20,20,19,0.14); }}
  .fc-box {{ min-height:220px; display:flex; flex-direction:column; justify-content:center; align-items:center; text-align:center; padding:24px; background:#FFFDF8; border:2px dashed rgba(20,20,19,0.3); border-radius:12px; cursor:pointer; }}
  .fc-q {{ font-size:19px; font-weight:800; max-width:62ch; }}
  .fc-a {{ margin-top:16px; padding-top:16px; border-top:1.5px solid rgba(20,20,19,0.14); font-size:15px; line-height:1.55; max-width:64ch; display:none; }}
  .fc-a.show {{ display:block; }}
</style>
</head>
<body>
<header class="sp-topbar">
  <div class="sp-nav-row"><nav class="sp-nav-links" aria-label="Hoofdnavigatie"><a class="sp-brand" href="START_HIER.html">THEMISYNAPSE</a></nav></div>
</header>
<main>
  <section class="hero">
    <div><h1>{htmllib.escape(title)}</h1><p>{htmllib.escape(course)} · 100% Offline Active Recall</p></div>
    <div class="stats">
      <span class="stat-pill hi" id="st-score">Score: 0/0</span>
      <span class="stat-pill" id="st-master">Gekend: 0</span>
      <button class="btn" id="btn-reset">Reset</button>
    </div>
  </section>
  <div class="toolbar">
    <div class="seg">
      <button class="btn active" id="m-mcq">Meerkeuze</button>
      <button class="btn" id="m-fc">Flashcards</button>
    </div>
    <div class="cats" id="cat-bar"></div>
  </div>
  <section class="stage" id="stage"></section>
</main>
<script type="application/json" id="drill-data">{data_json}</script>
<script>
(function() {{
  const SPEC = JSON.parse(document.getElementById('drill-data').textContent);
  const KEY = {json.dumps(storage_key)};
  const MCQS = SPEC.mcqs || [];
  const FCS = SPEC.flashcards || [];
  let mode = 'mcq', cat = 'ALL', idx = 0;
  let state = {{ answered: {{}}, mastered: {{}} }};
  try {{ const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s) state = s; }} catch(_) {{}}
  const save = () => {{ try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch(_) {{}} }};

  const stage = document.getElementById('stage');
  const catBar = document.getElementById('cat-bar');
  const stScore = document.getElementById('st-score');
  const stMaster = document.getElementById('st-master');

  function currentList() {{
    const src = mode === 'mcq' ? MCQS : FCS;
    return cat === 'ALL' ? src : src.filter(x => x.cat === cat);
  }}
  function updateStats() {{
    const vals = Object.values(state.answered);
    const ok = vals.filter(Boolean).length;
    stScore.textContent = `Score: ${{ok}}/${{vals.length}}`;
    stMaster.textContent = `Gekend: ${{Object.values(state.mastered).filter(Boolean).length}}/${{FCS.length}}`;
  }}
  function renderCats() {{
    const src = mode === 'mcq' ? MCQS : FCS;
    const cats = ['ALL', ...new Set(src.map(x => x.cat).filter(Boolean))];
    catBar.innerHTML = cats.map(c => `<button class="btn ${{c===cat?'active':''}}" data-c="${{c}}">${{c==='ALL'?'Alles':c}}</button>`).join('');
    catBar.querySelectorAll('button').forEach(b => b.onclick = () => {{ cat = b.dataset.c; idx = 0; renderCats(); render(); }});
  }}
  function render() {{
    updateStats();
    const list = currentList();
    if (!list.length) {{ stage.innerHTML = '<p>Geen items in deze categorie.</p>'; return; }}
    idx = ((idx % list.length) + list.length) % list.length;
    const it = list[idx];
    if (mode === 'mcq') {{
      const opts = it.options.map((o, i) => `<button class="opt" data-i="${{i}}">${{o}}</button>`).join('');
      const chips = (it.arts || []).map(a => `<span class="chip">§ ${{a}}</span>`).join('');
      stage.innerHTML =
        `<div class="q-meta"><span>${{it.cat || 'EXAMEN'}} · Vraag ${{idx+1}}/${{list.length}}</span><span>${{it.tag || ''}}</span></div>` +
        `<div class="q-stem">${{it.q}}</div><div class="opts">${{opts}}</div>` +
        `<div class="expl" id="expl"><strong>Uitleg:</strong> ${{it.explanation || ''}}<div class="chips">${{chips}}</div></div>` +
        `<div class="nav-foot"><button class="btn" id="prev">← Vorige</button><button class="btn active" id="next">Volgende →</button></div>`;
      stage.querySelectorAll('.opt').forEach(btn => btn.onclick = () => {{
        const pick = Number(btn.dataset.i);
        const correct = Number(it.answer);
        stage.querySelectorAll('.opt').forEach((b, j) => {{
          b.disabled = true;
          if (j === correct) b.classList.add('ok');
          else if (j === pick) b.classList.add('bad');
        }});
        state.answered[it.id || ('q'+idx)] = (pick === correct);
        save(); updateStats();
        document.getElementById('expl').classList.add('show');
      }});
    }} else {{
      const chips = (it.arts || []).map(a => `<span class="chip">§ ${{a}}</span>`).join('');
      stage.innerHTML =
        `<div class="q-meta"><span>${{it.cat || 'FLASHCARD'}} · Kaart ${{idx+1}}/${{list.length}}</span><span>Klik kaart om om te draaien</span></div>` +
        `<div class="fc-box" id="fc-box"><div class="fc-q">${{it.front}}</div><div class="fc-a" id="fc-a">${{it.back}}<div class="chips" style="justify-content:center">${{chips}}</div></div></div>` +
        `<div class="nav-foot"><button class="btn" id="prev">← Vorige</button><div style="display:flex;gap:6px"><button class="btn" id="fc-no">Nog oefenen</button><button class="btn active" id="fc-ok">✓ Gekend</button></div><button class="btn" id="next">Volgende →</button></div>`;
      document.getElementById('fc-box').onclick = () => document.getElementById('fc-a').classList.toggle('show');
      document.getElementById('fc-ok').onclick = () => {{ state.mastered[it.id || ('f'+idx)] = true; save(); idx++; render(); }};
      document.getElementById('fc-no').onclick = () => {{ state.mastered[it.id || ('f'+idx)] = false; save(); idx++; render(); }};
    }}
    document.getElementById('prev').onclick = () => {{ idx--; render(); }};
    document.getElementById('next').onclick = () => {{ idx++; render(); }};
  }}
  document.getElementById('m-mcq').onclick = () => {{ mode='mcq'; cat='ALL'; idx=0; document.getElementById('m-mcq').classList.add('active'); document.getElementById('m-fc').classList.remove('active'); renderCats(); render(); }};
  document.getElementById('m-fc').onclick = () => {{ mode='fc'; cat='ALL'; idx=0; document.getElementById('m-fc').classList.add('active'); document.getElementById('m-mcq').classList.remove('active'); renderCats(); render(); }};
  document.getElementById('btn-reset').onclick = () => {{ state = {{ answered:{{}}, mastered:{{}} }}; save(); render(); }};
  renderCats(); render();
}})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Build an offline MCQ + Flashcards Drill HTML.")
    ap.add_argument("--spec", type=Path, required=True, help="Path to drill_spec.json")
    ap.add_argument("--out", type=Path, required=True, help="Output HTML path")
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    out_html = build_drill_html(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(out_html, encoding="utf-8")
    print(f"DRILL_BUILT: {args.out} ({len(out_html):,} chars, {len(spec.get('mcqs', []))} MCQs, {len(spec.get('flashcards', []))} flashcards)")


if __name__ == "__main__":
    main()
