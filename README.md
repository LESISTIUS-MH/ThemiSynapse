<p align="center">
  <img src="./assets/themisynapse-banner.png" alt="ThemiSynapse — Belgisch Rechten Vak-Brein" width="100%" />
</p>

# ThemiSynapse

**Van ruwe cursusmap (`INBOX/`) naar een 100% offline Belgisch Rechten Vak-Brein + complete studie-suite.**

`ThemiSynapse` is een herbruikbare, zero-dependency (Python 3.10+ stdlib) AI-bootstrap-kit & complete gereedschapskist voor Belgische rechtenstudenten. Je dropt alle bestanden van **dit academiejaar** in `INBOX/`, plakt de 3 regels uit [`START_PROMPT.txt`](./START_PROMPT.txt) in je AI-agent, en de AI bouwt autonoom je volledige Vak-Brein én alle bijhorende offline studietools.

## Complete 10-Tool Architectuur (`tools/`)

| # | Tool | Functie |
|---|---|---|
| 1 | [`tools/colab_gen.py`](./tools/colab_gen.py) | Genereert `transcribe_colab.ipynb` (`openai-whisper` `turbo` op Colab GPU + 1-klik `transcripts.zip`). |
| 2 | [`tools/justel_fetcher.py`](./tools/justel_fetcher.py) | Beleefde Belgische Justel-downloader & offline sanitizer + zoekbare `00_WETGEVING_INDEX.html`. |
| 3 | [`tools/boxfase_boom.py`](./tools/boxfase_boom.py) | Meegroeiende, zero-inner-scroll **BoxFase × Uitklapbare Decimale Boom** HTML met hover-spronglijnen & `/` zoeken. |
| 4 | [`tools/schema_page_gen.py`](./tools/schema_page_gen.py) | Editorial Vox **Schema-pagina's** (organogram/tijdlijn/matrix/beslisboom) + vorige examenvragen (groen/rood/paars) + letterlijke Justel-artikelen + A4 PDF. |
| 5 | [`tools/drill_gen.py`](./tools/drill_gen.py) | 100% offline **Examen-Simulator (MCQ) & Active-Recall Flashcards** met score/mastery in `localStorage`. |
| 6 | [`tools/akte_trainer_gen.py`](./tools/akte_trainer_gen.py) | 100% offline **Praktische Proef / Vind-de-Fouten Akten-Trainer** met klikbare foutpassages, correcties & voortgang. |
| 7 | [`tools/markeerkaart_gen.py`](./tools/markeerkaart_gen.py) | 100% offline, printklare **4-Kleuren Papieren Wetboek Markeerkaart & Artikel-Atlas** (+ A4 PDF). |
| 8 | [`tools/syllacette_gen.py`](./tools/syllacette_gen.py) | **SyllaCette Lesvideo-speler** (Apple × GBA SP console, 5 colorways, `CC`/`TX`/`§`, skip-segments, FFmpeg `-write_xing 1`), **Video-Hub** (*Hoofdstuk ↔ Opnamevolgorde*) & **VIDEOS_STANDALONE.html**. |
| 9 | [`tools/nav_sync.py`](./tools/nav_sync.py) | Synchroniseert een strakke 1-rij navigatiebalk over alle pagina's én genereert **`START_HIER.html`**. |
| 10 | [`tools/standalone_packager.py`](./tools/standalone_packager.py) | Bundelt alle HTML-pagina's, PDF's en lokale `wetgeving/` in **één 100% offline `file:///` Standalone HTML** (`DecompressionStream('gzip')` + `srcdoc`). |

## Snelstart bij een nieuw rechtenvak
1. Maak een map voor het vak met submap `INBOX/` en drop daarin alle bestanden van **dit academiejaar** (+ Canvas-screenshot + lesaudio).
2. Open die vakmap in je AI-agent en plak deze 1-regel opdracht (de AI haalt `ThemiSynapse` zelf binnen):
   ```text
   Clone https://github.com/LESISTIUS-MH/ThemiSynapse.git in deze map (in .themisynapse/) en voer .themisynapse/START_PROMPT.txt volledig uit op deze vakmap.
   ```
   *(Of gebruik rechtstreeks [`START_PROMPT.txt`](./START_PROMPT.txt) als je deze repo al lokaal hebt.)*
3. Draai één keer `transcribe_colab.ipynb` in Google Colab, zet de gedownloade `transcripts.zip` in je vakmap en antwoord `klaar`.
4. De AI werkt autonoom `STATUS.md` af tot je Vak-Brein klaarstaat, en bouwt daarna op 1 commando elk studiemiddel uit de 10 tools hierboven.

## Testen & Offline QA
```powershell
python tests/test_tools.py
```
Verifieert alle 10 CLI-tools én test alle gegenereerde HTML's en Standalone-pakketten in headless Chromium met `offline=True` en alle externe netwerkverzoeken geblokkeerd (`0` fouten).
