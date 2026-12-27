# ThemiSynapse — Master Bootstrap-Instructies (Belgisch Rechten Vak-Brein)

> **Essentie:** Van een rommelige map vol ruwe lesbestanden van **dit academiejaar** volautomatisch één **geverifieerd, gestructureerd, 100% offline Vak-Brein** bouwen voor een Belgisch rechtenvak. Zodra het Brein staat, kan elke vraag foutloos beantwoord en elk studiemiddel met 1 commando gegenereerd worden.

---

## DEEL 1 — 1-Minuut Voorbereiding door de Student

1. **Maak een nieuwe vakmap** (bv. `Verbintenissenrecht_2027/`) met daarin één map **`INBOX/`**.
2. **Maak een screenshot** van de mappenstructuur op Canvas / het uni-platform *(vóórdat je alles downloadt)*.
3. **Gooi alles van DIT academiejaar rechtstreeks in `INBOX/`** *(je hoeft niets te sorteren! ⚠️ **NOOIT** materiaal van vorige jaren in `INBOX/` zetten!)*:
   - Alle PowerPoints (`.pptx` / `.pdf`), cursusdocs, PDF's, handboek (indien digitaal)
   - Alle mails/aankondigingen én de officiële **`niet te kennen`-lijst / examenscope**
   - De **Canvas-screenshot**
   - Alle audio-/video-opnames van lessen & werkcolleges *(tip: Chrome-extensie **Video DownloadHelper**)*
4. **Kopieer de map `ThemiSynapse/` (of laat de AI ze lokaal/via GitHub koppelen)** zodat `THEMISYNAPSE_BOOTSTRAP.md`, `references/` (de 3 Master-lijsten) en `tools/` beschikbaar zijn.
5. **Plak de 3 regels uit [`START_PROMPT.txt`](./START_PROMPT.txt)** in je AI-chat. Klaar!

*(Oude examenvragen van vorige jaren? Bewaar ze nog even apart — die drop je pas ná Stap 7 in `vorige_examens/` zodat de AI ze streng kan toetsen op het geldende recht van dit academiejaar.)*

---

## DEEL 2 — Autonome AI-Pijplijn (Hervatbaar via `STATUS.md`)

**Gouden uitvoeringsregels voor de AI-agent:**
- **Hervatbare `STATUS.md`:** Maak direct `STATUS.md` aan in de vakmap en vink elke stap meteen af (`[x] Stap X`). Als een nieuwe chat opent en de gebruiker **`ga verder`** zegt, lees eerst `STATUS.md` en hervat exact bij de eerstvolgende `[ ]`-stap zonder dubbel werk.
- **Anti-Context-Overflow (Verplicht bij > 5 opnames):** Lees of verwerk **nooit** 10–20 volledige transcripties tegelijk in één hoofdcontext! Gebruik altijd **Python-scripts** of **parallelle research-subagents in batches van max. 4–5 opnames** voor extractie, wetgevings-scans, ASR-correctie en inhoudstafel-bouw.
- **Stille Omgevings-check:** Controleer aan de start van Blok A kort `python --version`, `playwright` en `imageio-ffmpeg`; noteer ontbrekende optionele packages pas als ze echt nodig zijn.
- **2-Blokken Flow:** Voer **Blok A (Stap 0 → 2)** zonder vragen uit → **pauzeer enkel voor Google Colab** → zodra de student `transcripts.zip` (of transcripties in `transcripts/`) plaatst en **`klaar`** zegt, voer je **Blok B (Stap 3 → 7)** volledig autonoom uit.

---

### BLOK A — Setup, Scope-Lock & Colab-Notebook *(Auto-Run)*

