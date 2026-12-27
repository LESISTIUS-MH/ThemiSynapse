"""ThemiSynapse — Polite Belgian Justel Legislation Fetcher & Offline Index Builder.

Reads a JSON manifest of course legislation, politely downloads consolidated
official Belgian Justel texts (with rate limiting, HTTP 429 backoff, and
exclusion of German translations/errata), sanitizes legacy iso-8859-1 HTML into
100% offline Editorial Vox HTML (0 external network calls), transparently marks
anti-bot / external-only sources, and compiles `00_WETGEVING_INDEX.html`.

Manifest schema (`manifest.json`):
{
  "course": "Belgisch Rechtenvak 2026-2027",
  "categories": [
    {
      "id": "A",
      "title": "A. Kernwetboeken & Verdragen",
      "folder": "A_Kernwetboeken",
      "items": [
        {
          "filename": "A01_Grondwet.html",
          "title": "De Gecoördineerde Grondwet (17 februari 1994)",
          "url": "https://www.ejustice.just.fgov.be/eli/grondwet/1994/02/17/1994021048/justel"
        },
        {
          "filename": "A02_Voorbeeld_Discovery.html",
          "title": "Wet via ELI-datumzoekopdracht",
          "eli_query": {"type": "wet", "y": "1990", "m": "07", "d": "20", "include_any": ["voorlopige hechtenis"]}
        }
      ]
    }
  ]
}

Usage:
    python tools/justel_fetcher.py --manifest wetgeving/manifest.json --out-dir wetgeving
    python tools/justel_fetcher.py --manifest wetgeving/manifest.json --out-dir wetgeving --index-only
"""
from __future__ import annotations

import argparse
import html as htmllib
import json
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) ThemiSynapse-LegalStudy/1.0"
_LAST_JUSTEL_TS = 0.0


def fetch_url(url: str, delay: float = 0.85) -> tuple[int, bytes, str]:
    global _LAST_JUSTEL_TS
    if "ejustice.just.fgov.be" in url:
        wait = delay - (time.time() - _LAST_JUSTEL_TS)
        if wait > 0:
            time.sleep(wait)
        _LAST_JUSTEL_TS = time.time()

    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": UA, "Accept-Language": "nl-BE,nl;q=0.9,fr-BE;q=0.8"},
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, resp.read(), resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:
                time.sleep(3.0 * (attempt + 1))
                _LAST_JUSTEL_TS = time.time()
                continue
            return e.code, b"", ""
        except Exception as e:
            if attempt < 2:
                time.sleep(2.0)
                continue
            return -1, str(e).encode("utf-8", "replace"), ""
    return 429, b"", ""


def discover_justel_eli(query: dict) -> str | None:
    """Resolve an ELI date directory query to the first matching Dutch Justel URL."""
    eli_type = query["type"]
    y, m, d = str(query["y"]), str(query["m"]).zfill(2), str(query["d"]).zfill(2)
    include_any = [k.lower() for k in query.get("include_any", [])]
    exclude_any = [k.lower() for k in query.get("exclude_any", [])] + [
        "duitse vertaling", "traduction allemande", "erratum"
    ]
    dir_url = f"https://www.ejustice.just.fgov.be/eli/{eli_type}/{y}/{m}/{d}"
    code, raw, _ = fetch_url(dir_url)
    if code != 200:
        return None
    body = raw.decode("iso-8859-1", "replace")
    seen: set[str] = set()
    for match in re.finditer(r"(/eli/[^\"'\s<>]+/\d+/justel)", body):
        eli = match.group(1)
        if eli in seen:
            continue
        seen.add(eli)
        ctx = body[max(0, match.start() - 750): match.end() + 120]
        plain = re.sub(r"\s+", " ", htmllib.unescape(re.sub(r"<[^>]+>", " ", ctx))).lower()
        if any(ex in plain for ex in exclude_any):
            continue
        if not include_any or any(inc in plain for inc in include_any):
            return "https://www.ejustice.just.fgov.be" + eli
    return None


