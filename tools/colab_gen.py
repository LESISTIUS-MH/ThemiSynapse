"""ThemiSynapse — Generic Google Colab Whisper Notebook Generator.

Scans a course folder for audio/video files and emits a ready-to-run
`transcribe_colab.ipynb` using Colab's native PyTorch GPU + `openai-whisper`
(`turbo` = large-v3-turbo, avoiding ctranslate2/CUDA mismatch bugs),
with resumable progress and automatic 1-click `transcripts.zip` export.

Usage:
    python tools/colab_gen.py --course "Verbintenissenrecht 2027" \
        --drive-folder "Verbintenissenrecht_Audio" \
        --audio-dir ./INBOX --out ./transcribe_colab.ipynb \
        --lang nl --prompt "Belgisch verbintenissenrecht, Boek 5 BW, ..."
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

MEDIA_EXTS = {".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac", ".mp4", ".mkv", ".webm"}


def discover_media(audio_dir: Path | None) -> list[Path]:
    if not audio_dir or not audio_dir.exists():
        return []
    found = [
        p for p in sorted(audio_dir.rglob("*"))
        if p.is_file() and p.suffix.lower() in MEDIA_EXTS and "(1)." not in p.name
    ]
    return found


def make_cell(cell_type: str, source_text: str) -> dict:
    lines = [line + "\n" for line in source_text.splitlines()]
    if lines:
        lines[-1] = lines[-1].rstrip("\n")
    cell = {"cell_type": cell_type, "metadata": {}, "source": lines}
    if cell_type == "code":
        cell["execution_count"] = None
        cell["outputs"] = []
    return cell


def build_notebook(
    course: str,
    drive_folder: str,
    lang: str,
    prompt: str,
    model: str,
    detected_count: int,
) -> dict:
    intro_md = f"""# {course} — ThemiSynapse Batch Transcriptie (Google Colab)

Gebruikt Colab's eigen **PyTorch GPU + `openai-whisper` (`{model}`)** — geen `ctranslate2`/`libcublas`-fouten, 100% hervatbaar, en pakt op het einde automatisch **1 enkele `transcripts.zip`** in voor 1-klik download.

### 3 stappen voor de student:
1. Upload je opnames{f" ({detected_count} bestanden gevonden)" if detected_count else ""} naar Google Drive in **`MyDrive/{drive_folder}`**.
2. Open deze notebook in [Google Colab](https://colab.research.google.com/) en kies **Runtime → Runtimetype wijzigen → T4 GPU** (of L4/A100).
3. Klik **Runtime → Alles uitvoeren**. Op het einde downloadt je browser automatisch **`transcripts.zip`** — pak die uit in `transcripts/` in je vakmap en zeg **`klaar`** tegen de AI.
"""

    cell1 = """# @title 1. GPU-check & installatie (openai-whisper op Colab PyTorch GPU)
import subprocess, sys, torch

assert torch.cuda.is_available(), "GEEN GPU GEVONDEN! Ga naar Runtime -> Runtimetype wijzigen -> T4/L4 GPU."
print("GPU actief:", torch.cuda.get_device_name(0), "| PyTorch CUDA:", torch.version.cuda)

subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", "-U", "openai-whisper"])
print("openai-whisper klaar.")
"""

    cell2 = f"""# @title 2. Google Drive koppelen & opnames chronologisch ordenen
import re
from pathlib import Path
from google.colab import drive

drive.mount("/content/drive")

AUDIO_DIR = Path("/content/drive/MyDrive/{drive_folder}")  # @param {{type:"string"}}
OUT_DIR = AUDIO_DIR / "transcripts"
OUT_DIR.mkdir(parents=True, exist_ok=True)
assert AUDIO_DIR.exists(), f"Map niet gevonden op Google Drive: {{AUDIO_DIR}}"

MEDIA_EXTS = {{".mp3", ".m4a", ".wav", ".ogg", ".flac", ".aac", ".mp4", ".mkv", ".webm"}}
MONTHS = {{
    "januari": 1, "februari": 2, "maart": 3, "april": 4, "mei": 5, "juni": 6,
    "juli": 7, "augustus": 8, "september": 9, "oktober": 10, "november": 11, "december": 12,
    "janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6,
    "juillet": 7, "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12,
}}

def chrono_key(p: Path):
    low = p.name.lower()
    m = re.search(r"(\\d{{1,2}})\\s+([a-zà-ÿ]+)\\s+(\\d{{4}}).*?(\\d{{4,6}})?", low)
    if m and m.group(2) in MONTHS:
        return (int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)), int(m.group(4) or 0), low)
    m2 = re.search(r"(\\d{{4}})[-_. ](\\d{{1,2}})[-_. ](\\d{{1,2}})", low)
    if m2:
        return (int(m2.group(1)), int(m2.group(2)), int(m2.group(3)), 0, low)
    return (9999, 99, 99, 0, low)

media_files = sorted(
    [p for p in AUDIO_DIR.iterdir() if p.is_file() and p.suffix.lower() in MEDIA_EXTS and "(1)." not in p.name],
    key=chrono_key,
)
print(f"Gevonden unieke opnames: {{len(media_files)}}")
for i, p in enumerate(media_files, 1):
    done = (OUT_DIR / f"{{i:02d}}_{{p.stem}}.segments.json").exists()
    print(f"  {{i:02d}}. {{'[KLAAR]' if done else '[TE DOEN]'}} {{p.name}} ({{p.stat().st_size / 1e6:.1f}} MB)")