#### Stap 0 — Workspace, Tools & Permanente Configuratie
1. Controleer of alle 10 herbruikbare scripts in `tools/` aanwezig zijn (`colab_gen.py`, `justel_fetcher.py`, `boxfase_boom.py`, `schema_page_gen.py`, `drill_gen.py`, `akte_trainer_gen.py`, `markeerkaart_gen.py`, `syllacette_gen.py`, `nav_sync.py`, `standalone_packager.py`) en de 3 Master-lijsten in `references/`. Als de student een GitHub-URL van `ThemiSynapse` meegaf en ze ontbreken lokaal, clone ze automatisch.
2. Selecteer op basis van dit vak de relevante items uit de 3 Master-lijsten in `references/`:
   - `github_repos_standalone_tools_master_list.md`
   - `rules_design_laws_creative_mindset_master_list.md`
   - `agent_skills_plugins_orchestrators_master_list.md`
3. Leg ze permanent vast in de vakmap:
   - Root `GEMINI.md` / `AGENTS.md` (met expliciete verplichting om de regels, skills en `tools/` te gebruiken)
   - `.agents/rules/` (`always_on`: scope/grounding, offline/QA, UI-leesbaarheid & Schema-Type Fit)
   - `.agents/skills/` (enkel de geselecteerde relevante skills)
4. Maak `STATUS.md` aan en vink `[x] Stap 0` af.

#### Stap 1 — Inventaris & Scope-Lock (`ONLY THIS YEAR`)
1. Scan alles in `INBOX/` (en de hoofdmap): Canvas-screenshot, mails, PPT's, PDF's (`PyMuPDF`/`fitz`), en eventuele `niet te kennen`-lijst.
2. Schrijf `00_SCOPE_EN_INVENTARIS.md` met:
   - Vaknaam, vakcode, professor, academiejaar, **geldend recht / datumgrens**
   - Examendata, examenvorm(en) en wetboekregels
   - Volledige lijst van **uitgesloten (`NIET TE KENNEN`)** randnummers/onderwerpen + eventuele vervangende samenvattingen
   - Chronologische inventaris van alle media-opnames met exacte datum-labels **`Dag DD/MM, HHuMM`** *(nooit `"Studieles X"`)*.
3. Vink `[x] Stap 1` af in `STATUS.md`.

#### Stap 2 — Google Colab Notebook Genereren (`tools/colab_gen.py`)
1. Controleer of er audio-/videobestanden zijn zonder `.transcript.txt` + `.segments.json`.
   - *Alle opnames al getranscribeerd (of geen audio aanwezig)?* Vink `[x] Stap 2` af en ga **zonder pauze** direct door naar **Blok B (Stap 3)**.
2. Draai anders het meegeleverde script met vak-specifieke juridische kerntermen in `--prompt` (voor veel betere spraakherkenning):
   ```powershell
   python tools/colab_gen.py --course "<Vaknaam Jaar>" --drive-folder "<Vak_Audio>" --audio-dir ./INBOX --out ./transcribe_colab.ipynb --lang nl --prompt "<kerntermen, wetboeken, professor>"
   ```
3. Vink `[x] Stap 2` af in `STATUS.md`.

---

### ⏸️ ENIGE VERPLICHTE PAUZE — Google Colab (Student)

Sluit Blok A af met deze exacte, korte 4-stappen boodschap:
1. Upload je opnames uit `INBOX/` naar Google Drive in **`MyDrive/<Vak_Audio>`**.
2. Open **`transcribe_colab.ipynb`** in Google Colab → kies **Runtime → Runtimetype wijzigen → T4 GPU** → klik **Runtime → Alles uitvoeren**.
3. Op het einde downloadt je browser automatisch **1 enkele `transcripts.zip`** — zet die zip in je vakmap *(of pak uit in `transcripts/`)* en antwoord **`klaar`**.

---

### BLOK B — Het Vak-Brein Voltooien *(Auto-Run na `klaar`)*

