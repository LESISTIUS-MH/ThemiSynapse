"""ThemiSynapse — Generic SyllaCette Lecture Video Player, Video Hub & Standalone Video Packager.

Subcommands:
1. `player`: Compiles a chapter-sliced lecture spec JSON into a 100% offline tactile
   Apple x GBA SP handheld lecture player (pitch-black #000 backdrop, 5 heritage
   colorways in localStorage, speed cycle x0.25-x3, CC subtitles, TX clickable
   transcript, clickable § statutes, skip-segments, optional FFmpeg audio slicing
   with `-c:a libmp3lame -write_xing 1` & `st_mtime` cache guard).
2. `hub`: Compiles `00_VIDEO_HUB.html` with 1-click toggle between
   `Hoofdstukvolgorde` and `Opnamevolgorde` + instant search.
3. `bundle`: Packs all lecture players + MP3s into ONE 100% offline shareable
   `VIDEOS_STANDALONE.html` (inert gzipped UI + base64 MP3, on-demand Blob URL
   decoding with `revokeObjectURL` cleanup on Back, zero dead cross-links).

Usage:
    python tools/syllacette_gen.py player --spec lec.json --out videos/H1.html [--audio raw.mp3]
    python tools/syllacette_gen.py hub --manifest videos/hub_manifest.json --out 00_VIDEO_HUB.html
    python tools/syllacette_gen.py bundle --manifest videos/hub_manifest.json --out VIDEOS_STANDALONE.html
"""
from __future__ import annotations

import argparse
import base64
import gzip
import html as htmllib
import json
import subprocess
from pathlib import Path


def slice_audio_if_needed(src: Path, dst: Path, start: float | None, end: float | None, bitrate: str = "24k") -> Path:
    """Transcode/slice speech MP3 with `-write_xing 1` and strict `st_mtime` cache hygiene."""
    if dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime and dst.stat().st_size > 1000:
        return dst
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ff, "-y"]
    if start is not None and start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(src)]
    if end is not None and end > 0:
        dur = end - (start or 0.0)
        if dur > 0:
            cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-ac", "1", "-ar", "16000", "-c:a", "libmp3lame", "-b:a", bitrate, "-write_xing", "1", str(dst)]
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(cmd, check=True, capture_output=True)
    return dst


