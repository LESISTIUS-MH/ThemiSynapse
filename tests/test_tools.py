"""End-to-end offline verification for ALL 10 ThemiSynapse tools + Playwright QA."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"


def run_cli(script: str, args: list[str]) -> None:
    cmd = [sys.executable, str(TOOLS / script), *args]
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if r.returncode != 0:
        raise RuntimeError(f"CLI failed ({script}):\nSTDOUT:\n{r.stdout}\nSTDERR:\n{r.stderr}")
    print(f"  [OK] {script} -> {r.stdout.strip()}")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="themisynapse_full_qa_") as td:
        tmp = Path(td)
        inbox = tmp / "INBOX"
        inbox.mkdir()
        (inbox / "01_maandag 12 oktober 2026 bij 100000.mp3").write_bytes(b"ID3dummy")
        (inbox / "02_woensdag 14 oktober 2026 bij 140000.mp3").write_bytes(b"ID3dummy")

        # 1. colab_gen.py
        nb_out = tmp / "transcribe_colab.ipynb"
        run_cli("colab_gen.py", [
            "--course", "Demo Recht 2026", "--drive-folder", "Demo_Audio",
            "--audio-dir", str(inbox), "--out", str(nb_out),
            "--lang", "nl", "--prompt", "Demo juridische termen, Boek 5 BW",
        ])
        nb = json.loads(nb_out.read_text(encoding="utf-8"))
        assert len(nb["cells"]) == 5 and "transcripts.zip" in "".join(nb["cells"][4]["source"])

        # 2. justel_fetcher.py
        wet_dir = tmp / "wetgeving"
        wet_dir.mkdir()
        manifest = wet_dir / "manifest.json"
        manifest.write_text(json.dumps({
            "course": "Demo Recht 2026",
            "categories": [{
                "id": "A", "title": "A. Kernwetboeken", "folder": "A_Kern",
                "items": [{
                    "filename": "A01_DemoWet.html",
                    "title": "Demo Wetboek (2026)",
                    "url": "https://www.ejustice.just.fgov.be/eli/wet/2026/01/01/demo/justel",
                    "local_html": "<html><head><link rel='stylesheet' href='/dead.css'><script>alert(1)</script></head><body><h1>Demo</h1><p>Art. 1. Eerste kernbepaling van het Demo Wetboek.</p><p>Art. 2. Tweede bepaling over termijnen en sancties.</p><img src='/dead.gif'/></body></html>",
                }],
            }],
        }, ensure_ascii=False), encoding="utf-8")
        run_cli("justel_fetcher.py", ["--manifest", str(manifest), "--out-dir", str(wet_dir)])

        # 3. boxfase_boom.py
        bf_spec = tmp / "boxfase_boom.json"
        bf_spec.write_text(json.dumps({
            "title": "Demo Recht — BoxFase Boom", "brand": "DEMO 2026 · BOXFASE",
            "layout": {
                "gap": 16, "y_top": 110,
                "columns": [
                    {"type": "span_all", "id": "H1", "w": 360},
                    {"type": "main_plus_below", "main": "H2", "below": "H3", "w": 380},
                    {"type": "split_top_bottom_pair", "top": "H4", "bl": "H5", "br": "H6", "w_sub": 320},
                    {"type": "main", "id": "H7", "w": 360},
                ],
            },
            "blocks": [
                {"id": "H1", "code": "1.", "title": "Basis", "phase": "Fundering", "color": "base", "prev": [], "next": ["H2", "H3"],
                 "why_after": [{"id": "START", "text": "Start"}], "why_before": [{"id": "H2", "pos": "vóór", "text": "Basis"}],
                 "tree": [{"n": "1.1", "t": "Organen", "c": [{"n": "1.1.1", "t": "Sub A", "note": "Uitleg A"}]}]},
                {"id": "H2", "code": "2.", "title": "Hoofdas", "phase": "Fundering", "color": "base", "prev": ["H1"], "next": ["H4", "H5"],
                 "why_after": [{"id": "H1", "pos": "ná", "text": "Volgt"}], "why_before": [{"id": "H4", "pos": "vóór", "text": "Splitst"}],
                 "tree": [
                     {"n": "2.1", "t": "Algemeen", "c": [{"n": "2.1.1", "t": "Begrip", "arts": ["art. 1"]}]},
                     {"n": "2.2", "t": "Diepe tak", "c": [
                         {"n": "2.2.1", "t": "Deel 1", "note": "Uitleg 1"},
                         {"n": "2.2.2", "t": "Deel 2", "note": "Uitleg 2"},
                         {"n": "2.2.3", "t": "Deel 3", "note": "Uitleg 3"},
                         {"n": "2.2.4", "t": "Deel 4", "note": "Uitleg 4"},
                         {"n": "2.2.5", "t": "Deel 5", "note": "Uitleg 5"},
                         {"n": "2.2.6", "t": "Deel 6", "note": "Uitleg 6"},
                         {"n": "2.2.7", "t": "Uitgesloten", "skip": True, "note": "Niet te kennen"},
                     ]},
                 ]},
                {"id": "H3", "code": "3.", "title": "Zijspoor", "phase": "Fundering", "color": "base", "prev": ["H1", "H2"], "next": ["H5"],
                 "why_after": [{"id": "H2", "pos": "onder", "text": "Optioneel"}], "why_before": [{"id": "H5", "pos": "sprong", "text": "Sprong"}],
                 "tree": [{"n": "3.1", "t": "Accessoir", "note": "Zijspoor"}]},
                {"id": "H4", "code": "4.", "title": "Spoor A", "phase": "Fase 1", "color": "yellow", "prev": ["H2"], "next": ["H7"],
                 "why_after": [{"id": "H2", "pos": "boven", "text": "Boven"}], "why_before": [{"id": "H7", "pos": "vóór", "text": "Naar H7"}],
                 "tree": [{"n": "4.1", "t": "Track A"}]},
                {"id": "H5", "code": "5.", "title": "Spoor B1", "phase": "Fase 1", "color": "yellow", "prev": ["H2", "H3"], "next": ["H6", "H7"],
                 "why_after": [{"id": "H2", "pos": "onder", "text": "Onder"}], "why_before": [{"id": "H6", "pos": "vóór", "text": "Naar H6"}],
                 "tree": [{"n": "5.1", "t": "Track B1"}]},
                {"id": "H6", "code": "6.", "title": "Spoor B2", "phase": "Fase 1", "color": "yellow", "prev": ["H5"], "next": ["H7"],
                 "why_after": [{"id": "H5", "pos": "ná", "text": "Binnen B1"}], "why_before": [{"id": "H7", "pos": "vóór", "text": "Naar H7"}],
                 "tree": [{"n": "6.1", "t": "Track B2"}]},
                {"id": "H7", "code": "7.", "title": "Afsluiting", "phase": "Fase 2", "color": "green", "prev": ["H4", "H5", "H6"], "next": [],
                 "why_after": [{"id": "H4", "pos": "ná", "text": "Sluit aan"}], "why_before": [{"id": "EINDE", "text": "Klaar"}],
                 "tree": [{"n": "7.1", "t": "Slot"}]},
            ],
            "jumps": [{"from": "H3", "to": "H5", "route": "right_to_bottom", "slot": 0, "label": "sprong H3 → H5"}],
        }, ensure_ascii=False), encoding="utf-8")
        bf_out = tmp / "01_BOXFASE_BOOM.html"
        run_cli("boxfase_boom.py", ["--spec", str(bf_spec), "--out", str(bf_out)])

        # 4. schema_page_gen.py (+ PDF)
        sc_spec = tmp / "schema_spec.json"
        sc_spec.write_text(json.dumps({
            "title": "Demo Hoofdstuk 1 — Structuurschema",
            "kicker": "HOOFDSTUK 1 · DEMO",
            "lead": "Overzicht met **Schema-Type Fit** en [[§ art. 1 Demo]].",
            "pdf_href": "02_SCHEMA.pdf",
            "meta_cards": [
                {"kicker": "A", "title": "Kern 1", "bullets": ["Regel 1", "Regel 2"]},
                {"kicker": "B", "title": "Kern 2", "bullets": ["Regel 3", "Regel 4"]},
            ],
            "sections": [{"heading": "1. Basisprincipes", "intro": "Inleiding.", "items": ["**Punt 1:** eerste item.", "**Punt 2:** tweede item."]}],
            "svgs": ['<svg viewBox="0 0 600 120" xmlns="http://www.w3.org/2000/svg"><rect x="10" y="10" width="580" height="100" rx="10" fill="#FFFDF8" stroke="#141413" stroke-width="2"/><text x="300" y="66" text-anchor="middle" font-size="16" font-weight="800">Demo Organogram</text></svg>'],
            "exam_questions": {
                "title": "Vorige Examenvragen — H1",
                "deelproef": {"title": "Aktefouten", "errors": ["**Fout 1:** verkeerde instantie."]},
                "mc_questions": [{"kicker": "VRAAG 1", "stem": "Welke stelling is juist?", "options": [
                    {"text": "Optie A", "correct": True, "why": "Conform [[§ art. 1]]."},
                    {"text": "Optie B", "correct": False, "why": "Strijdig met de wet."},
                ]}],
                "open_questions": [{"kicker": "2026", "question": "Leg het onderscheid uit.", "answer": "Helder antwoord."}],
            },
            "statutes": [{"id": "art-1", "title": "Art. 1 Demo Wetboek", "file": "A_Kern/A01_DemoWet.html", "art": "1"}],
        }, ensure_ascii=False), encoding="utf-8")
        sc_out = tmp / "02_SCHEMA.html"
        sc_pdf = tmp / "02_SCHEMA.pdf"
        run_cli("schema_page_gen.py", ["--spec", str(sc_spec), "--out", str(sc_out), "--wet-dir", str(wet_dir), "--pdf", str(sc_pdf)])
        assert sc_pdf.exists() and sc_pdf.stat().st_size > 10000

        # 5. drill_gen.py
        dr_spec = tmp / "drill_spec.json"
        dr_spec.write_text(json.dumps({
            "title": "Demo Examen-Drill", "course": "Demo Recht 2026",
            "mcqs": [{"id": "q1", "cat": "H1", "q": "Wat is art. 1?", "options": ["Optie A", "Optie B"], "answer": 0, "explanation": "A is juist.", "arts": ["art. 1"]}],
            "flashcards": [{"id": "f1", "cat": "H1", "front": "Kernregel?", "back": "Antwoord.", "arts": ["art. 1"]}],
        }, ensure_ascii=False), encoding="utf-8")
        dr_out = tmp / "03_DRILL.html"
        run_cli("drill_gen.py", ["--spec", str(dr_spec), "--out", str(dr_out)])

        # 6. akte_trainer_gen.py
        ak_spec = tmp / "akten_spec.json"
        ak_spec.write_text(json.dumps({
            "title": "Demo Akten-Trainer", "course": "Demo Recht 2026",
            "akten": [{"title": "Akte 1 — Demo", "segments": [
                {"text": "Op 12 oktober besliste de ", "clickable": False},
                {"id": "e1", "text": "onbevoegde instantie", "clickable": True, "is_error": True, "label": "Onbevoegde instantie", "explanation": "Moet bevoegde rechter zijn.", "art": "art. 1"},
                {"text": " na ", "clickable": False},
                {"id": "ok1", "text": "geldige oproeping", "clickable": True, "is_error": False, "explanation": "Dit klopt."},
                {"text": ".", "clickable": False},
            ]}],
        }, ensure_ascii=False), encoding="utf-8")
        ak_out = tmp / "04_AKTEN.html"
        run_cli("akte_trainer_gen.py", ["--spec", str(ak_spec), "--out", str(ak_out)])

        # 7. markeerkaart_gen.py (+ PDF)
        mk_spec = tmp / "atlas_spec.json"
        mk_spec.write_text(json.dumps({
            "title": "Demo Markeerkaart", "course": "Demo Recht 2026", "pdf_href": "05_MARKEER.pdf",
            "codex_rules": ["Eén niet-geannoteerd wetboek."],
            "chapters": [{"title": "H1 — Basis", "articles": [{"art": "art. 1", "hex": "#FFF200", "label": "Kernbepaling", "xref": "zie art. 2", "href": "wetgeving/A_Kern/A01_DemoWet.html"}]}],
        }, ensure_ascii=False), encoding="utf-8")
        mk_out = tmp / "05_MARKEER.html"
        mk_pdf = tmp / "05_MARKEER.pdf"
        run_cli("markeerkaart_gen.py", ["--spec", str(mk_spec), "--out", str(mk_out), "--pdf", str(mk_pdf)])
        assert mk_pdf.exists() and mk_pdf.stat().st_size > 10000

        # 8. syllacette_gen.py (player + hub + bundle)
        vid_dir = tmp / "videos"
        vid_dir.mkdir()
        (vid_dir / "H1.mp3").write_bytes(b"ID3dummy_mp3_bytes")
        lec_spec = vid_dir / "H1_spec.json"
        lec_spec.write_text(json.dumps({
            "title": "H1 Demo Lesvideo", "chapter": "H1", "recording_label": "Maandag 12/10, 10u00",
            "audio_src": "H1.mp3",
            "cues": [{"t": 0, "kicker": "DEEL 1", "title": "Basis", "points": ["Kernpunt 1"], "arts": ["art. 1"]}],
            "subtitles": [{"start": 0, "end": 5, "text": "Welkom in deze demonstratieles."}],
            "statutes": [{"art": "art. 1", "text": "Eerste kernbepaling."}],
        }, ensure_ascii=False), encoding="utf-8")
        run_cli("syllacette_gen.py", ["player", "--spec", str(lec_spec), "--out", str(vid_dir / "H1.html")])
        hub_man = vid_dir / "hub_manifest.json"
        hub_man.write_text(json.dumps({
            "course": "Demo Recht 2026",
            "items": [{
                "title": "H1 Demo Lesvideo", "chapter": "H1", "chapter_label": "H1 — Basis",
                "chapter_order": 1, "chrono_order": 1, "recording_label": "Maandag 12/10, 10u00",
                "duration": "00:05", "summary": "Korte samenvatting.", "player_href": "H1.html", "audio_path": "H1.mp3",
            }],
        }, ensure_ascii=False), encoding="utf-8")
        run_cli("syllacette_gen.py", ["hub", "--manifest", str(hub_man), "--out", str(vid_dir / "00_VIDEO_HUB.html")])
        vid_bundle = tmp / "VIDEOS_STANDALONE.html"
        run_cli("syllacette_gen.py", ["bundle", "--manifest", str(hub_man), "--out", str(vid_bundle)])

        # 9. nav_sync.py
        nav_spec_data = {
            "title": "Demo Recht 2026 — Studiepakket", "brand": "DEMO 2026",
            "nav": [
                {"key": "01", "label": "01 Kaart", "path": "01_BOXFASE_BOOM.html", "desc": "BoxFase Boom"},
                {"key": "02", "label": "02 Schema", "path": "02_SCHEMA.html", "desc": "H1 Schema"},
                {"key": "03", "label": "03 Drill", "path": "03_DRILL.html", "desc": "Examen-Drill"},
                {"key": "04", "label": "04 Akten", "path": "04_AKTEN.html", "desc": "Akten-Trainer"},
                {"key": "05", "label": "05 Markeer", "path": "05_MARKEER.html", "desc": "Markeerkaart"},
                {"key": "wet", "label": "§ Wet", "path": "wetgeving/00_WETGEVING_INDEX.html", "desc": "Wetgeving"},
            ],
        }
        nav_path = tmp / "nav.json"
        nav_path.write_text(json.dumps(nav_spec_data, ensure_ascii=False), encoding="utf-8")
        run_cli("nav_sync.py", ["--dir", str(tmp), "--nav", str(nav_path)])
        assert (tmp / "START_HIER.html").exists()

        # 10. standalone_packager.py
        st_out = tmp / "DEMO_STANDALONE.html"
        run_cli("standalone_packager.py", ["--src-dir", str(tmp), "--nav", str(nav_path), "--out", str(st_out)])

        # 11. Full Offline Playwright QA across ALL interactive outputs!
        with sync_playwright() as p:
            b = p.chromium.launch(channel="chrome", headless=True)
            ctx = b.new_context(viewport={"width": 1440, "height": 900}, offline=True)
            ctx.route("**/*", lambda r: r.abort() if r.request.url.startswith(("http://", "https://")) else r.continue_())

            def open_clean(path: Path):
                pg = ctx.new_page()
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
                pg.goto(path.as_uri(), wait_until="load")
                pg.wait_for_timeout(200)
                return pg, errs

            # BoxFase Boom live growth + zero inner scroll + hover jump
            p1, e1 = open_clean(bf_out)
            h0 = p1.evaluate("() => Math.round(parseFloat(document.querySelector('.bf-box[data-id=\"H2\"]').style.height))")
            p1.locator('.bf-box[data-id="H2"] .t-row:has-text("Diepe tak")').click()
            p1.locator('.bf-box[data-id="H3"]').hover()
            p1.wait_for_timeout(120)
            bf_ok = p1.evaluate("""() => {
                const g = id => { const el=document.querySelector(`.bf-box[data-id="${id}"]`); return {h:parseFloat(el.style.height), bot:parseFloat(el.style.top)+parseFloat(el.style.height), ov:el.scrollHeight-el.clientHeight}; };
                const H1=g('H1'),H2=g('H2'),H3=g('H3'),H5=g('H5'),H7=g('H7');
                return H2.h > 376 && Math.round(H2.bot)===Math.round(H5.bot) && Math.round(H2.bot)===Math.round(H7.bot) && Math.abs(H1.bot-H3.bot)<=1 && Math.max(H1.ov,H2.ov,H3.ov,H5.ov,H7.ov)<=1 && document.querySelectorAll('.j-group.show').length===1;
            }""")
            assert bf_ok and not e1, f"BoxFase fail errs={e1}"

            # Drill MCQ + Flashcard
            p3, e3 = open_clean(dr_out)
            p3.locator(".opt").first.click()
            assert "Score: 1/1" in p3.locator("#st-score").inner_text() and not e3

            # Akten-Trainer click error
            p4, e4 = open_clean(ak_out)
            p4.locator('.clause[data-id="e1"]').click()
            assert "1 / 1 fouten gevonden" in p4.locator("#tot-prog").inner_text() and not e4

            # SyllaCette Standalone Video Bundle (click card -> opens GBA SP console inside iframe)
            pv, ev = open_clean(vid_bundle)
            pv.locator('button:has-text("Open offline video")').first.click()
            pv.frame_locator("#vid-frame").locator("#btn-play").wait_for(state="visible", timeout=8000)
            assert not ev, f"Video bundle errors: {ev}"

            # Studiepakket Standalone (all 6 tabs + wetgeving modal)
            ps, es = open_clean(st_out)
            ps.frame_locator("#app-frame").locator('.bf-box[data-id="H2"]').wait_for(state="visible", timeout=8000)
            for lbl, sel in [("02 Schema", "#vorige-examenvragen"), ("03 Drill", ".opt"), ("04 Akten", ".clause"), ("05 Markeer", ".ch-card"), ("§ Wet", 'a:has-text("Demo Wetboek")')]:
                ps.locator("button", has_text=lbl).click()
                ps.frame_locator("#app-frame").locator(sel).first.wait_for(state="visible", timeout=8000)
            ps.frame_locator("#app-frame").locator('a:has-text("Demo Wetboek")').click()
            ps.frame_locator("#modal-frame").locator('h1:has-text("Demo Wetboek")').wait_for(state="visible", timeout=8000)
            assert not es, f"Standalone errors: {es}"
            b.close()

    print("\nALL_10_THEMISYNAPSE_TOOLS_QA_PASS=True")


if __name__ == "__main__":
    main()