#### Stap 3 — Transcripties uitpakken + Wetgeving & Rechtspraak Lokaal Downloaden (`tools/justel_fetcher.py`)
1. Als `transcripts.zip` aanwezig is, pak die automatisch uit naar `transcripts/` (en bewaar ruwe originelen intact).
2. Scan **in batches** (via Python-script + parallelle subagents) álle cursusdocumenten en transcripties op:
   - Alle vermelde Belgische & internationale wetten, wetboeken, decreten, KB's, verdragen en artikelen
   - Alle vermelde arresten/rechtspraak (Cass., GwH, EHRM, HvJ EU, RvS) met datum en kernregel
3. Schrijf `00_RECHTSPRAAK_EN_WETGEVING_LIJST.md` en `wetgeving/manifest.json` en draai:
   ```powershell
   python tools/justel_fetcher.py --manifest wetgeving/manifest.json --out-dir wetgeving
   ```
   - Dit downloadt alle geconsolideerde Justel-teksten beleefd en schoon (0 externe assets), markeert eventuele anti-bot bronnen transparant, en genereert meteen `wetgeving/00_WETGEVING_INDEX.html`.
4. Vink `[x] Stap 3` af in `STATUS.md`.

#### Stap 4 — Dual-Source Transcriptie-Correctie (ASR-Opschoning)
1. Draai per batch (4–5 opnames per batch) een terminologie-audit op alle transcripties door te kruischecken met **zowel** de cursusdocs **als** de lokaal gedownloade wetgeving/rechtspraak.
2. Sla alle systematische correcties op in `transcripts/terminologie_correcties.json` (bv. spraakfouten op Latijnse/juridische termen, verkeerd herkende artikelnummers, arrestnamen) en pas ze toe op de opgeschoonde kopieën (`transcripts_clean/`), terwijl de ruwe bronbestanden ongewijzigd blijven.
3. Vink `[x] Stap 4` af in `STATUS.md`.

#### Stap 5 — Volledige Decimale Inhoudstafel (`1.` → `1.1` → `1.1.1`)
1. Stel vanuit alle gecorrigeerde transcripties (in batches) en cursusdocumenten de **volledige decimale inhoudstafel** op, strikt volgens de **hoofdstukstructuur van de cursus** (`1.`, `1.1`, `1.1.1`, `1.1.1.1`, ...).
2. Voeg bij elk punt toe:
   - Exacte opnamedatum + timestamp (`Dag DD/MM, HHuMM · MM:SS`)
   - Geverifieerde 2026-wetsartikelen & sleutelarresten
   - `NIET TE KENNEN`-markering voor uitgesloten randnummers
   - Exacte knipgrenzen wanneer een opname halverwege van hoofdstuk wisselt
3. Schrijf zowel `01_DECIMALE_INHOUDSTAFEL.md` als een machine-leesbare `boxfase_boom.json` voor het Vak-Brein.
4. Vink `[x] Stap 5` af in `STATUS.md`.