def build_player_html(spec: dict, audio_src: str) -> str:
    title = spec.get("title", "Lesvideo")
    rec_label = spec.get("recording_label", "")
    chapter = spec.get("chapter", "H1")
    payload = json.dumps({
        "title": title,
        "chapter": chapter,
        "recording_label": rec_label,
        "audio_src": audio_src,
        "cues": spec.get("cues", []),
        "subtitles": spec.get("subtitles", []),
        "statutes": spec.get("statutes", []),
        "skips": spec.get("skips", []),
    }, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — SyllaCette</title>
<style>
  :root {{ --shell:#2B2D42; --shell-hi:#3E415E; --btn:#1B1C28; --ink:#FAF7F0; --accent:#FFF200; }}
  body.cw-silver  {{ --shell:#C9CDD4; --shell-hi:#E2E5EA; --btn:#6B7280; --ink:#141413; }}
  body.cw-cobalt  {{ --shell:#1E3A8A; --shell-hi:#2B4DB5; --btn:#111F4D; --ink:#FAF7F0; }}
  body.cw-flame   {{ --shell:#991B1B; --shell-hi:#B91C1C; --btn:#5C1010; --ink:#FAF7F0; }}
  body.cw-emerald {{ --shell:#166534; --shell-hi:#15803D; --btn:#0D3F20; --ink:#FAF7F0; }}
  * {{ box-sizing:border-box; }}
  html, body {{ margin:0; height:100%; background:#000000; color:#FAF7F0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; }}
  body {{ display:flex; align-items:center; justify-content:center; padding:14px; overflow:hidden; }}
  .console {{
    width:min(1140px, 100%); height:min(760px, 100%);
    background:linear-gradient(160deg, var(--shell-hi), var(--shell));
    border-radius:22px; padding:16px 18px 14px;
    border:2px solid rgba(255,255,255,0.16);
    display:flex; flex-direction:column; gap:12px;
    box-shadow:0 24px 64px rgba(0,0,0,0.85);
  }}
  .top-strip {{ display:flex; align-items:center; justify-content:space-between; gap:10px; color:var(--ink); }}
  .ch-tag {{ background:#FFF200; color:#141413; border:1.5px solid #141413; border-radius:6px; padding:4px 8px; font:900 11px/1 ui-monospace,Consolas,monospace; }}
  .lec-title {{ font-weight:800; font-size:14.5px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; flex:1; }}
  .rec-tag {{ font:700 11px/1 ui-monospace,Consolas,monospace; opacity:0.85; white-space:nowrap; }}
  .screen-wrap {{
    flex:1; min-height:0; background:#141413; border-radius:14px; padding:10px;
    display:grid; grid-template-columns:1fr 310px; gap:10px;
  }}
  @media (max-width:860px) {{ .screen-wrap {{ grid-template-columns:1fr; }} }}
  .stage {{
    background:#FAF7F0; color:#141413; border-radius:10px; padding:22px 26px;
    display:flex; flex-direction:column; justify-content:safe center; overflow-y:auto; position:relative;
  }}
  .card-kicker {{ font:800 11px/1 ui-monospace,Consolas,monospace; color:#57534E; text-transform:uppercase; margin-bottom:6px; }}
  .card-title {{ font-size:24px; font-weight:900; line-height:1.2; margin:0 0 12px; color:#141413; }}
  .card-pts {{ margin:0; padding-left:20px; display:flex; flex-direction:column; gap:7px; font-size:15px; line-height:1.5; }}
  .card-arts {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:14px; }}
  .s-chip {{ font:700 11px/1 ui-monospace,Consolas,monospace; background:#F4EFE2; border:1.5px solid #141413; border-radius:6px; padding:4px 8px; cursor:pointer; }}
  .s-chip:hover {{ background:#FFF200; }}
  .cc-bar {{
    position:sticky; bottom:0; margin-top:auto; padding-top:12px;
  }}
  .cc-pill {{
    background:rgba(20,20,19,0.92); color:#FAF7F0; border-radius:8px; padding:8px 12px;
    font-size:13.5px; line-height:1.45; text-align:center;
  }}
  .cc-bar.hidden {{ display:none; }}
  .side-panel {{
    background:#1B1C22; border-radius:10px; padding:10px; display:flex; flex-direction:column; gap:8px; min-height:0;
  }}
  .side-tabs {{ display:flex; gap:4px; }}
  .stab {{ flex:1; background:#2A2B33; color:#D6D3D1; border:0; border-radius:6px; padding:6px; font:800 11px/1 ui-monospace,Consolas,monospace; cursor:pointer; }}
  .stab.active {{ background:#FFF200; color:#141413; }}
  .side-list {{ flex:1; overflow-y:auto; display:flex; flex-direction:column; gap:5px; font-size:12px; }}
  .tx-row {{ padding:6px 8px; border-radius:6px; background:#24252E; color:#E7E5E4; cursor:pointer; line-height:1.4; }}
  .tx-row:hover {{ background:#343642; }}
  .tx-row.cur {{ background:#FFF200; color:#141413; font-weight:700; }}
  .tx-ts {{ font:700 10px/1 ui-monospace,Consolas,monospace; opacity:0.75; margin-right:6px; font-variant-numeric:tabular-nums; }}
  .law-box {{ background:#FAF7F0; color:#141413; border-radius:7px; padding:9px 10px; font-size:12px; line-height:1.48; }}
  .law-box strong {{ display:block; margin-bottom:4px; color:#9B1C1C; }}
  .controls {{
    display:flex; align-items:center; gap:8px; flex-wrap:wrap;
    background:rgba(0,0,0,0.28); border-radius:12px; padding:8px 12px;
  }}
  .cbtn {{
    background:var(--btn); color:#FAF7F0; border:1.5px solid rgba(255,255,255,0.22);
    border-radius:8px; padding:7px 11px; font:800 12px/1 ui-monospace,Consolas,monospace; cursor:pointer; white-space:nowrap;
  }}
  .cbtn.play {{ background:#FFF200; color:#141413; border-color:#141413; }}
  .scrub {{ flex:1; min-width:140px; accent-color:#FFF200; cursor:pointer; }}
  .time {{ font:700 11.5px/1 ui-monospace,Consolas,monospace; font-variant-numeric:tabular-nums; color:#FAF7F0; min-width:96px; text-align:right; }}
</style>
</head>
<body>
<div class="console">
  <div class="top-strip">
    <span class="ch-tag" id="ch-tag">{htmllib.escape(chapter)}</span>
    <span class="lec-title">{htmllib.escape(title)}</span>
    <span class="rec-tag">{htmllib.escape(rec_label)}</span>
    <button class="cbtn" id="btn-cw" title="Wissel GBA SP colorway">🎨 Kleur</button>
  </div>
  <div class="screen-wrap">
    <div class="stage">
      <div class="card-kicker" id="c-kicker">SYLLACETTE</div>
      <h1 class="card-title" id="c-title">{htmllib.escape(title)}</h1>
      <ul class="card-pts" id="c-pts"></ul>
      <div class="card-arts" id="c-arts"></div>
      <div class="cc-bar" id="cc-bar"><div class="cc-pill" id="cc-txt">Druk op Play (Spatie) om te starten.</div></div>
    </div>
    <aside class="side-panel">
      <div class="side-tabs">
        <button class="stab active" data-t="tx">TX</button>
        <button class="stab" data-t="law">§ Wet</button>
      </div>
      <div class="side-list" id="side-list"></div>
    </aside>
  </div>
  <div class="controls">
    <button class="cbtn play" id="btn-play">▶ Play</button>
    <button class="cbtn" id="btn-rw">-10s</button>
    <button class="cbtn" id="btn-ff">+10s</button>
    <input class="scrub" id="scrub" type="range" min="0" max="100" step="0.1" value="0" />
    <span class="time" id="t-lbl">00:00 / 00:00</span>
    <button class="cbtn" id="btn-spd">×1</button>
    <button class="cbtn" id="btn-cc">CC</button>
  </div>
  <audio id="aud" preload="metadata" src="{htmllib.escape(audio_src)}"></audio>
</div>
<script type="application/json" id="sc-data">{payload}</script>
<script>
(function() {{
  const D = JSON.parse(document.getElementById('sc-data').textContent);
  const aud = document.getElementById('aud');
  const scrub = document.getElementById('scrub');
  const tLbl = document.getElementById('t-lbl');
  const btnPlay = document.getElementById('btn-play');
  const btnSpd = document.getElementById('btn-spd');
  const ccBar = document.getElementById('cc-bar');
  const ccTxt = document.getElementById('cc-txt');
  const sideList = document.getElementById('side-list');
  const cKicker = document.getElementById('c-kicker'), cTitle = document.getElementById('c-title'),
        cPts = document.getElementById('c-pts'), cArts = document.getElementById('c-arts');

  const SPEEDS = [1, 1.25, 1.5, 2, 3, 0.25, 0.5, 0.75];
  let spIdx = 0, sideTab = 'tx', lastCue = -1;
  const CWS = ['', 'cw-silver', 'cw-cobalt', 'cw-flame', 'cw-emerald'];
  let cwIdx = 0;
  try {{ cwIdx = Number(localStorage.getItem('ts_sc_cw') || 0) % CWS.length; }} catch(_) {{}}
  if (CWS[cwIdx]) document.body.classList.add(CWS[cwIdx]);
  document.getElementById('btn-cw').onclick = () => {{
    if (CWS[cwIdx]) document.body.classList.remove(CWS[cwIdx]);
    cwIdx = (cwIdx + 1) % CWS.length;
    if (CWS[cwIdx]) document.body.classList.add(CWS[cwIdx]);
    try {{ localStorage.setItem('ts_sc_cw', String(cwIdx)); }} catch(_) {{}}
  }};

  const fmt = s => {{
    s = Math.max(0, Math.floor(s || 0));
    const m = Math.floor(s / 60), r = s % 60;
    return `${{String(m).padStart(2,'0')}}:${{String(r).padStart(2,'0')}}`;
  }};

  function renderCue(i) {{
    if (i === lastCue) return; lastCue = i;
    const c = D.cues[i] || D.cues[0];
    if (!c) return;
    cKicker.textContent = `${{D.chapter}} · ${{c.kicker || 'CASSETTE'}}`;
    cTitle.textContent = c.title || D.title;
    cPts.innerHTML = (c.points || []).map(p => `<li>${{p}}</li>`).join('');
    cArts.innerHTML = (c.arts || []).map(a => `<button type="button" class="s-chip">§ ${{a}}</button>`).join('');
    cArts.querySelectorAll('.s-chip').forEach(b => b.onclick = () => {{ sideTab = 'law'; renderSide(); }});
  }}

  function renderSide() {{
    document.querySelectorAll('.stab').forEach(b => b.classList.toggle('active', b.dataset.t === sideTab));
    if (sideTab === 'tx') {{
      sideList.innerHTML = (D.subtitles || []).map((s, idx) =>
        `<div class="tx-row" data-t="${{s.start}}" data-i="${{idx}}"><span class="tx-ts">${{fmt(s.start)}}</span>${{s.text}}</div>`
      ).join('') || '<div class="tx-row">Geen transcriptiesegmenten.</div>';
      sideList.querySelectorAll('.tx-row[data-t]').forEach(r => r.onclick = () => {{
        aud.currentTime = Number(r.dataset.t); aud.play().catch(()=>{{}});
      }});
    }} else {{
      sideList.innerHTML = (D.statutes || []).map(st =>
        `<div class="law-box"><strong>§ ${{st.art}}</strong>${{st.text}}</div>`
      ).join('') || '<div class="law-box">Geen gekoppelde wetteksten.</div>';
    }}
  }}
  document.querySelectorAll('.stab').forEach(b => b.onclick = () => {{ sideTab = b.dataset.t; renderSide(); }});

  function syncAt(t) {{
    // Skip niet-te-kennen ranges automatically during playback
    for (const sk of (D.skips || [])) {{
      if (t >= sk.start && t < sk.end - 0.3 && !aud.paused) {{ aud.currentTime = sk.end; return; }}
    }}
    let ci = 0;
    for (let i = 0; i < D.cues.length; i++) if (t >= (D.cues[i].t || 0)) ci = i;
    renderCue(ci);
    let subIdx = -1;
    for (let i = 0; i < D.subtitles.length; i++) {{
      if (t >= D.subtitles[i].start && t <= D.subtitles[i].end) {{ subIdx = i; break; }}
    }}
    if (subIdx >= 0) ccTxt.textContent = D.subtitles[subIdx].text;
    if (sideTab === 'tx') {{
      sideList.querySelectorAll('.tx-row').forEach((r, idx) => r.classList.toggle('cur', idx === subIdx));
    }}
  }}

  btnPlay.onclick = () => {{ if (aud.paused) aud.play().catch(()=>{{}}); else aud.pause(); }};
  aud.onplay = () => btnPlay.textContent = '⏸ Pauze';
  aud.onpause = () => btnPlay.textContent = '▶ Play';
  aud.onloadedmetadata = () => {{ scrub.max = aud.duration || 100; tLbl.textContent = `${{fmt(0)}} / ${{fmt(aud.duration)}}`; }};
  aud.ontimeupdate = () => {{ scrub.value = aud.currentTime; tLbl.textContent = `${{fmt(aud.currentTime)}} / ${{fmt(aud.duration)}}`; syncAt(aud.currentTime); }};
  scrub.oninput = () => {{ aud.currentTime = Number(scrub.value); syncAt(aud.currentTime); }};
  document.getElementById('btn-rw').onclick = () => {{ aud.currentTime = Math.max(0, aud.currentTime - 10); }};
  document.getElementById('btn-ff').onclick = () => {{ aud.currentTime = Math.min(aud.duration || 0, aud.currentTime + 10); }};
  btnSpd.onclick = () => {{ spIdx = (spIdx + 1) % SPEEDS.length; aud.playbackRate = SPEEDS[spIdx]; btnSpd.textContent = '×' + SPEEDS[spIdx]; }};
  document.getElementById('btn-cc').onclick = () => ccBar.classList.toggle('hidden');
  window.addEventListener('keydown', e => {{
    if (e.code === 'Space') {{ e.preventDefault(); btnPlay.click(); }}
    else if (e.key === 'ArrowLeft') aud.currentTime = Math.max(0, aud.currentTime - 5);
    else if (e.key === 'ArrowRight') aud.currentTime = Math.min(aud.duration || 0, aud.currentTime + 5);
  }});
  renderCue(0); renderSide();
}})();
</script>
</body>
</html>
"""


def build_hub_html(manifest: dict, standalone_bundle: bool = False, ui_tags: str = "", mp3_tags: str = "") -> str:
    course = manifest.get("course", "ThemiSynapse Video's")
    items = manifest.get("items", [])
    items_js = json.dumps(items, ensure_ascii=False)
    overlay_html = ""
    extra_js = ""
    if standalone_bundle:
        overlay_html = """<div id="p-overlay"><div class="p-bar"><button id="p-back" class="mode-btn active">← Terug</button><span id="p-title"></span></div><iframe id="vid-frame" title="Speler"></iframe></div>"""
        extra_js = """
let activeAudUrl = null;
const ov = document.getElementById('p-overlay'), vf = document.getElementById('vid-frame'), pt = document.getElementById('p-title');
function b64Bytes(s){const b=atob(s.trim()),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);return u;}
async function gunzipStr(s){const ab=await new Response(new Blob([b64Bytes(s)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();return new TextDecoder('utf-8').decode(ab);}
function closeOv(){ov.classList.remove('open');vf.removeAttribute('srcdoc');vf.src='about:blank';if(activeAudUrl){URL.revokeObjectURL(activeAudUrl);activeAudUrl=null;}}
document.getElementById('p-back').onclick = closeOv;
async function openBundled(idx){
  const it = ITEMS[idx]; pt.textContent = it.title;
  const uiEl = document.querySelector(`script[data-ui="${idx}"]`);
  const mpEl = document.querySelector(`script[data-mp3="${idx}"]`);
  let html = await gunzipStr(uiEl.textContent);
  if (mpEl && mpEl.textContent.trim()) {
    activeAudUrl = URL.createObjectURL(new Blob([b64Bytes(mpEl.textContent)], {type:'audio/mpeg'}));
    html = html.replace(/src="[^"]*"(?=>\s*<\/audio>)/, `src="${activeAudUrl}"`);
  }
  vf.srcdoc = html; ov.classList.add('open');
}"""

    return f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(course)} — Video-Bibliotheek</title>
<style>
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:#EFECE4; color:#141413; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,sans-serif; }}
  header {{ position:sticky; top:0; z-index:40; background:rgba(250,247,240,0.96); border-bottom:2px solid #141413; padding:10px 16px; display:flex; align-items:center; justify-content:space-between; gap:10px; flex-wrap:wrap; }}
  .brand {{ background:#FFF200; border:1.5px solid #141413; border-radius:7px; padding:5px 9px; font-weight:900; font-size:12px; }}
  .mode-sw {{ display:inline-flex; gap:4px; background:#E7E2D6; border:1.5px solid #141413; border-radius:8px; padding:3px; }}
  .mode-btn {{ border:0; background:transparent; padding:6px 10px; border-radius:6px; font:800 12px/1 sans-serif; cursor:pointer; }}
  .mode-btn.active {{ background:#141413; color:#FFF200; }}
  #q {{ width:280px; padding:6px 10px; border:1.5px solid #141413; border-radius:7px; background:#FFFDF8; font-size:13px; }}
  main {{ max-width:1120px; margin:22px auto 64px; padding:0 18px; display:flex; flex-direction:column; gap:18px; }}
  .grp h2 {{ margin:0 0 10px; font-size:17px; border-bottom:2px solid #141413; padding-bottom:6px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(310px,1fr)); gap:14px; }}
  .card {{ background:#FAF7F0; border:2px solid #141413; border-radius:12px; padding:15px 17px; box-shadow:4px 4px 0 #141413; display:flex; flex-direction:column; gap:8px; }}
  .meta {{ display:flex; justify-content:space-between; font:700 11px/1 ui-monospace,Consolas,monospace; color:#57534E; }}
  .card h3 {{ margin:0; font-size:15.5px; line-height:1.3; }}
  .open-btn {{ align-self:flex-start; text-decoration:none; background:#443B96; color:#FFF; border:1.5px solid #141413; border-radius:7px; padding:7px 12px; font:800 12px/1 sans-serif; cursor:pointer; }}
  #p-overlay {{ position:fixed; inset:0; z-index:100; background:#000; display:none; flex-direction:column; }}
  #p-overlay.open {{ display:flex; }}
  .p-bar {{ background:#141413; color:#FAF7F0; padding:8px 14px; display:flex; align-items:center; gap:12px; font-weight:700; font-size:13px; }}
  #vid-frame {{ flex:1; width:100%; border:0; background:#000; }}
</style>
</head>
<body>
<header>
  <span class="brand">▶ {htmllib.escape(course)} ({len(items)} VIDEO'S)</span>
  <div class="mode-sw">
    <button id="b-ch" class="mode-btn active">Hoofdstukvolgorde</button>
    <button id="b-cr" class="mode-btn">Opnamevolgorde</button>
  </div>
  <input id="q" type="search" placeholder="Zoek op hoofdstuk, datum of artikel…" autocomplete="off" />
</header>
<main id="root"></main>
{overlay_html}
{ui_tags}
{mp3_tags}
<script>
const ITEMS = {items_js};
const BUNDLED = {"true" if standalone_bundle else "false"};
let mode = 'chapter';
const root = document.getElementById('root'), qEl = document.getElementById('q');
{extra_js}
function render() {{
  const v = qEl.value.trim().toLowerCase();
  const list = ITEMS.map((it, idx) => Object.assign({{}}, it, {{ _i: idx }}))
    .filter(it => !v || (it.title + ' ' + it.chapter + ' ' + (it.recording_label||'') + ' ' + (it.summary||'')).toLowerCase().includes(v));
  const sorted = mode === 'chapter'
    ? [...list].sort((a,b) => (a.chapter_order||0) - (b.chapter_order||0))
    : [...list].sort((a,b) => (a.chrono_order||0) - (b.chrono_order||0));
  const groups = new Map();
  sorted.forEach(it => {{
    const g = mode === 'chapter' ? (it.chapter_label || it.chapter) : 'Chronologische Opnamevolgorde';
    if (!groups.has(g)) groups.set(g, []);
    groups.get(g).push(it);
  }});
  root.innerHTML = [...groups.entries()].map(([g, arr]) =>
    `<section class="grp"><h2>${{g}}</h2><div class="grid">` +
    arr.map(it =>
      `<article class="card"><div class="meta"><span>${{it.recording_label||''}}</span><span>${{it.chapter}} · ${{it.duration||''}}</span></div>` +
      `<h3>${{it.title}}</h3><div style="font-size:12.5px;color:#57534E;">${{it.summary||''}}</div>` +
      (BUNDLED ? `<button class="open-btn" data-open="${{it._i}}">▶ Open offline video</button>` : `<a class="open-btn" href="${{it.player_href}}">▶ Open speler</a>`) +
      `</article>`
    ).join('') + `</div></section>`
  ).join('');
  if (BUNDLED) root.querySelectorAll('[data-open]').forEach(b => b.onclick = () => openBundled(Number(b.dataset.open)));
}}
document.getElementById('b-ch').onclick = () => {{ mode='chapter'; document.getElementById('b-ch').classList.add('active'); document.getElementById('b-cr').classList.remove('active'); render(); }};
document.getElementById('b-cr').onclick = () => {{ mode='chrono'; document.getElementById('b-cr').classList.add('active'); document.getElementById('b-ch').classList.remove('active'); render(); }};
qEl.oninput = render;
render();
</script>
</body>
</html>
"""


def main() -> None:
    ap = argparse.ArgumentParser(description="ThemiSynapse SyllaCette Video Player, Hub & Standalone Bundler.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_pl = sub.add_parser("player", help="Compile a single lecture video player HTML")
    p_pl.add_argument("--spec", type=Path, required=True)
    p_pl.add_argument("--out", type=Path, required=True)
    p_pl.add_argument("--audio", type=Path, default=None, help="Optional source audio to slice/transcode")
    p_pl.add_argument("--audio-out", type=Path, default=None, help="Sliced MP3 output path")

    p_hb = sub.add_parser("hub", help="Compile multi-file Video Hub HTML")
    p_hb.add_argument("--manifest", type=Path, required=True)
    p_hb.add_argument("--out", type=Path, required=True)

    p_bn = sub.add_parser("bundle", help="Compile ONE 100% offline VIDEOS_STANDALONE.html")
    p_bn.add_argument("--manifest", type=Path, required=True)
    p_bn.add_argument("--out", type=Path, required=True)

    args = ap.parse_args()
    if args.cmd == "player":
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        audio_src = spec.get("audio_src", "")
        if args.audio and args.audio_out:
            slice_audio_if_needed(args.audio, args.audio_out, spec.get("slice_start"), spec.get("slice_end"))
            audio_src = args.audio_out.name
        html_out = build_player_html(spec, audio_src)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(html_out, encoding="utf-8")
        print(f"SYLLACETTE_PLAYER_BUILT: {args.out} ({len(html_out):,} chars)")
    elif args.cmd == "hub":
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        html_out = build_hub_html(manifest, standalone_bundle=False)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(html_out, encoding="utf-8")
        print(f"SYLLACETTE_HUB_BUILT: {args.out} ({len(html_out):,} chars)")
    elif args.cmd == "bundle":
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        base = args.manifest.parent
        ui_tags, mp3_tags = [], []
        for idx, it in enumerate(manifest.get("items", [])):
            p_html = (base / it["player_href"]).read_bytes()
            ui_b64 = base64.b64encode(gzip.compress(p_html, compresslevel=6)).decode("ascii")
            ui_tags.append(f'<script type="application/x-ts-ui" data-ui="{idx}">{ui_b64}</script>')
            mp3_b64 = ""
            if it.get("audio_path") and (base / it["audio_path"]).exists():
                mp3_b64 = base64.b64encode((base / it["audio_path"]).read_bytes()).decode("ascii")
            mp3_tags.append(f'<script type="application/x-ts-mp3" data-mp3="{idx}">{mp3_b64}</script>')
        html_out = build_hub_html(manifest, standalone_bundle=True, ui_tags="\n".join(ui_tags), mp3_tags="\n".join(mp3_tags))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(html_out, encoding="utf-8")
        print(f"SYLLACETTE_BUNDLE_BUILT: {args.out} ({args.out.stat().st_size:,} bytes, {len(ui_tags)} videos)")


if __name__ == "__main__":
    main()
