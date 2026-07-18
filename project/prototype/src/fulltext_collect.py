#!/usr/bin/env python3
"""Collect and extract open full texts for a fixed, audited core-paper list.

Download success is not treated as reading. The inventory is intentionally not
modified here; a later manual curation step records read sections and pages.
"""

from __future__ import annotations

import csv
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
LIT = ROOT / "literature"
PDF_DIR = LIT / "fulltext" / "pdf"
TXT_DIR = LIT / "fulltext" / "text"
CONTACT = "nature-skills@users.noreply.github.com"
UA = f"GlossySurfaceResearchMap/0.1 (mailto:{CONTACT})"

CORE_IDS = [
    "P001", "P006", "P007", "P008", "P009", "P010", "P011", "P013",
    "P014", "P015", "P016", "P017", "P019", "P020", "P021", "P023",
    "P024", "P025", "P027", "P028", "P029", "P030", "P031", "P032",
    "P033", "P034", "P036", "P043", "P047", "P049", "P056", "P057",
    "P058", "P063", "P082", "P083", "P084", "P085",
]


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).casefold()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def sim(a: str, b: str) -> float:
    ta, tb = set(norm(a).split()), set(norm(b).split())
    return len(ta & tb) / max(1, len(ta | tb))


def request_bytes(url: str, timeout: int = 45, retries: int = 2) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/pdf,*/*"})
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                return response.read()
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, OSError):
            if attempt + 1 >= retries:
                raise
            time.sleep(2 ** attempt)
    raise RuntimeError("unreachable retry state")


def json_url(url: str) -> dict:
    return json.loads(request_bytes(url, timeout=30).decode("utf-8"))


def arxiv_search(title: str) -> tuple[str, str]:
    # Distinctive prefix is more robust than punctuation-heavy exact-title search.
    terms = [t for t in norm(title).split() if len(t) > 2][:10]
    query = " AND ".join(f'all:"{term}"' for term in terms)
    params = urllib.parse.urlencode({"search_query": query, "start": 0, "max_results": 5})
    url = "https://export.arxiv.org/api/query?" + params
    xml = request_bytes(url, timeout=45).decode("utf-8", errors="replace")
    root = ET.fromstring(xml)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    best_id, best_sim = "", 0.0
    for entry in root.findall("a:entry", ns):
        candidate_title = " ".join((entry.findtext("a:title", default="", namespaces=ns)).split())
        score = sim(title, candidate_title)
        if score > best_sim:
            best_sim = score
            best_id = entry.findtext("a:id", default="", namespaces=ns).rsplit("/", 1)[-1].split("v", 1)[0]
    return (best_id if best_sim >= 0.82 else ""), f"arxiv_title_jaccard={best_sim:.3f}; api={url}"


def unpaywall_urls(doi: str) -> list[str]:
    if not doi:
        return []
    url = f"https://api.unpaywall.org/v2/{urllib.parse.quote(doi, safe='')}?email={urllib.parse.quote(CONTACT)}"
    data = json_url(url)
    locations = []
    if data.get("best_oa_location"):
        locations.append(data["best_oa_location"])
    locations.extend(data.get("oa_locations") or [])
    out = []
    for loc in locations:
        for key in ("url_for_pdf", "url"):
            candidate = loc.get(key)
            if candidate and candidate not in out:
                out.append(candidate)
    return out


def semantic_scholar_urls(row: dict) -> tuple[list[str], str]:
    paper_ref = ""
    if row.get("doi"):
        paper_ref = "DOI:" + row["doi"]
    elif row.get("arxiv_id"):
        paper_ref = "ARXIV:" + row["arxiv_id"]
    if not paper_ref:
        return [], ""
    fields = urllib.parse.urlencode({"fields": "title,externalIds,openAccessPdf"})
    url = "https://api.semanticscholar.org/graph/v1/paper/" + urllib.parse.quote(paper_ref, safe=":/") + "?" + fields
    data = json_url(url)
    if sim(row["title"], data.get("title") or "") < 0.82:
        return [], f"semantic_scholar_title_mismatch={url}"
    urls = []
    oa = data.get("openAccessPdf") or {}
    if oa.get("url"):
        urls.append(oa["url"])
    arxiv_id = (data.get("externalIds") or {}).get("ArXiv")
    if arxiv_id:
        urls.insert(0, "https://arxiv.org/pdf/" + arxiv_id)
    return list(dict.fromkeys(urls)), url


def slug(text: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "_", norm(text))
    return value[:72].strip("_")


def extract_pdf(pdf_path: Path, txt_path: Path) -> tuple[int, int]:
    reader = PdfReader(str(pdf_path), strict=False)
    chunks = []
    char_count = 0
    for page_no, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        char_count += len(page_text)
        chunks.append(f"\n\n===== PDF PAGE {page_no} =====\n\n{page_text}")
    txt_path.write_text("".join(chunks), encoding="utf-8", errors="replace")
    return len(reader.pages), char_count


def collect(row: dict) -> dict:
    paper_id, title = row["id"], row["title"]
    result = {"id": paper_id, "title": title, "status": "failed", "attempts": [], "pdf_url": ""}
    candidate_urls = []
    arxiv_id = row.get("arxiv_id") or ""
    if arxiv_id:
        candidate_urls.append("https://arxiv.org/pdf/" + arxiv_id)
        result["arxiv_id_resolved"] = arxiv_id
    try:
        urls, note = semantic_scholar_urls(row)
        candidate_urls.extend(urls)
        if note:
            result["attempts"].append("semantic_scholar=" + note)
    except Exception as exc:
        result["attempts"].append(f"semantic_scholar_failed={exc}")
    try:
        candidate_urls.extend(unpaywall_urls(row.get("doi") or ""))
    except Exception as exc:
        result["attempts"].append(f"unpaywall_failed={exc}")

    if not candidate_urls:
        try:
            arxiv_id, note = arxiv_search(title)
            result["attempts"].append(note)
            if arxiv_id:
                candidate_urls.append("https://arxiv.org/pdf/" + arxiv_id)
                result["arxiv_id_resolved"] = arxiv_id
        except Exception as exc:
            result["attempts"].append(f"arxiv_search_failed={exc}")

    pdf_path = PDF_DIR / f"{paper_id}_{slug(title)}.pdf"
    txt_path = TXT_DIR / f"{paper_id}_{slug(title)}.txt"
    if pdf_path.exists() and txt_path.exists():
        try:
            pages = len(PdfReader(str(pdf_path), strict=False).pages)
            chars = len(txt_path.read_text(encoding="utf-8"))
            result.update({
                "status": "downloaded_extracted_not_yet_read", "pdf_url": "previous_run",
                "pdf_path": pdf_path.relative_to(ROOT).as_posix(),
                "text_path": txt_path.relative_to(ROOT).as_posix(),
                "pages": pages, "characters": chars,
            })
            return result
        except Exception as exc:
            result["attempts"].append(f"existing_extract_invalid={exc}")
    for url in candidate_urls:
        try:
            payload = request_bytes(url)
            if not payload.startswith(b"%PDF-") or len(payload) < 20_000:
                result["attempts"].append(f"not_pdf_or_too_small={url}; bytes={len(payload)}")
                continue
            pdf_path.write_bytes(payload)
            pages, chars = extract_pdf(pdf_path, txt_path)
            if pages < 4 or chars < 5_000:
                result["attempts"].append(f"insufficient_extract={url}; pages={pages}; chars={chars}")
                pdf_path.unlink(missing_ok=True)
                txt_path.unlink(missing_ok=True)
                continue
            result.update({
                "status": "downloaded_extracted_not_yet_read", "pdf_url": url,
                "pdf_path": pdf_path.relative_to(ROOT).as_posix(),
                "text_path": txt_path.relative_to(ROOT).as_posix(),
                "pages": pages, "characters": chars,
            })
            return result
        except Exception as exc:
            result["attempts"].append(f"download_or_extract_failed={url}; error={exc}")
    return result


def main() -> int:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    TXT_DIR.mkdir(parents=True, exist_ok=True)
    with (LIT / "paper_inventory.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = {row["id"]: row for row in csv.DictReader(handle)}
    selected = [rows[paper_id] for paper_id in CORE_IDS if paper_id in rows]
    results = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(collect, row): row["id"] for row in selected}
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                results.append({"id": futures[future], "status": "failed", "attempts": [f"uncaught={exc}"]})
    results.sort(key=lambda item: item["id"])
    (LIT / "fulltext" / "download_audit.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    ok = sum(item["status"].startswith("downloaded") for item in results)
    print(json.dumps({"requested": len(selected), "downloaded_and_extracted": ok, "failed": len(selected) - ok}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
