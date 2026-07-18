#!/usr/bin/env python3
"""Curate the candidate inventory and annotate actual reading evidence."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LIT = ROOT / "literature"
INVENTORY = LIT / "paper_inventory.csv"

KEEP = (
    [f"P{i:03d}" for i in range(1, 37)]
    + ["P037", "P038", "P040", "P041", "P043"]
    + [f"P{i:03d}" for i in range(47, 59)]
    + ["P060", "P061", "P062", "P063", "P064", "P067", "P074", "P079", "P080"]
    + [f"P{i:03d}" for i in range(81, 88)]
    + ["P089", "P090", "P091", "P092", "P094", "P100"]
)

READ_PAGES = {
    "P001": "Abstract;Introduction;Method pp.4-6;Experiments pp.6-8;Conclusion p.8",
    "P006": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.5-8;Conclusion p.8",
    "P007": "Abstract;Introduction;Method pp.4-8;Experiments/Ablation pp.8-14;Limitations p.14",
    "P008": "Abstract;Introduction;Method pp.4-10;Experiments/Ablation pp.10-14;Conclusion p.14",
    "P009": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.5-9;main-text ending p.10",
    "P010": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-9;Limitations/Conclusion p.10",
    "P013": "Abstract;Introduction;Method pp.3-6;Experiments pp.7-8;Conclusion p.8",
    "P014": "Abstract;Introduction;Method pp.4-7;Experiments/Ablation pp.8-13;Limitations/Conclusion p.14",
    "P015": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.5-8;Conclusion p.8",
    "P019": "Abstract;Introduction;Method pp.3-6;Experiments/Ablation pp.6-8;Limitations/Conclusion p.8",
    "P021": "Abstract;Introduction;Method pp.3-5;Experiments pp.5-7;Limitations p.7;Conclusion p.8",
    "P023": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-8;Conclusion p.9",
    "P024": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-8;Conclusion p.8",
    "P025": "Abstract;Introduction;Method pp.4-6;Experiments pp.6-11;Conclusion p.11",
    "P027": "Abstract;Introduction;Method pp.3-5;Experiments/Discussion pp.6-7;Limitations/Conclusion p.7",
    "P028": "Abstract;Introduction;Method pp.3-6;Experiments/Ablation pp.6-9;Limitations p.9;Conclusion p.10",
    "P030": "Abstract;Introduction;Method pp.2-5;Experiments/Ablation pp.5-8;Conclusion p.8",
    "P031": "Abstract;Introduction;Method pp.3-6;Experiments/Ablation pp.6-8;Conclusion p.8",
    "P032": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-8;Limitations p.8;Conclusion p.9",
    "P033": "Abstract;Introduction;Method pp.3-7;Experiments pp.7-9;Conclusion p.9",
    "P034": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-8;Conclusion p.8",
    "P036": "Abstract;Introduction;Method pp.2-5;Experiments/Ablation pp.5-8;Conclusion p.8",
    "P043": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.5-8;Limitations/Conclusion p.8",
    "P047": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.5-7;Conclusion p.8",
    "P049": "Abstract;Introduction;Method pp.3-6;Experiments/Ablation pp.6-8;Conclusion p.8",
    "P057": "Abstract;Introduction;Method pp.3-5;Experiments/Ablation pp.6-8;Limitations/Conclusion p.8",
    "P058": "Abstract;Introduction;Method pp.3-6;Experiments/Ablation pp.6-8;Conclusion p.8",
    "P063": "Abstract;Introduction;Method pp.4-9;Training p.9;Experiments/Ablation pp.10-13;Conclusion p.14",
}

PARTIAL = {"P011", "P016", "P017", "P056", "P083", "P085"}

ARXIV = {
    "P001": "2112.03907", "P006": "2311.17977", "P007": "2305.17398",
    "P008": "2311.16043", "P009": "2406.06521", "P010": "2404.10772",
    "P011": "2111.15234", "P013": "2211.10709", "P014": "2203.07182",
    "P016": "2106.10689", "P017": "2106.01970", "P019": "2303.10840",
    "P021": "2303.17147", "P023": "2404.00409", "P024": "2412.15867",
    "P025": "2406.01467", "P027": "2405.14871", "P028": "2403.16964",
    "P030": "2305.17929", "P031": "2411.16392", "P032": "2507.07733",
    "P033": "2106.12052", "P034": "2503.05182", "P036": "2507.15602",
    "P043": "2312.00846", "P047": "2403.17888", "P049": "2311.16473",
    "P056": "2104.00674", "P057": "2504.06815", "P058": "2408.13370",
    "P063": "2603.05152", "P082": "2311.12775", "P083": "2012.03927",
    "P085": "2104.10078",
}


def find_fulltext(paper_id: str, kind: str) -> str:
    matches = list((LIT / "fulltext" / kind).glob(paper_id + "_*" + (".pdf" if kind == "pdf" else ".txt")))
    if not matches:
        return ""
    return "project/" + matches[0].relative_to(ROOT).as_posix()


def main() -> int:
    with INVENTORY.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        source = {}
        for row in reader:
            match = re.search(r"original_id=(P\d{3})", row.get("notes") or "")
            source[match.group(1) if match else row["id"]] = row
    rows = []
    for new_index, old_id in enumerate(KEEP, start=1):
        row = source[old_id]
        row["notes"] = row["notes"].replace("extracted text=literature/", "extracted text=project/literature/")
        row["id"] = f"P{new_index:03d}"
        if old_id in ARXIV:
            row["arxiv_id"] = ARXIV[old_id]
            if not row["primary_url"] or "doi.org" in row["primary_url"]:
                row["primary_url"] = "https://arxiv.org/abs/" + ARXIV[old_id]
        if old_id in READ_PAGES:
            row["access_level"] = "full_text"
            row["full_text_path"] = find_fulltext(old_id, "pdf")
            row["read_sections"] = READ_PAGES[old_id]
            if "core full-text reading completed" not in row["notes"]:
                row["notes"] = (row["notes"] + "; core full-text reading completed; extracted text=" + find_fulltext(old_id, "text")).strip("; ")
        elif old_id in PARTIAL:
            row["access_level"] = "partial"
            row["full_text_path"] = find_fulltext(old_id, "pdf")
            row["read_sections"] = "PDF obtained; title/abstract/section map checked; not included in core full-text reading count"
            if "partial inspection only" not in row["notes"]:
                row["notes"] = (row["notes"] + "; partial inspection only; extracted text=" + find_fulltext(old_id, "text")).strip("; ")
        else:
            row["access_level"] = "metadata"
            row["full_text_path"] = ""
            row["read_sections"] = ""
        row["notes"] = re.sub(r"^original_id=P\d{3};\s*", "", row["notes"])
        row["notes"] = (f"original_id={old_id}; " + row["notes"]).strip()
        rows.append(row)
    with INVENTORY.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"curated={len(rows)} verified={sum(r['status']=='verified' for r in rows)} full_text={sum(r['access_level']=='full_text' for r in rows)} partial={sum(r['access_level']=='partial' for r in rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
