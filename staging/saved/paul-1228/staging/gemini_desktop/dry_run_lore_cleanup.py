#!/usr/bin/env python3
"""Read-only dry-run audit & preview fixer for mods/base/lore/.

Scans mods/base/lore/ for:
  1. British English spellings & metric unit terms (American English canon).
  2. Live 2030 canon violations ("prison", "gaol", live "cow"/"cows").

Does NOT modify any files. Prints exact file:line matches and suggested
replacements so they can be reviewed before any post-Jan-1 edit pass.
"""

from __future__ import annotations

import pathlib
import re
import sys

LORE_DIR = pathlib.Path(__file__).resolve().parents[2] / "mods" / "base" / "lore"

# (pattern, replacement_hint, category)
RULES: list[tuple[str, str, str]] = [
    # American English spellings
    (r"\bneighbourhoods\b", "neighborhoods", "britishism"),
    (r"\bneighbourhood\b", "neighborhood", "britishism"),
    (r"\bNeighbourhoods\b", "Neighborhoods", "britishism"),
    (r"\bNeighbourhood\b", "Neighborhood", "britishism"),
    (r"\bneighbour\b", "neighbor", "britishism"),
    (r"\bpavements\b", "sidewalks", "britishism"),
    (r"\bpavement\b", "sidewalk", "britishism"),
    (r"\bkerbs\b", "curbs", "britishism"),
    (r"\bkerb\b", "curb", "britishism"),
    (r"\bMotorway\b", "Expressway / Highway", "britishism"),
    (r"\bmotorway\b", "expressway / highway", "britishism"),
    (r"\blicences\b", "licenses", "britishism"),
    (r"\blicence\b", "license", "britishism"),
    (r"\bLicences\b", "Licenses", "britishism"),
    (r"\bLicence\b", "License", "britishism"),
    (r"\bcolours\b", "colors", "britishism"),
    (r"\bcolour\b", "color", "britishism"),
    (r"\bjudgement\b", "judgment", "britishism"),
    # Metric units (review numeric conversions manually)
    (r"\bkilometres\b|\bkilometre\b", "miles (convert value manually)", "metric_unit"),
    (r"\bmetres\b|\bmetre\b", "feet (convert value manually)", "metric_unit"),
    # 2030 Canon violations
    (r"\bNorth Gaol\b", "[EXILE FACILITY / REMOVE]", "canon_prison"),
    (r"\bgaol_side\b|\bgaol\b", "[EXILE / REMOVE]", "canon_prison"),
    (r"\bprison board\b|\bprison\b", "[EXILE / REMOVE]", "canon_prison"),
    (r"\bcows?\b", "[REMOVE IF LIVE; keep only past-tense pre-2030]", "canon_cow"),
]

COMPILED = [(re.compile(pat), hint, cat) for pat, hint, cat in RULES]
EXTENSIONS = {".md", ".json", ".txt"}


def main() -> int:
    if not LORE_DIR.exists():
        print(f"ERROR: lore directory not found: {LORE_DIR}", file=sys.stderr)
        return 1

    counts: dict[str, int] = {}
    total = 0

    for path in sorted(LORE_DIR.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
            continue
        rel = path.relative_to(LORE_DIR.parents[2])
        for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            for rx, hint, cat in COMPILED:
                for m in rx.finditer(line):
                    total += 1
                    counts[cat] = counts.get(cat, 0) + 1
                    snippet = line.strip()
                    if len(snippet) > 120:
                        snippet = snippet[:117] + "..."
                    print(f"[{cat}] {rel}:{lineno}  '{m.group(0)}' -> {hint}")
                    print(f"    {snippet}")

    print("\n--- Summary (dry run; zero files modified) ---")
    print(f"Total hits: {total}")
    for cat in sorted(counts):
        print(f"  {cat}: {counts[cat]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
