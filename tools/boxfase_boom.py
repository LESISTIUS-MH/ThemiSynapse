"""ThemiSynapse — Generic BoxFase × Collapsible Decimal Tree Compiler.

Compiles ANY course's `boxfase_boom.json` into a 100% offline, standalone
interactive HTML board where:
- Every BoxFase block contains its own collapsible decimal tree (1. -> 1.1 -> 1.1.1)
  with ZERO checkboxes and ZERO internal scrollbars (`overflow: visible`).
- Unfolding or collapsing any subpart dynamically grows/shrinks that box AND
  re-aligns all sibling/adjacent boxes according to the 4 BoxFase spatial laws:
    1. Left -> Right: prerequisite -> follow-up (aligned top & bottom main rails)
    2. Stacked inside same column/rail: parallel/alternative tracks (e.g. top + bottom-pair)
    3. Below main band: optional/accessory side-track (never stretches downstream main boxes)
    4. Hover-only non-adjacent jump connectors (zero lines at rest, dynamically re-routed)

JSON input schema:
{
  "title": "Course Name — BoxFase Boom",
  "brand": "THEMISYNAPSE · BOXFASE BOOM",
  "phases": [{"color": "base", "hex": "#FCFBF7", "label": "Fundering"}, ...],
  "layout": {
    "gap": 16,
    "y_top": 110,
    "columns": [
      {"type": "span_all", "id": "H1", "w": 400},
      {"type": "main_plus_below", "main": "H2", "below": "H3", "w": 420},
      {"type": "split_top_bottom_pair", "top": "H4", "bl": "H5", "br": "H6", "w_sub": 352},
      {"type": "main", "id": "H7", "w": 390}
    ]
  },
  "blocks": [
    {
      "id": "H1", "code": "1.", "title": "...", "phase": "...", "color": "base", "rec": "...",
      "prev": [], "next": ["H2"],
      "why_after": [{"id": "START", "text": "..."}],
      "why_before": [{"id": "H2", "pos": "vóór", "text": "..."}],
      "tree": [{"n": "1.1", "t": "...", "ts": "00:00", "note": "...", "arts": ["art. 1"], "c": [...]}]
    }
  ],
  "jumps": [
    {"from": "H3", "to": "H5", "route": "right_to_bottom", "slot": 0, "label": "..."},
    {"from": "H5", "to": "H7", "route": "bottom_u", "label": "..."},
    {"from": "H8", "to": "H10", "route": "top_u", "label": "..."}
  ]
}

Usage:
    python tools/boxfase_boom.py --spec boxfase_boom.json --out BOXFASE_BOOM.html
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
from pathlib import Path


def compile_boxfase_boom(spec: dict) -> str:
    title = spec.get("title", "ThemiSynapse — BoxFase × Uitklapbare Inhoudstafel")
    brand = spec.get("brand", "THEMISYNAPSE · BOXFASE BOOM")
    phases = spec.get("phases", [
        {"color": "base", "hex": "#FCFBF7", "label": "Fundering"},
        {"color": "yellow", "hex": "#FFF200", "label": "Fase 1"},
        {"color": "green", "hex": "#2E8B57", "label": "Fase 2"},
        {"color": "blue", "hex": "#3B6EA5", "label": "Fase 3"},
        {"color": "purple", "hex": "#7E3A8F", "label": "Fase 4"},
    ])
    leg_html = "".join(
        f'<span class="leg-item"><i class="dot" style="background:{htmllib.escape(p["hex"])}"></i>{htmllib.escape(p["label"])}</span>'
        for p in phases
    )
    data_json = json.dumps(spec, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)}</title>
<style>
  :root {{
    --paper: #EFECE4; --card: #FAF7F0; --ink: #141413; --muted: #57534E;
    --vox: #FFF200; --jump: #C8232C;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden;
    background: var(--paper); color: var(--ink);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Inter, sans-serif;
  }}
  body {{ display: flex; flex-direction: column; }}
  header.bar {{
    flex-shrink: 0; z-index: 60; background: rgba(250, 247, 240, 0.96);
    border-bottom: 2px solid var(--ink); padding: 7px 14px;
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    flex-wrap: nowrap; overflow-x: auto;
  }}
  .bar-group {{ display: flex; align-items: center; gap: 6px; flex-shrink: 0; }}
  .brand {{
    background: var(--vox); color: var(--ink); border: 1.5px solid var(--ink);
    border-radius: 7px; padding: 5px 9px;
    font: 900 11.5px/1 system-ui, sans-serif; letter-spacing: 0.04em; text-transform: uppercase;
    white-space: nowrap;
  }}
  .tbtn {{
    background: #FFFDF8; color: var(--ink); border: 1.5px solid rgba(20,20,19,0.28);
    border-radius: 7px; padding: 5.5px 9px; cursor: pointer;
    font: 700 11.5px/1 system-ui, sans-serif; white-space: nowrap;
  }}
  .tbtn:hover {{ background: #F4EFE3; border-color: var(--ink); }}
  .tbtn.active {{ background: var(--ink); color: var(--vox); border-color: var(--ink); }}
  .tbtn.skip-on {{ background: #FEF2F2; color: #991B1B; border-color: #B91C1C; }}
  .search-wrap {{ position: relative; display: flex; align-items: center; }}
  #q {{
    width: 245px; padding: 5.5px 62px 5.5px 10px;
    border: 1.5px solid rgba(20,20,19,0.32); border-radius: 7px;
    background: #FFFDF8; color: var(--ink); font: 500 12.2px/1.2 system-ui, sans-serif;
  }}
  #q:focus {{ outline: none; border-color: var(--ink); box-shadow: 0 0 0 2px rgba(255,242,0,0.65); }}
  #q-count {{
    position: absolute; right: 7px; font: 700 10.5px/1 ui-monospace, Consolas, monospace;
    color: var(--muted); font-variant-numeric: tabular-nums; pointer-events: none;
  }}
  #zoom-pct {{
    font: 700 11.5px/1 ui-monospace, Consolas, monospace;
    min-width: 42px; text-align: center; font-variant-numeric: tabular-nums;
  }}
  .subbar {{
    flex-shrink: 0; z-index: 50; background: #F6F3EB;
    border-bottom: 1px solid rgba(20,20,19,0.14); padding: 5px 14px;
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    font-size: 11.5px; color: var(--muted);
  }}
  .leg {{ display: flex; align-items: center; gap: 12px; flex-wrap: nowrap; overflow-x: auto; }}
  .leg-item {{ display: inline-flex; align-items: center; gap: 5px; font-weight: 700; color: var(--ink); white-space: nowrap; }}
  .dot {{ width: 11px; height: 11px; border-radius: 3px; border: 1.5px solid var(--ink); display: inline-block; }}
  .hint-txt {{ font-family: ui-monospace, Consolas, monospace; font-size: 11px; white-space: nowrap; }}
  #viewport {{
    flex: 1; min-height: 0; position: relative; overflow: hidden; cursor: grab;
    background-color: var(--paper);
    background-image: radial-gradient(rgba(20,20,19,0.10) 1.25px, transparent 1.25px);
    background-size: 26px 26px;
  }}
  #viewport.panning {{ cursor: grabbing; }}
  #world {{ position: absolute; left: 0; top: 0; transform-origin: 0 0; will-change: transform; }}
  .bf-box {{
    position: absolute; display: flex; flex-direction: column;
    border: 2.5px solid var(--ink); border-radius: 14px;
    background: #FCFBF7; box-shadow: 5px 5px 0 var(--ink); overflow: hidden;
    transition: opacity 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
  }}
  .bf-box.c-base   {{ background: #FCFBF7; }}
  .bf-box.c-yellow {{ background: #FFFDF0; }}
  .bf-box.c-green  {{ background: #F5FBF7; }}
  .bf-box.c-blue   {{ background: #F4F8FC; }}
  .bf-box.c-purple {{ background: #FAF5FC; }}
  .bf-box.is-dim {{ opacity: 0.24; }}
  .bf-box.is-rel {{ border-style: dashed; border-width: 3px; box-shadow: 0 0 0 2px #FFFDF8, 5px 5px 0 var(--ink); }}
  .bf-box.is-active {{ border-color: var(--jump); border-width: 3px; box-shadow: 0 0 0 3px rgba(200,35,44,0.22), 6px 6px 0 var(--ink); z-index: 15; }}
  .bf-box.has-match {{ border-color: #B45309; box-shadow: 0 0 0 3px var(--vox), 6px 6px 0 var(--ink); }}
  .bf-head {{
    flex-shrink: 0; padding: 11px 13px 10px; border-bottom: 2px solid var(--ink);
    display: flex; align-items: flex-start; justify-content: space-between; gap: 8px;
    cursor: pointer; user-select: none;
  }}
  .c-base   .bf-head {{ background: #F5F2E8; color: var(--ink); }}
  .c-yellow .bf-head {{ background: #FFF200; color: var(--ink); }}
  .c-green  .bf-head {{ background: #2E8B57; color: #FFFFFF; }}
  .c-blue   .bf-head {{ background: #3B6EA5; color: #FFFFFF; }}
  .c-purple .bf-head {{ background: #7E3A8F; color: #FFFFFF; }}
  .bf-title-wrap {{ min-width: 0; }}
  .bf-h1 {{ font-size: 16.5px; font-weight: 900; line-height: 1.18; display: flex; align-items: baseline; gap: 6px; }}
  .bf-code {{ font-family: ui-monospace, Consolas, monospace; font-size: 15px; font-weight: 900; opacity: 0.92; }}
  .bf-rec {{ margin-top: 3px; font: 600 10.8px/1.2 ui-monospace, Consolas, monospace; opacity: 0.82; }}
  .bf-head-acts {{ display: flex; align-items: center; gap: 4px; flex-shrink: 0; }}
  .mini-btn {{
    border: 1.5px solid currentColor; background: rgba(255,255,255,0.22); color: inherit;
    border-radius: 5px; padding: 3px 6px; cursor: pointer; font: 800 10.5px/1 ui-monospace, Consolas, monospace;
  }}
  .bf-body {{ flex: 1 0 auto; overflow: visible; padding: 10px 11px 14px; }}
  .tree-list {{ list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; }}
  .tree-list .tree-list {{ margin: 5px 0 2px 13px; padding-left: 10px; border-left: 1.5px solid rgba(20,20,19,0.16); gap: 4px; }}
  .t-node {{ border-radius: 7px; }}
  .t-node.is-skip > .t-row {{ opacity: 0.58; }}
  .t-node.is-skip > .t-row .t-title {{ text-decoration: line-through; }}
  body.hide-skip .t-node.is-skip {{ display: none !important; }}
  .t-row {{ display: flex; align-items: flex-start; gap: 6px; padding: 4.5px 6px; border-radius: 6px; cursor: pointer; user-select: none; }}
  .t-row:hover {{ background: rgba(20,20,19,0.06); }}
  .t-node.leaf > .t-row {{ cursor: default; }}
  .t-caret {{ flex-shrink: 0; width: 15px; height: 18px; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 900; transition: transform 0.14s ease; }}
  .t-node.open > .t-row .t-caret {{ transform: rotate(90deg); }}
  .t-dot-leaf {{ flex-shrink: 0; width: 15px; height: 18px; display: inline-flex; align-items: center; justify-content: center; font-size: 10px; color: rgba(20,20,19,0.36); }}
  .t-content {{ flex: 1; min-width: 0; }}
  .t-head-line {{ display: block; line-height: 1.38; }}
  .t-num {{ font-family: ui-monospace, Consolas, monospace; font-size: 11.8px; font-weight: 800; color: var(--ink); font-variant-numeric: tabular-nums; margin-right: 5px; }}
  .t-title {{ font-size: 12.8px; font-weight: 700; color: var(--ink); overflow-wrap: break-word; margin-right: 5px; }}
  .t-node.lvl-1 > .t-row .t-title {{ font-size: 13.4px; font-weight: 800; }}
  .t-node.lvl-1 > .t-row {{ background: rgba(20,20,19,0.035); }}
  .t-ts {{ font-family: ui-monospace, Consolas, monospace; font-size: 10px; font-weight: 700; color: var(--muted); background: rgba(20,20,19,0.06); padding: 1px 5px; border-radius: 4px; white-space: nowrap; }}
  .t-skip-badge {{ font-family: ui-monospace, Consolas, monospace; font-size: 9.5px; font-weight: 800; color: #991B1B; background: #FEE2E2; border: 1px solid #FCA5A5; padding: 1px 5px; border-radius: 4px; white-space: nowrap; }}
  .t-note {{ margin-top: 3px; font-size: 11.8px; line-height: 1.46; color: #3F3D38; overflow-wrap: break-word; }}
  .t-arts {{ display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }}
  .art-chip {{ font-family: ui-monospace, Consolas, monospace; font-size: 10.2px; font-weight: 700; color: #292524; background: #F4EFE2; border: 1px solid rgba(20,20,19,0.22); border-radius: 4px; padding: 1px 5px; white-space: nowrap; }}
  .t-children {{ display: none; }}
  .t-node.open > .t-children {{ display: block; }}
  .t-node.match-direct > .t-row {{ background: rgba(255,242,0,0.34); outline: 1.5px solid #B45309; }}
  svg#jumps-svg {{ position: absolute; left: 0; top: 0; pointer-events: none; z-index: 30; overflow: visible; }}
  .j-group {{ opacity: 0; transition: opacity 0.14s ease; }}
  .j-group.show {{ opacity: 1; }}
  .j-path {{ fill: none; stroke: var(--jump); stroke-width: 3.4; stroke-dasharray: 10 7; stroke-linecap: round; }}
  .j-pill {{ fill: #FFFDF8; stroke: var(--jump); stroke-width: 2; }}
  .j-lbl {{ font-family: ui-monospace, Consolas, monospace; font-size: 12.5px; font-weight: 800; fill: #991B1B; }}
  footer.rel-dock {{
    flex-shrink: 0; z-index: 55; background: var(--card); border-top: 2px solid var(--ink);
    padding: 8px 16px; display: grid; grid-template-columns: 260px 1fr 1fr; gap: 14px;
    align-items: start; min-height: 66px; max-height: 118px; overflow-y: auto;
  }}
  .rd-col {{ min-width: 0; }}
  .rd-col + .rd-col {{ border-left: 1px solid rgba(20,20,19,0.14); padding-left: 14px; }}
  .rd-kick {{ font: 800 10.5px/1.2 ui-monospace, Consolas, monospace; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 4px; }}
  .rd-title {{ font-size: 14px; font-weight: 900; color: var(--ink); line-height: 1.25; }}
  .rd-sub {{ font-size: 11.5px; color: var(--muted); margin-top: 2px; }}
  .rd-row {{ display: flex; align-items: baseline; gap: 6px; font-size: 12px; line-height: 1.4; margin-bottom: 3px; }}
  .rd-chip {{ font: 800 10px/1 ui-monospace, Consolas, monospace; background: #FFFDF8; border: 1.5px solid var(--ink); border-radius: 4px; padding: 2px 5px; flex-shrink: 0; }}
  .rd-pos {{ font: 800 9.5px/1 ui-monospace, Consolas, monospace; color: var(--muted); text-transform: uppercase; flex-shrink: 0; }}
</style>
</head>
<body>
<header class="bar">
  <div class="bar-group">
    <span class="brand">{htmllib.escape(brand)}</span>
    <button type="button" class="tbtn active" id="btn-lvl1">Koppen (x.x)</button>
    <button type="button" class="tbtn" id="btn-lvl2">Subpunten</button>
    <button type="button" class="tbtn" id="btn-open-all">Alles open</button>
  </div>
  <div class="bar-group">
    <div class="search-wrap">
      <input id="q" type="search" placeholder="Zoek begrip, arrest of art.…" autocomplete="off" />
      <span id="q-count"></span>
    </div>
    <button type="button" class="tbtn" id="btn-skip">Verberg niet te kennen</button>
  </div>
  <div class="bar-group">
    <button type="button" class="tbtn" id="btn-fit">Passend (F)</button>
    <button type="button" class="tbtn" id="btn-zout" aria-label="Uitzoomen">−</button>
    <span id="zoom-pct">40%</span>
    <button type="button" class="tbtn" id="btn-zin" aria-label="Inzoomen">+</button>
  </div>
</header>
<div class="subbar">
  <div class="leg">{leg_html}</div>
  <span class="hint-txt">Sleep = pan · Scroll = zoom · Klik ⌖ / dubbelklik kop = focus · Esc = reset</span>
</div>
<main id="viewport">
  <div id="world">
    <svg id="jumps-svg" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <marker id="j-arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">
          <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="#C8232C" />
        </marker>
      </defs>
      <g id="jumps-layer"></g>
    </svg>
  </div>
</main>
<footer class="rel-dock" aria-live="polite">
  <div class="rd-col">
    <div class="rd-kick" id="rd-phase">OVERZICHT</div>
    <div class="rd-title" id="rd-title">Hover over een box voor relaties &amp; sprongen</div>
    <div class="rd-sub" id="rd-sub">Klik op ⌖ om op 100% in te zoomen.</div>
  </div>
  <div class="rd-col">
    <div class="rd-kick">← WAAROM NÁ</div>
    <div id="rd-after"><div class="rd-row"><span>Gedeelde lijnen tonen opvolging zonder spaghettipijlen.</span></div></div>
  </div>
  <div class="rd-col">
    <div class="rd-kick">→ WAAROM VÓÓR</div>
    <div id="rd-before"><div class="rd-row"><span>Niet-aangrenzende sprongen verschijnen als rode stippellijn bij hover.</span></div></div>
  </div>
</footer>
<script type="application/json" id="bf-boom-data">{data_json}</script>
<script>
(function() {{
  const SPEC = JSON.parse(document.getElementById('bf-boom-data').textContent);
  const BLOCKS = SPEC.blocks || [];
  const JUMPS = SPEC.jumps || [];
  const LAYOUT = SPEC.layout || {{}};
  const GAP = LAYOUT.gap || 16;
  const Y_TOP = LAYOUT.y_top || 110;
  const COLS = LAYOUT.columns || BLOCKS.map(b => ({{ type: 'main', id: b.id, w: b.w || 390 }}));
  const byId = Object.fromEntries(BLOCKS.map(b => [b.id, b]));

  const viewport = document.getElementById('viewport');
  const world = document.getElementById('world');
  const jumpsSvg = document.getElementById('jumps-svg');
  const jumpsLayer = document.getElementById('jumps-layer');
  const zoomPctEl = document.getElementById('zoom-pct');
  const qEl = document.getElementById('q');
  const qCountEl = document.getElementById('q-count');
  const ns = 'http://www.w3.org/2000/svg';

  function sEl(tag, attrs, txt) {{
    const n = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs || {{}})) n.setAttribute(k, String(v));
    if (txt) n.textContent = txt;
    return n;
  }}
  function esc(s) {{
    return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }}

  function buildNodeEl(item, level) {{
    const hasKids = Array.isArray(item.c) && item.c.length > 0;
    const li = document.createElement('li');
    li.className = `t-node lvl-${{level}} ${{hasKids ? 'branch' : 'leaf'}}${{item.skip ? ' is-skip' : ''}}`;
    li.dataset.level = String(level);
    li.dataset.search = [item.n, item.t, item.note || '', (item.arts || []).join(' '), item.rec || '', item.ts || ''].join(' ').toLowerCase();

    const row = document.createElement('div');
    row.className = 't-row';
    if (hasKids) {{ row.setAttribute('role', 'button'); row.setAttribute('tabindex', '0'); row.setAttribute('aria-expanded', 'false'); }}
    const ind = document.createElement('span');
    ind.className = hasKids ? 't-caret' : 't-dot-leaf';
    ind.textContent = hasKids ? '▸' : '•';
    row.appendChild(ind);

    const content = document.createElement('div');
    content.className = 't-content';
    const headLine = document.createElement('div');
    headLine.className = 't-head-line';
    headLine.innerHTML =
      `<span class="t-num">${{esc(item.n)}}</span>` +
      `<span class="t-title">${{esc(item.t)}}</span>` +
      (item.ts ? `<span class="t-ts">${{esc(item.rec ? item.rec + ' · ' + item.ts : item.ts)}}</span>` : '') +
      (item.skip ? `<span class="t-skip-badge">NIET TE KENNEN</span>` : '');
    content.appendChild(headLine);
    if (item.note) {{
      const noteEl = document.createElement('div'); noteEl.className = 't-note'; noteEl.textContent = item.note; content.appendChild(noteEl);
    }}
    if (item.arts && item.arts.length) {{
      const artsEl = document.createElement('div'); artsEl.className = 't-arts';
      item.arts.forEach(a => {{ const c = document.createElement('span'); c.className = 'art-chip'; c.textContent = '§ ' + a; artsEl.appendChild(c); }});
      content.appendChild(artsEl);
    }}
    row.appendChild(content);
    li.appendChild(row);

    if (hasKids) {{
      const chWrap = document.createElement('div'); chWrap.className = 't-children';
      const ul = document.createElement('ul'); ul.className = 'tree-list';
      item.c.forEach(child => ul.appendChild(buildNodeEl(child, level + 1)));
      chWrap.appendChild(ul); li.appendChild(chWrap);
      const toggle = (ev) => {{
        ev.stopPropagation();
        const isOpen = li.classList.toggle('open');
        row.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
        reflowBoard();
      }};
      row.addEventListener('click', toggle);
      row.addEventListener('keydown', (e) => {{ if (e.key === 'Enter' || e.key === ' ') {{ e.preventDefault(); toggle(e); }} }});
    }}
    return li;
  }}

  const boxEls = new Map();
  BLOCKS.forEach(b => {{
    const box = document.createElement('section');
    box.className = `bf-box c-${{b.color || 'base'}}`;
    box.dataset.id = b.id;
    const head = document.createElement('div'); head.className = 'bf-head';
    head.innerHTML =
      `<div class="bf-title-wrap">` +
        `<div class="bf-h1"><span class="bf-code">${{esc(b.code)}}</span><span>${{esc(b.title)}}</span></div>` +
        `<div class="bf-rec">${{esc(b.rec || '')}}</div>` +
      `</div>` +
      `<div class="bf-head-acts">` +
        `<button type="button" class="mini-btn btn-b-all" title="Alles in deze box uit-/inklappen">±</button>` +
        `<button type="button" class="mini-btn btn-b-focus" title="Zoom naar deze box (100%)">⌖</button>` +
      `</div>`;
    const body = document.createElement('div'); body.className = 'bf-body';
    const rootUl = document.createElement('ul'); rootUl.className = 'tree-list';
    (b.tree || []).forEach(item => rootUl.appendChild(buildNodeEl(item, 1)));
    body.appendChild(rootUl);
    box.appendChild(head); box.appendChild(body);
    world.appendChild(box);
    boxEls.set(b.id, box);

    box.addEventListener('mouseenter', () => setHover(b.id));
    box.addEventListener('mouseleave', () => setHover(null));
    head.querySelector('.btn-b-focus').addEventListener('click', (e) => {{ e.stopPropagation(); focusBox(b.id); }});
    head.addEventListener('dblclick', (e) => {{ e.stopPropagation(); focusBox(b.id); }});
    head.querySelector('.btn-b-all').addEventListener('click', (e) => {{
      e.stopPropagation();
      const br = [...box.querySelectorAll('.t-node.branch')];
      const anyClosed = br.some(n => !n.classList.contains('open'));
      br.forEach(n => {{ n.classList.toggle('open', anyClosed); n.querySelector(':scope > .t-row')?.setAttribute('aria-expanded', anyClosed ? 'true' : 'false'); }});
      reflowBoard();
    }});
  }});

  let boardW = 1600, boardH = 900, currentHover = null;
  const geom = {{}};
  const jumpEls = [];

  function assignWidthsAndX() {{
    let x = 40;
    const xMap = {{}};
    COLS.forEach(col => {{
      if (col.type === 'split_top_bottom_pair') {{
        const ws = col.w_sub || 352;
        const wTot = ws * 2 + GAP;
        xMap[col.top] = {{ x, w: wTot }};
        xMap[col.bl]  = {{ x, w: ws }};
        xMap[col.br]  = {{ x: x + ws + GAP, w: ws }};
        x += wTot + GAP;
      }} else if (col.type === 'main_plus_below') {{
        const w = col.w || 420;
        xMap[col.main]  = {{ x, w }};
        xMap[col.below] = {{ x, w }};
        x += w + GAP;
      }} else {{
        const w = col.w || 390;
        xMap[col.id] = {{ x, w }};
        x += w + GAP;
      }}
    }});
    boardW = x + 24;
    return xMap;
  }}

  function reflowBoard() {{
    const xMap = assignWidthsAndX();
    const nat = {{}};
    BLOCKS.forEach(b => {{
      const box = boxEls.get(b.id);
      box.style.width = xMap[b.id].w + 'px';
      box.style.height = 'auto';
      nat[b.id] = Math.ceil(box.offsetHeight);
    }});

    // Compute aligned main-band height across all columns
    let hMain = 360;
    COLS.forEach(col => {{
      if (col.type === 'main' || col.type === 'main_plus_below') {{
        const id = col.type === 'main' ? col.id : col.main;
        hMain = Math.max(hMain, nat[id] || 0);
      }} else if (col.type === 'split_top_bottom_pair') {{
        const hPair = Math.max(180, nat[col.top] || 0) + GAP + Math.max(180, nat[col.bl] || 0, nat[col.br] || 0);
        hMain = Math.max(hMain, hPair);
      }}
    }});

    // Compute below-band height & span_all height
    let hBelowMax = 0;
    COLS.forEach(col => {{
      if (col.type === 'main_plus_below') hBelowMax = Math.max(hBelowMax, Math.max(200, nat[col.below] || 0));
    }});
    let hTotal = hBelowMax > 0 ? (hMain + GAP + hBelowMax) : hMain;
    COLS.forEach(col => {{
      if (col.type === 'span_all') hTotal = Math.max(hTotal, nat[col.id] || 0);
    }});
    if (hBelowMax > 0) hBelowMax = hTotal - GAP - hMain;

    COLS.forEach(col => {{
      if (col.type === 'span_all') {{
        geom[col.id] = {{ x: xMap[col.id].x, y: Y_TOP, w: xMap[col.id].w, h: hTotal }};
      }} else if (col.type === 'main') {{
        geom[col.id] = {{ x: xMap[col.id].x, y: Y_TOP, w: xMap[col.id].w, h: hMain }};
      }} else if (col.type === 'main_plus_below') {{
        geom[col.main]  = {{ x: xMap[col.main].x,  y: Y_TOP, w: xMap[col.main].w,  h: hMain }};
        geom[col.below] = {{ x: xMap[col.below].x, y: Y_TOP + hMain + GAP, w: xMap[col.below].w, h: hBelowMax }};
      }} else if (col.type === 'split_top_bottom_pair') {{
        const hTopMin = Math.max(180, nat[col.top] || 0);
        const hBotMin = Math.max(180, nat[col.bl] || 0, nat[col.br] || 0);
        const extra = hMain - (hTopMin + GAP + hBotMin);
        const hTop = hTopMin + Math.floor(extra * 0.45);
        const hBot = hMain - GAP - hTop;
        geom[col.top] = {{ x: xMap[col.top].x, y: Y_TOP, w: xMap[col.top].w, h: hTop }};
        geom[col.bl]  = {{ x: xMap[col.bl].x,  y: Y_TOP + hTop + GAP, w: xMap[col.bl].w, h: hBot }};
        geom[col.br]  = {{ x: xMap[col.br].x,  y: Y_TOP + hTop + GAP, w: xMap[col.br].w, h: hBot }};
      }}
    }});

    BLOCKS.forEach(b => {{
      const g = geom[b.id];
      const box = boxEls.get(b.id);
      box.style.left = g.x + 'px'; box.style.top = g.y + 'px';
      box.style.width = g.w + 'px'; box.style.height = g.h + 'px';
    }});

    boardH = Y_TOP + hTotal + 80;
    world.style.width = boardW + 'px'; world.style.height = boardH + 'px';
    jumpsSvg.setAttribute('width', boardW); jumpsSvg.setAttribute('height', boardH);
    jumpsSvg.setAttribute('viewBox', `0 0 ${{boardW}} ${{boardH}}`);
    renderJumps();
  }}

  function renderJumps() {{
    jumpsLayer.innerHTML = ''; jumpEls.length = 0;
    JUMPS.forEach((j, idx) => {{
      const ga = geom[j.from], gb = geom[j.to];
      if (!ga || !gb) return;
      const lw = Math.max(180, (j.label || '').length * 8.4 + 28);
      let d = '', lx = 0, ly = 0;
      const route = j.route || 'top_u';
      if (route === 'right_to_bottom') {{
        const slot = j.slot || 0;
        const x1 = ga.x + ga.w;
        const y1 = ga.y + 52 + slot * Math.max(70, Math.min(125, (ga.h - 90) / 2.2));
        const x2 = gb.x + gb.w / 2;
        const y2 = gb.y + gb.h;
        d = `M ${{x1}} ${{y1}} L ${{x2 - 14}} ${{y1}} Q ${{x2}} ${{y1}} ${{x2}} ${{y1 - 14}} L ${{x2}} ${{y2 + 6}}`;
        lx = Math.max(x1 + lw / 2 + 10, (x1 + x2) / 2); ly = y1;
      }} else if (route === 'bottom_u') {{
        const x1 = ga.x + ga.w / 2, y1 = ga.y + ga.h;
        const x2 = gb.x + gb.w / 2, y2 = gb.y + gb.h;
        const ym = Math.max(y1, y2) + 86 + (j.slot || 0) * 34;
        d = `M ${{x1}} ${{y1}} L ${{x1}} ${{ym - 14}} Q ${{x1}} ${{ym}} ${{x1 + 14}} ${{ym}} L ${{x2 - 14}} ${{ym}} Q ${{x2}} ${{ym}} ${{x2}} ${{ym - 14}} L ${{x2}} ${{y2 + 6}}`;
        lx = (x1 + x2) / 2; ly = ym;
      }} else {{
        const x1 = ga.x + ga.w / 2, y1 = ga.y;
        const x2 = gb.x + gb.w / 2, y2 = gb.y;
        const ym = Math.min(y1, y2) - 56 - (j.slot || 0) * 32;
        d = `M ${{x1}} ${{y1}} L ${{x1}} ${{ym + 14}} Q ${{x1}} ${{ym}} ${{x1 + 14}} ${{ym}} L ${{x2 - 14}} ${{ym}} Q ${{x2}} ${{ym}} ${{x2}} ${{ym + 14}} L ${{x2}} ${{y2 - 6}}`;
        lx = (x1 + x2) / 2; ly = ym;
      }}
      const g = sEl('g', {{ class: 'j-group', 'data-from': j.from, 'data-to': j.to }});
      g.appendChild(sEl('path', {{ class: 'j-path', d, 'marker-end': 'url(#j-arr)' }}));
      g.appendChild(sEl('rect', {{ class: 'j-pill', x: lx - lw / 2, y: ly - 13, width: lw, height: 26, rx: 8 }}));
      g.appendChild(sEl('text', {{ class: 'j-lbl', x: lx, y: ly + 4.5, 'text-anchor': 'middle' }}, j.label || ''));
      jumpsLayer.appendChild(g); jumpEls.push(g);
    }});
    if (currentHover) setHover(currentHover);
  }}

  const rdPhase = document.getElementById('rd-phase'), rdTitle = document.getElementById('rd-title'),
        rdSub = document.getElementById('rd-sub'), rdAfter = document.getElementById('rd-after'),
        rdBefore = document.getElementById('rd-before');
  function renderRelRows(el, items) {{
    el.innerHTML = (items || []).map(it =>
      `<div class="rd-row"><span class="rd-chip">${{esc(it.id)}}</span>` +
      (it.pos ? `<span class="rd-pos">${{esc(it.pos)}}</span>` : '') +
      `<span>${{esc(it.text)}}</span></div>`
    ).join('');
  }}
  function setHover(id) {{
    currentHover = id;
    if (!id || !byId[id]) {{
      boxEls.forEach(el => el.classList.remove('is-dim', 'is-rel', 'is-active'));
      jumpEls.forEach(g => g.classList.remove('show'));
      return;
    }}
    const b = byId[id];
    const relSet = new Set([id, ...(b.prev || []), ...(b.next || [])]);
    boxEls.forEach((el, bid) => {{
      el.classList.toggle('is-active', bid === id);
      el.classList.toggle('is-rel', bid !== id && relSet.has(bid));
      el.classList.toggle('is-dim', !relSet.has(bid));
    }});
    jumpEls.forEach(g => g.classList.toggle('show', g.dataset.from === id || g.dataset.to === id));
    rdPhase.textContent = b.phase || ''; rdTitle.textContent = `${{b.code}} ${{b.title}}`;
    rdSub.textContent = b.rec || '';
    renderRelRows(rdAfter, b.why_after); renderRelRows(rdBefore, b.why_before);
  }}

  function setDepth(maxOpen) {{
    document.querySelectorAll('.t-node.branch').forEach(n => {{
      const open = Number(n.dataset.level) <= maxOpen;
      n.classList.toggle('open', open);
      n.querySelector(':scope > .t-row')?.setAttribute('aria-expanded', open ? 'true' : 'false');
    }});
    ['btn-lvl1', 'btn-lvl2', 'btn-open-all'].forEach(i => document.getElementById(i).classList.remove('active'));
    if (maxOpen === 0) document.getElementById('btn-lvl1').classList.add('active');
    else if (maxOpen === 1) document.getElementById('btn-lvl2').classList.add('active');
    else document.getElementById('btn-open-all').classList.add('active');
    reflowBoard();
  }}
  document.getElementById('btn-lvl1').onclick = () => {{ setDepth(0); fitAll(false); }};
  document.getElementById('btn-lvl2').onclick = () => {{ setDepth(1); fitAll(false); }};
  document.getElementById('btn-open-all').onclick = () => {{ setDepth(99); fitAll(false); }};
  const btnSkip = document.getElementById('btn-skip');
  btnSkip.onclick = () => {{
    const on = document.body.classList.toggle('hide-skip');
    btnSkip.classList.toggle('skip-on', on);
    btnSkip.textContent = on ? 'Toon niet te kennen' : 'Verberg niet te kennen';
    reflowBoard();
  }};

  let scale = 0.5, tx = 20, ty = 20, animId = null;
  function applyTransform() {{
    world.style.transform = `translate3d(${{tx.toFixed(1)}}px, ${{ty.toFixed(1)}}px, 0) scale(${{scale.toFixed(4)}})`;
    zoomPctEl.textContent = Math.round(scale * 100) + '%';
  }}
  function animateTo(ts, x, y, ms = 240) {{
    if (animId) cancelAnimationFrame(animId);
    const s0 = scale, x0 = tx, y0 = ty, t0 = performance.now();
    (function step(now) {{
      const p = Math.min(1, (now - t0) / ms), e = 1 - Math.pow(1 - p, 3);
      scale = s0 + (ts - s0) * e; tx = x0 + (x - x0) * e; ty = y0 + (y - y0) * e;
      applyTransform();
      animId = p < 1 ? requestAnimationFrame(step) : null;
    }})(t0);
  }}
  function fitAll(instant = false) {{
    const vr = viewport.getBoundingClientRect(), pad = 24;
    const s = Math.max(0.14, Math.min(1.0, Math.min((vr.width - pad * 2) / boardW, (vr.height - pad * 2) / boardH)));
    const nx = (vr.width - boardW * s) / 2, ny = (vr.height - boardH * s) / 2;
    if (instant) {{ scale = s; tx = nx; ty = ny; applyTransform(); }} else animateTo(s, nx, ny, 240);
  }}
  function focusBox(id) {{
    const g = geom[id]; if (!g) return;
    const vr = viewport.getBoundingClientRect();
    const s = Math.min(1.02, Math.max(0.78, (vr.width - 120) / g.w));
    animateTo(s, vr.width / 2 - (g.x + g.w / 2) * s, 24 - g.y * s, 260);
    setHover(id);
  }}
  function zoomAt(factor, cx, cy) {{
    const vr = viewport.getBoundingClientRect(), px = cx - vr.left, py = cy - vr.top;
    const wx = (px - tx) / scale, wy = (py - ty) / scale;
    scale = Math.max(0.14, Math.min(1.65, scale * factor));
    tx = px - wx * scale; ty = py - wy * scale; applyTransform();
  }}
  viewport.addEventListener('wheel', (e) => {{ e.preventDefault(); zoomAt(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX, e.clientY); }}, {{ passive: false }});
  let dragging = false, dx0 = 0, dy0 = 0, tx0 = 0, ty0 = 0;
  viewport.addEventListener('mousedown', (e) => {{
    if (e.button === 1 || (!e.target.closest('.t-row') && !e.target.closest('button'))) {{
      dragging = true; dx0 = e.clientX; dy0 = e.clientY; tx0 = tx; ty0 = ty; viewport.classList.add('panning');
    }}
  }});
  window.addEventListener('mousemove', (e) => {{ if (!dragging) return; tx = tx0 + (e.clientX - dx0); ty = ty0 + (e.clientY - dy0); applyTransform(); }});
  window.addEventListener('mouseup', () => {{ dragging = false; viewport.classList.remove('panning'); }});
  document.getElementById('btn-fit').onclick = () => fitAll(false);
  document.getElementById('btn-zin').onclick = () => {{ const r = viewport.getBoundingClientRect(); zoomAt(1.2, r.left + r.width / 2, r.top + r.height / 2); }};
  document.getElementById('btn-zout').onclick = () => {{ const r = viewport.getBoundingClientRect(); zoomAt(1 / 1.2, r.left + r.width / 2, r.top + r.height / 2); }};

  let matches = [], mIdx = 0;
  function runSearch(jump) {{
    const term = qEl.value.trim().toLowerCase();
    document.querySelectorAll('.t-node.match-direct').forEach(n => n.classList.remove('match-direct'));
    boxEls.forEach(el => el.classList.remove('has-match'));
    matches = []; mIdx = 0;
    if (!term) {{ qCountEl.textContent = ''; return; }}
    document.querySelectorAll('.t-node').forEach(n => {{
      if (document.body.classList.contains('hide-skip') && n.classList.contains('is-skip')) return;
      if (n.dataset.search.includes(term)) {{
        n.classList.add('match-direct'); matches.push(n);
        let p = n.parentElement;
        while (p) {{
          if (p.classList && p.classList.contains('t-node')) {{ p.classList.add('open'); p.querySelector(':scope > .t-row')?.setAttribute('aria-expanded', 'true'); }}
          if (p.classList && p.classList.contains('bf-box')) {{ p.classList.add('has-match'); break; }}
          p = p.parentElement;
        }}
      }}
    }});
    qCountEl.textContent = matches.length ? `${{matches.length}}×` : '0';
    reflowBoard();
    if (jump && matches.length) jumpToMatch(0);
  }}
  function jumpToMatch(i) {{
    if (!matches.length) return;
    mIdx = ((i % matches.length) + matches.length) % matches.length;
    const n = matches[mIdx], box = n.closest('.bf-box');
    if (box) {{
      const g = geom[box.dataset.id], vr = viewport.getBoundingClientRect();
      const wy = (n.getBoundingClientRect().top - world.getBoundingClientRect().top) / scale;
      animateTo(0.96, vr.width / 2 - (g.x + g.w / 2) * 0.96, vr.height / 2 - wy * 0.96, 260);
      setHover(box.dataset.id);
    }}
    qCountEl.textContent = `${{mIdx + 1}}/${{matches.length}}`;
  }}
  let qT = null;
  qEl.addEventListener('input', () => {{ clearTimeout(qT); qT = setTimeout(() => runSearch(false), 120); }});
  qEl.addEventListener('keydown', (e) => {{ if (e.key === 'Enter') {{ e.preventDefault(); if (!matches.length) runSearch(true); else jumpToMatch(mIdx + (e.shiftKey ? -1 : 1)); }} }});
  window.addEventListener('keydown', (e) => {{
    if (e.target === qEl) {{ if (e.key === 'Escape') {{ qEl.value = ''; runSearch(false); qEl.blur(); }} return; }}
    if (e.key === '/') {{ e.preventDefault(); qEl.focus(); qEl.select(); }}
    else if (e.key === 'f' || e.key === 'F') fitAll(false);
    else if (e.key === 'Escape') {{ setHover(null); qEl.value = ''; runSearch(false); fitAll(false); }}
  }});
  window.addEventListener('resize', () => fitAll(true));
  setDepth(0);
  fitAll(true);
}})();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile a BoxFase × Collapsible Decimal Tree HTML.")
    ap.add_argument("--spec", type=Path, required=True, help="Path to boxfase_boom.json")
    ap.add_argument("--out", type=Path, required=True, help="Output standalone HTML path")
    args = ap.parse_args()
    spec = json.loads(args.spec.read_text(encoding="utf-8"))
    html_out = compile_boxfase_boom(spec)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html_out, encoding="utf-8")
    print(f"BOXFASE_BOOM_BUILT: {args.out} ({len(html_out):,} chars, {len(spec.get('blocks', []))} boxes)")


if __name__ == "__main__":
    main()
