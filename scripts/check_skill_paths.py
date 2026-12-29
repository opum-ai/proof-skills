#!/usr/bin/env python3
"""Skill texts must not name files through variables only one client fills in.

Codex passes them to the model as written, so each SKILL.md names its own folder instead.
Run: python3 <this file>. Exit 0 clean, 1 on a finding or when too little was read.
"""
import re
import sys
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
VARIABLE = re.compile(r"\$\{?CLAUDE_(?:SKILL_DIR|PLUGIN_ROOT)\b")


def main() -> int:
    # Positive control: the matcher sees every spelling it forbids and nothing else.
    for found in ("${CLAUDE_SKILL_DIR}/x", "$CLAUDE_SKILL_DIR/x", "${CLAUDE_PLUGIN_ROOT}"):
        if not VARIABLE.search(found):
            print(f"control failed: matcher misses {found}")
            return 1
    if VARIABLE.search('"$CLAUDE_PROJECT_DIR/tools"'):
        print("control failed: matcher takes CLAUDE_PROJECT_DIR")
        return 1

    skills = sorted(SKILLS.glob("*/SKILL.md"))
    texts = skills + sorted(SKILLS.glob("*/references/*.md"))
    print(f"read {len(skills)} SKILL.md and {len(texts) - len(skills)} reference files")
    if not skills or len(texts) == len(skills):
        print("read too little to clear anything")
        return 1
    bad = [f"variable in {p}" for p in texts if VARIABLE.search(p.read_text())]
    bad += [f"folder sentence not exactly once in {p}" for p in skills
            if p.read_text().count("**This skill's folder.**") != 1]
    # A list gives `r1/<skill>/SKILL.md`; that is not a path a shell can use.
    bad += [f"no rule for short list paths in {p}" for p in skills
            if "turned into the absolute one" not in " ".join(p.read_text().split())]
    for line in bad:
        print(line)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
