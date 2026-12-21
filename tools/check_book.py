#!/usr/bin/env python3
"""Integrity & privacy checks for 《想想的城市运转与生活社会馆》."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOK_DIR = ROOT / "book"
DATA_DIR = ROOT / "data"

IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
FORBIDDEN_PATTERNS = (
    re.compile(r"byted\.org|bytedance\.net", re.IGNORECASE),
    re.compile(r"/Users/[a-zA-Z0-9._-]+/"),
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--all", action="store_true")
    parser.parse_args()

    errs: list[str] = []
    life = json.loads((DATA_DIR / "life.json").read_text(encoding="utf-8"))
    if len(life["buildings"]) != 12:
        errs.append(f"Expected 12 buildings, got {len(life['buildings'])}")
    if len(life["occupations"]) != 36:
        errs.append(f"Expected 36 occupations, got {len(life['occupations'])}")
    if len(life["recipes"]) != 24:
        errs.append(f"Expected 24 recipes, got {len(life['recipes'])}")
    if len(life["quiz"]) != 30:
        errs.append(f"Expected 30 quiz cards, got {len(life['quiz'])}")

    md_files = sorted(BOOK_DIR.glob("*.md"))
    if len(md_files) != 13:
        errs.append(f"Expected 13 markdown files in book/, got {len(md_files)}")

    for md in md_files:
        txt = md.read_text(encoding="utf-8")
        for m in IMG_RE.finditer(txt):
            target = m.group(1)
            if target.startswith(("http://", "https://")):
                errs.append(f"{md.name}: external image URL forbidden: {target}")
            elif not (md.parent / target).exists():
                errs.append(f"{md.name}: broken image ref: {target}")
        for pat in FORBIDDEN_PATTERNS:
            if pat.search(txt):
                errs.append(f"{md.name}: forbidden internal pattern matched")

    if errs:
        for e in errs:
            print("CHECK FAIL:", e, file=sys.stderr)
        return 1
    print(
        f"OK: all {len(md_files)} chapters, {len(life['buildings'])} buildings, "
        f"{len(life['occupations'])} occupations, {len(life['recipes'])} recipes, "
        f"{len(life['quiz'])} quiz cards, images, and privacy checks passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