"""

    prompt_escaped = json.dumps(prompt, ensure_ascii=False)
    cell3 = f"""# @title 3. Batch transcriberen met exacte woord-timestamps (hervatbaar)
import hashlib, json, time, whisper

MODEL_NAME = "{model}"  # @param ["turbo", "large-v3", "medium"]
LANGUAGE = "{lang}"  # @param ["nl", "fr", "en"]
COURSE_PROMPT = {prompt_escaped}

def fmt_hms(sec: float) -> str:
    s = max(0, int(sec))
    h, rem = divmod(s, 3600)
    m, s = divmod(rem, 60)
    return f"{{h:02d}}:{{m:02d}}:{{s:02d}}"

def sha256_short(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()[:16]

print(f"Laden van Whisper '{{MODEL_NAME}}' op GPU...")
model = whisper.load_model(MODEL_NAME, device="cuda")

for idx, src in enumerate(media_files, 1):
    stem = f"{{idx:02d}}_{{src.stem}}"
    seg_path = OUT_DIR / f"{{stem}}.segments.json"
    txt_path = OUT_DIR / f"{{stem}}.transcript.txt"
    if seg_path.exists() and txt_path.exists():
        print(f"[SKIP] {{stem}} al klaar.")
        continue

    t0 = time.time()
    print(f"\\n[{{idx:02d}}/{{len(media_files):02d}}] Transcriberen: {{src.name}} ...")
    res = model.transcribe(
        str(src),
        language=LANGUAGE,
        initial_prompt=COURSE_PROMPT or None,
        word_timestamps=True,
        condition_on_previous_text=True,
        fp16=True,
        verbose=False,
    )
    segs = res.get("segments", [])
    dur = segs[-1]["end"] if segs else 0.0
    sha = sha256_short(src)

    payload = {{
        "source_file": src.name,
        "sha256_short": sha,
        "duration": dur,
        "language": LANGUAGE,
        "model": MODEL_NAME,
        "segments": [
            {{
                "id": s.get("id"),
                "start": round(float(s.get("start", 0.0)), 3),
                "end": round(float(s.get("end", 0.0)), 3),
                "text": (s.get("text") or "").strip(),
                "words": [
                    {{
                        "word": w.get("word", ""),
                        "start": round(float(w.get("start", 0.0)), 3),
                        "end": round(float(w.get("end", 0.0)), 3),
                    }}
                    for w in (s.get("words") or [])
                ],
            }}
            for s in segs
        ],
    }}
    seg_path.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    lines = [
        f"# Opname {{idx:02d}}: {{src.name}}",
        f"# Duur: {{fmt_hms(dur)}} ({{dur:.1f}}s) | SHA256[:16]: {{sha}}",
        "",
    ]
    for s in payload["segments"]:
        if s["text"]:
            lines.append(f"[{{fmt_hms(s['start'])}}] {{s['text']}}")
    txt_path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    print(f"  Klaar in {{time.time() - t0:.1f}}s -> {{len(segs)}} segmenten ({{fmt_hms(dur)}})")
"""

    cell4 = """# @title 4. Alles verpakken in 1 enkele transcripts.zip & downloaden
import zipfile
from google.colab import files

zip_path = AUDIO_DIR / "transcripts.zip"
produced = sorted(list(OUT_DIR.glob("*.transcript.txt")) + list(OUT_DIR.glob("*.segments.json")))
with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for f in produced:
        zf.write(f, arcname=f.name)

print(f"KLAAR! {len(produced)} bestanden verpakt in {zip_path} ({zip_path.stat().st_size / 1e6:.2f} MB)")
print("Download start automatisch (anders haal transcripts.zip op uit Google Drive).")
files.download(str(zip_path))
"""

    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "accelerator": "GPU",
        },
        "cells": [
            make_cell("markdown", intro_md),
            make_cell("code", cell1),
            make_cell("code", cell2),
            make_cell("code", cell3),
            make_cell("code", cell4),
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Generate a ThemiSynapse Google Colab Whisper notebook.")
    ap.add_argument("--course", required=True, help="Course title (e.g. 'Strafprocesrecht 2026-2027')")
    ap.add_argument("--drive-folder", required=True, help="Folder name under Google Drive MyDrive/")
    ap.add_argument("--audio-dir", type=Path, default=None, help="Optional local folder to scan for audio/video")
    ap.add_argument("--out", type=Path, default=Path("transcribe_colab.ipynb"), help="Output .ipynb path")
    ap.add_argument("--lang", default="nl", choices=["nl", "fr", "en"], help="Primary lecture language")
    ap.add_argument("--model", default="turbo", choices=["turbo", "large-v3", "medium"], help="Whisper model")
    ap.add_argument("--prompt", default="", help="Course-specific legal vocabulary prompt for higher ASR accuracy")
    args = ap.parse_args()

    media = discover_media(args.audio_dir)
    nb = build_notebook(
        course=args.course,
        drive_folder=args.drive_folder,
        lang=args.lang,
        prompt=args.prompt,
        model=args.model,
        detected_count=len(media),
    )
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"GENERATED {args.out} ({len(media)} local media files detected, model={args.model}, lang={args.lang})")


if __name__ == "__main__":
    main()