def sanitize_justel_html(raw_bytes: bytes, title: str, source_url: str) -> tuple[str, int]:
    """Decode Justel HTML, strip external/legacy assets, wrap in clean 100% offline HTML."""
    head_ascii = raw_bytes[:2000].decode("ascii", "ignore").lower()
    enc = "utf-8" if "utf-8" in head_ascii else "iso-8859-1"
    txt = raw_bytes.decode(enc, "replace")

    txt = re.sub(r"(?is)<script\b[^>]*>.*?</script>", "", txt)
    txt = re.sub(r"(?is)<style\b[^>]*>.*?</style>", "", txt)
    txt = re.sub(r"(?is)<link\b[^>]*>", "", txt)
    txt = re.sub(r"(?is)<form\b[^>]*>.*?</form>", "", txt)
    txt = re.sub(r"(?is)<img\b[^>]*>", "", txt)

    m_body = re.search(r"(?is)<body[^>]*>(.*)</body>", txt)
    inner = m_body.group(1) if m_body else txt
    inner = re.sub(r"(?is)<a[^>]*href=['\"][^'\"]*#top[^'\"]*['\"][^>]*>.*?</a>", "", inner)
    art_count = len(re.findall(r"(?i)\bArt\.\s*\d+", inner))

    clean = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(title)} — Offline Justel</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 26px 28px 64px;
    background: #EFECE4; color: #141413;
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 16px; line-height: 1.68;
  }}
  .doc {{
    max-width: 920px; margin: 0 auto;
    background: #FAF7F0; border: 2px solid #141413; border-radius: 14px;
    padding: 28px 34px; box-shadow: 5px 5px 0 #141413;
  }}
  .doc-bar {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif;
    border-bottom: 1.5px solid rgba(20,20,19,0.16); padding-bottom: 14px; margin-bottom: 20px;
  }}
  .doc-bar h1 {{ margin: 0 0 6px; font-size: 22px; line-height: 1.25; }}
  .doc-meta {{ font-size: 12px; color: #57534E; font-family: ui-monospace, Consolas, monospace; }}
  h1, h2, h3, h4 {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; color: #141413; }}
  a {{ color: #9B1C1C; }}
  table {{ border-collapse: collapse; width: 100%; margin: 14px 0; }}
  th, td {{ border: 1px solid rgba(20,20,19,0.2); padding: 6px 8px; text-align: left; }}
  @media print {{ body {{ background: #FFF; padding: 0; }} .doc {{ border: 0; box-shadow: none; }} }}
</style>
</head>
<body>
<article class="doc">
  <div class="doc-bar">
    <h1>{htmllib.escape(title)}</h1>
    <div class="doc-meta">ThemiSynapse · 100% Offline Geconsolideerde Wettekst · Artikelen gedetecteerd: {art_count} · Bron: {htmllib.escape(source_url)}</div>
  </div>
  <div class="doc-body">{inner}</div>
</article>
</body>
</html>
"""
    return clean, art_count


def build_index_html(course: str, results: list[dict], out_path: Path) -> None:
    sections_html = []
    total_ok = 0
    total_items = 0
    for cat in results:
        rows = []
        for it in cat["items"]:
            total_items += 1
            st = it["status"]
            if st == "downloaded":
                total_ok += 1
                badge = f'<span class="badge ok">OFFLINE · {it["size_kb"]:.1f} KB · {it["articles"]} art.</span>'
                link = f'<a class="title-link" href="{htmllib.escape(it["rel_path"])}">{htmllib.escape(it["title"])}</a>'
            else:
                badge = f'<span class="badge warn">{htmllib.escape(it["status_label"])}</span>'
                link = f'<span class="title-plain">{htmllib.escape(it["title"])}</span>'
            src_col = (
                f'<a class="src-link" href="{htmllib.escape(it["url"])}" target="_blank" rel="noopener">Bron ↗</a>'
                if it.get("url") else "—"
            )
            rows.append(
                f'<tr data-q="{htmllib.escape((it["title"] + " " + cat["title"]).lower())}">'
                f'<td>{link}</td><td>{badge}</td><td class="src-cell">{src_col}</td></tr>'
            )
        sections_html.append(
            f'<section class="cat-card"><h2>{htmllib.escape(cat["title"])}</h2>'
            f'<table><thead><tr><th>Wetgeving</th><th>Status</th><th>Bron</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></section>'
        )

    index_html = f"""<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{htmllib.escape(course)} — Offline Wetgeving-Bibliotheek</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #EFECE4; color: #141413; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, sans-serif; }}
  header {{
    position: sticky; top: 0; z-index: 40; background: rgba(250,247,240,0.96);
    border-bottom: 2px solid #141413; padding: 10px 18px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }}
  .brand {{ background: #FFF200; border: 1.5px solid #141413; border-radius: 7px; padding: 5px 10px; font-weight: 900; font-size: 12px; }}
  #q {{ width: 320px; max-width: 100%; padding: 7px 11px; border: 1.5px solid #141413; border-radius: 8px; background: #FFFDF8; font-size: 13px; }}
  main {{ max-width: 1120px; margin: 22px auto 60px; padding: 0 18px; display: flex; flex-direction: column; gap: 20px; }}
  .cat-card {{ background: #FAF7F0; border: 2px solid #141413; border-radius: 14px; overflow: hidden; box-shadow: 4px 4px 0 #141413; }}
  .cat-card h2 {{ margin: 0; background: #141413; color: #FFF200; padding: 11px 16px; font-size: 15px; }}
  table {{ width: 100%; border-collapse: collapse; }}
  th {{ text-align: left; font-size: 11px; text-transform: uppercase; color: #57534E; padding: 9px 14px; border-bottom: 1.5px solid rgba(20,20,19,0.14); }}
  td {{ padding: 10px 14px; border-bottom: 1px solid rgba(20,20,19,0.1); font-size: 13.5px; }}
  .title-link {{ color: #141413; font-weight: 700; text-decoration: none; }}
  .title-link:hover {{ color: #9B1C1C; text-decoration: underline; }}
  .title-plain {{ color: #57534E; font-weight: 600; }}
  .badge {{ font: 700 11px/1 ui-monospace, Consolas, monospace; padding: 4px 8px; border-radius: 6px; white-space: nowrap; font-variant-numeric: tabular-nums; }}
  .badge.ok {{ background: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }}
  .badge.warn {{ background: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }}
  .src-link {{ color: #24364B; font-size: 12px; font-weight: 700; white-space: nowrap; }}
</style>
</head>
<body>
<header>
  <span class="brand">§ WETGEVING · {htmllib.escape(course)} ({total_ok}/{total_items} OFFLINE)</span>
  <input id="q" type="search" placeholder="Zoek wetboek, wet, decreet of verdrag…" autocomplete="off" />
</header>
<main>{"".join(sections_html)}</main>
<script>
const q = document.getElementById('q');
q.addEventListener('input', () => {{
  const v = q.value.trim().toLowerCase();
  document.querySelectorAll('tbody tr').forEach(tr => {{
    tr.style.display = (!v || tr.dataset.q.includes(v)) ? '' : 'none';
  }});
}});
</script>
</body>
</html>
"""
    out_path.write_text(index_html, encoding="utf-8")


def process_manifest(manifest_path: Path, out_dir: Path, index_only: bool = False) -> dict:
    spec = json.loads(manifest_path.read_text(encoding="utf-8"))
    course = spec.get("course", "Belgisch Recht")
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    ok_count = 0

    for cat in spec.get("categories", []):
        sub = out_dir / cat.get("folder", cat["id"])
        sub.mkdir(parents=True, exist_ok=True)
        cat_res = {"id": cat["id"], "title": cat["title"], "items": []}

        for it in cat.get("items", []):
            fname = it["filename"]
            target = sub / fname
            rel_path = f"{sub.name}/{fname}"
            url = it.get("url", "")
            status = "missing"
            status_label = "Niet gedownload"
            articles = 0

            if it.get("local_html"):
                # Optional inline/local fixture mode (useful for offline tests or pre-saved files)
                clean, articles = sanitize_justel_html(it["local_html"].encode("utf-8"), it["title"], url or "lokaal")
                target.write_text(clean, encoding="utf-8")
                status = "downloaded"
            elif target.exists() and (index_only or not it.get("force")):
                txt = target.read_text(encoding="utf-8", errors="ignore")
                articles = len(re.findall(r"(?i)\bArt\.\s*\d+", txt))
                status = "downloaded"
            elif not index_only:
                if not url and it.get("eli_query"):
                    url = discover_justel_eli(it["eli_query"]) or ""
                if url:
                    code, raw, _ = fetch_url(url)
                    if code == 200 and len(raw) > 500:
                        clean, articles = sanitize_justel_html(raw, it["title"], url)
                        target.write_text(clean, encoding="utf-8")
                        status = "downloaded"
                    else:
                        status = "blocked"
                        status_label = f"HTTP {code} / anti-bot — open bron"
                else:
                    status = "unresolved"
                    status_label = "ELI niet gevonden — controleer URL"

            size_kb = (target.stat().st_size / 1024.0) if target.exists() else 0.0
            if status == "downloaded":
                ok_count += 1
            cat_res["items"].append({
                "title": it["title"],
                "rel_path": rel_path,
                "url": url,
                "status": status,
                "status_label": status_label,
                "size_kb": size_kb,
                "articles": articles,
            })
        results.append(cat_res)

    idx_path = out_dir / "00_WETGEVING_INDEX.html"
    build_index_html(course, results, idx_path)
    return {"index": str(idx_path), "downloaded": ok_count, "categories": len(results)}


def main() -> None:
    ap = argparse.ArgumentParser(description="Fetch Belgian Justel legislation & build offline index.")
    ap.add_argument("--manifest", type=Path, required=True, help="Path to wetgeving/manifest.json")
    ap.add_argument("--out-dir", type=Path, required=True, help="Target wetgeving/ directory")
    ap.add_argument("--index-only", action="store_true", help="Only rebuild 00_WETGEVING_INDEX.html without network calls")
    args = ap.parse_args()
    summary = process_manifest(args.manifest, args.out_dir, index_only=args.index_only)
    print(f"JUSTEL_FETCHER_OK: {summary}")


if __name__ == "__main__":
    main()
