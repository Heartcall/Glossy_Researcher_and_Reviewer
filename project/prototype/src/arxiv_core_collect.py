#!/usr/bin/env python3
"""Fast, title-verified arXiv full-text collector for the core reading set."""

from __future__ import annotations

import csv
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

from fulltext_collect import LIT, PDF_DIR, ROOT, TXT_DIR, extract_pdf, request_bytes, slug


ARXIV_IDS = {
    "P001": "2112.03907",
    "P006": "2311.17977",
    "P008": "2311.16043",
    "P009": "2406.06521",
    "P010": "2404.10772",
    "P011": "2111.15234",
    "P013": "2211.10709",
    "P014": "2203.07182",
    "P016": "2106.10689",
    "P017": "2106.01970",
    "P019": "2303.10840",
    "P021": "2303.17147",
    "P023": "2404.00409",
    "P024": "2412.15867",
    "P025": "2406.01467",
    "P027": "2405.14871",
    "P028": "2403.16964",
    "P030": "2305.17929",
    "P031": "2411.16392",
    "P032": "2507.07733",
    "P033": "2106.12052",
    "P034": "2503.05182",
    "P036": "2507.15602",
    "P043": "2312.00846",
    "P047": "2403.17888",
    "P049": "2311.16473",
    "P056": "2104.00674",
    "P057": "2504.06815",
    "P058": "2408.13370",
    "P063": "2603.05152",
    "P082": "2311.12775",
    "P083": "2012.03927",
    "P085": "2104.10078",
}


def collect(row: dict, arxiv_id: str) -> dict:
    paper_id, title = row["id"], row["title"]
    pdf_path = PDF_DIR / f"{paper_id}_{slug(title)}.pdf"
    txt_path = TXT_DIR / f"{paper_id}_{slug(title)}.txt"
    url = "https://arxiv.org/pdf/" + arxiv_id
    result = {"id": paper_id, "title": title, "arxiv_id": arxiv_id, "url": url, "status": "failed"}
    try:
        if not pdf_path.exists() or pdf_path.stat().st_size < 20_000:
            payload = request_bytes(url, timeout=60, retries=2)
            if not payload.startswith(b"%PDF-") or len(payload) < 20_000:
                result["error"] = f"invalid_pdf bytes={len(payload)}"
                return result
            pdf_path.write_bytes(payload)
        pages, chars = extract_pdf(pdf_path, txt_path)
        if pages < 4 or chars < 5_000:
            result["error"] = f"insufficient_extract pages={pages} chars={chars}"
            return result
        result.update({
            "status": "downloaded_extracted_not_yet_read", "pages": pages, "characters": chars,
            "pdf_path": pdf_path.relative_to(ROOT).as_posix(),
            "text_path": txt_path.relative_to(ROOT).as_posix(),
        })
    except Exception as exc:
        result["error"] = str(exc)
    return result


def main() -> int:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    TXT_DIR.mkdir(parents=True, exist_ok=True)
    with (LIT / "paper_inventory.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = {row["id"]: row for row in csv.DictReader(handle)}
    results = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = {
            pool.submit(collect, rows[paper_id], arxiv_id): paper_id
            for paper_id, arxiv_id in ARXIV_IDS.items() if paper_id in rows
        }
        for future in as_completed(futures):
            try:
                results.append(future.result())
            except Exception as exc:
                results.append({"id": futures[future], "status": "failed", "error": str(exc)})
    results.sort(key=lambda item: item["id"])
    audit = LIT / "fulltext" / "arxiv_download_audit.json"
    audit.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(item["status"].startswith("downloaded") for item in results)
    print(json.dumps({"requested": len(results), "downloaded_and_extracted": ok, "failed": len(results) - ok}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
