#!/usr/bin/env python3
"""Export only two-source-verified curated references to BibTeX."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LIT = ROOT / "literature"


def tex(text: str) -> str:
    return (text or "").replace("\\", "\\textbackslash{}") \
        .replace("{", "\\{").replace("}", "\\}").replace("&", "\\&")


def entry_type(venue: str) -> tuple[str, str]:
    low = (venue or "").casefold()
    conference_tokens = ("proceedings", "cvpr", "iccv", "eccv", "wacv", "neurips", "conference")
    if any(token in low for token in conference_tokens):
        return "inproceedings", "booktitle"
    if venue:
        return "article", "journal"
    return "misc", "howpublished"


def main() -> int:
    with (LIT / "paper_inventory.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = [row for row in csv.DictReader(handle) if row["status"] == "verified"]
    blocks = []
    for row in rows:
        kind, venue_field = entry_type(row["venue"])
        key = row["id"].casefold() + "_" + re.sub(r"[^a-z0-9]+", "_", row["title"].casefold())[:45].strip("_")
        authors = " and ".join(a.strip() for a in row["authors"].split(";") if a.strip())
        fields = [
            ("author", authors), ("title", row["title"]), (venue_field, row["venue"]),
            ("year", row["year"]), ("doi", row["doi"]),
            ("eprint", row["arxiv_id"]), ("archivePrefix", "arXiv" if row["arxiv_id"] else ""),
            ("url", row["primary_url"] or row["metadata_url"]),
            ("note", "Metadata cross-verified with " + row["verified_sources"] + "; checked 2026-07-17"),
        ]
        body = "\n".join(f"  {name:<13}= {{{tex(value)}}}," for name, value in fields if value)
        blocks.append(f"@{kind}{{{key},\n{body}\n}}")
    (LIT / "verified_references.bib").write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    print(f"exported={len(blocks)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