#### Stap 6 — Schone Map-Herstructurering (`Pre-Build Freeze`) + `START_HIER.html`
1. Orden de bestanden uit `INBOX/` één keer definitief in een schone, stabiele mappenstructuur (gebaseerd op je Canvas-screenshot of hoofdstukindeling):
   - `cursus/` *(PPT's, PDF's, mails, Canvas-screenshot)*
   - `audio/` *(ruwe opnames)*
   - `transcripts/` & `transcripts_clean/`
   - `wetgeving/` *(lokale Justel-HTML's + `00_WETGEVING_INDEX.html`)*
   - `vorige_examens/` *(leeg klaarstaan voor Stap 7 optie 5)*
2. Bouw direct alvast de interactieve **BoxFase × Uitklapbare Boom** via `tools/boxfase_boom.py` én een simpel `START_HIER.html`-overzicht zodat de student meteen kan openen en klikken.
3. Draai verplichte **offline Playwright + visuele screenshot-QA** op de gegenereerde HTML's (`0` fouten, `0` netwerkcalls).
4. Vink `[x] Stap 6` en `[x] Stap 7` af in `STATUS.md`.

#### Stap 7 — Vak-Brein Klaar & Keuzemenu (`Typ 1–6`)
Rapporteer kort de geverifieerde aantallen (opnames, wetteksten, arresten, hoofdstukken, uitgesloten randnummers) met klikbare `file:///`-links, en toon dit compacte keuzemenu *(elk item heeft nu zijn eigen kant-en-klare generator in `tools/`)*:
1. **Schema-pagina's per hoofdstuk (`tools/schema_page_gen.py` → `HTML` + `PDF`)** — volgens *Schema-Type Fit* (organogram / tijdlijn / matrix / beslisboom) + letterlijke lokale wetteksten + (na optie 5) vorige examenvragen.
2. **SyllaCette Lesvideo's (`tools/syllacette_gen.py` → `player`, `hub`, `bundle`)** — op echte lesaudio (ook bij gebrek aan PPT's), opgeknipt per hoofdstuk/subonderwerp, met toggle *Hoofdstukvolgorde ↔ Opnamevolgorde* + aparte `VIDEOS_STANDALONE.html`.
3. **Wetboek-Atlas & 4-Kleuren Markeerkaart (`tools/markeerkaart_gen.py` → `HTML` + `PDF`)** — papieren wetboek-markeergids + optionele rechtspraak-annotaties of alle uitzonderingen per regel.
4. **Examen-Drill & Praktische Akten-Trainer (`tools/drill_gen.py` & `tools/akte_trainer_gen.py`)** — meerkeuze + flashcards + interactieve *Vind-de-Fouten* procedure-akten op het geldende recht van dit academiejaar.
5. **Vorige Examenvragen Auditen** — student dropt oude examens in `vorige_examens/`; AI verbetert/filtert elke vraag op het geldende recht en integreert ze via `tools/schema_page_gen.py` (groen = juist + regel/arrest, rood = fout + uitleg, paars = open vragen).
6. **Unified Topbar & 100% Offline Standalone HTML (`tools/nav_sync.py` + `tools/standalone_packager.py`)** — 1-rij navigatie + `START_HIER.html` + 1 deelbaar offline bestand voor alle pagina's, PDF's en wetgeving (strikt gescheiden van de aparte Video-standalone).

---

## DEEL 3 — Permanente Kwaliteits- & Veiligheidsregels (Altijd Actief)

1. **Actie-eerst & beknopt (`i-have-adhd` + `Caveman`):** Lead met status/antwoord; geen filler; klikbare `file:///`-links.
2. **Anti-overengineering (`Ponytail`):** Native stdlib & browser-API's (`DecompressionStream('gzip')`, `Blob`, `srcdoc`, CSS Grid/Flex) boven zware dependencies.
3. **100% Offline & Zero External Calls:** Geen Google Fonts, geen CDN's, geen hardcoded gebruikerspaden. Alle HTML's moeten slagen voor Playwright `offline=True` met `http://` & `https://` geblokkeerd en **0 fouten**.
4. **Dual-Source Grounding & Zero Hallucination:** Verifieer elk wetsartikel, arrest en termijn tegen lokale bronnen; markeer niet-geverifieerde info altijd als `UNVERIFIED`.
5. **4 Verplichte UI-Leesbaarheidsregels:**
   - *Asymmetric Heading Spacing (2:1–3:1)*
   - *Line-Per-Item Enumeration* (nooit `(1) ..., (2) ...` inline)
   - *Balanced Meta-Grids & Zero Raw Markdown* (nooit rauwe backticks/sterretjes in HTML)
   - *Schema-Type Fit* (organogram/piramide voor structuren, tijdlijn voor chronologie/verjaring, matrix voor bevoegdheden, beslisboom enkel bij echte JA/NEE-beslislogica).
6. **Verplichte Playwright + Visuele QA:** Verklaar geen enkele HTML/PDF klaar zonder geautomatiseerde offline browsercheck én visuele screenshot-inspectie.
7. **Privacy- & Copyright-isolatie:** Push nooit lesopnames, transcripties, cursus-PDF's, handboeken of `.env`-sleutels naar een publieke GitHub-repository.
