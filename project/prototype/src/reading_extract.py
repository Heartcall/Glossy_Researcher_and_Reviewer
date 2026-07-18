#!/usr/bin/env python3
"""Print compact page-grounded reading packets from extracted paper text."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TEXT_DIR = ROOT / "literature" / "fulltext" / "text"


def pages(text: str) -> list[tuple[int, str]]:
    chunks = re.split(r"===== PDF PAGE (\d+) =====", text)
    out = []
    for i in range(1, len(chunks), 2):
        out.append((int(chunks[i]), chunks[i + 1]))
    return out


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def select_page(items: list[tuple[int, str]], patterns: list[str], fallback: int) -> tuple[int, str]:
    for page_no, body in items:
        low = body.casefold()
        if any(re.search(pattern, low) for pattern in patterns):
            return page_no, body
    return items[min(fallback, len(items) - 1)]


def packet(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    items = pages(text)
    if not items:
        return f"## {path.stem}\nNO PAGE MARKERS\n"
    abstract = items[0]
    method = select_page(items, [r"\b3\.?\s+(method|approach|framework)", r"\bmethodology\b", r"\bour method\b"], 2)
    experiment = select_page(items, [r"\b4\.?\s+experiment", r"\b5\.?\s+experiment", r"\bexperiments\b", r"\bevaluation\b"], max(3, len(items) // 2))
    end = select_page(items, [r"\blimitation", r"\bconclusion", r"\bdiscussion"], max(0, len(items) - 2))
    headings = []
    for page_no, body in items:
        for line in body.splitlines():
            line_clean = clean(line)
            if re.match(r"^(?:[1-9](?:\.[0-9]+)*\.?\s+|abstract$|references$|limitations?$|conclusion$)", line_clean, flags=re.I):
                if 2 < len(line_clean) < 100:
                    headings.append(f"p.{page_no}: {line_clean}")
    def excerpt(item: tuple[int, str], size: int) -> str:
        return clean(item[1])[:size]
    return "\n".join([
        f"## {path.stem}",
        f"PAGES={len(items)}",
        "HEADINGS=" + " | ".join(headings[:30]),
        f"ABSTRACT/INTRO p.{abstract[0]}: {excerpt(abstract, 2200)}",
        f"METHOD p.{method[0]}: {excerpt(method, 3200)}",
        f"EXPERIMENT p.{experiment[0]}: {excerpt(experiment, 2600)}",
        f"END/LIMIT p.{end[0]}: {excerpt(end, 2200)}",
        "",
    ])


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    wanted = sys.argv[1:]
    for paper_id in wanted:
        matches = list(TEXT_DIR.glob(paper_id + "_*.txt"))
        if not matches:
            print(f"## {paper_id}\nMISSING\n")
            continue
        print(packet(matches[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
