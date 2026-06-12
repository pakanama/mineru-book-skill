#!/usr/bin/env python3
"""Validate a SKILL.md file against Agent Skills format rules."""

import sys
import re
from pathlib import Path


def audit(path: str, lens: str = "claude") -> list[str]:
    """Check a SKILL.md file. Returns list of issues (empty = valid)."""
    issues = []
    p = Path(path)
    if not p.is_file():
        return [f"File not found: {path}"]

    text = p.read_text(encoding="utf-8")

    # Check frontmatter
    fm_match = re.match(r'^---\s*\n(.*?)\n---', text, re.DOTALL)
    if not fm_match:
        issues.append("Missing YAML frontmatter (--- ... ---)")
        return issues

    fm = fm_match.group(1)

    # Required fields
    name_match = re.search(r'^name:\s*(.+)$', fm, re.MULTILINE)
    if not name_match:
        issues.append("Missing 'name' in frontmatter")
    else:
        name = name_match.group(1).strip().strip('"\'')
        if not re.match(r'^[a-z0-9][a-z0-9-]*$', name):
            issues.append(f"Invalid name format: '{name}' (lowercase, alphanumeric + hyphens)")
        if len(name) > 64:
            issues.append(f"Name too long: {len(name)} > 64 chars")

    desc_match = re.search(r'^description:\s*(.+)$', fm, re.MULTILINE)
    if not desc_match:
        issues.append("Missing 'description' in frontmatter")
    else:
        desc = desc_match.group(1).strip().strip('"\'')
        if len(desc) > 1024:
            issues.append(f"Description too long: {len(desc)} > 1024 chars")

    # Check body length (heuristic: keep under 500 lines)
    body = text[fm_match.end():]
    body_lines = [l for l in body.split("\n") if l.strip()]
    if lens == "claude" and len(body_lines) > 500:
        issues.append(f"Body too long for Claude Code: {len(body_lines)} > 500 non-empty lines")
    elif lens == "copilot" and len(body_lines) > 800:
        issues.append(f"Body too long for Copilot CLI: {len(body_lines)} > 800 non-empty lines")

    # Check for cross-agent notes
    if "<!--" in body and "-->" in body:
        pass  # Cross-agent compatibility notes present

    return issues


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "SKILL.md"
    lens = sys.argv[2] if len(sys.argv) > 2 else "claude"

    issues = audit(path, lens)
    if issues:
        print(f"[FAIL] {path} has {len(issues)} issue(s):")
        for i in issues:
            print(f"  - {i}")
        sys.exit(1)
    else:
        print(f"[OK] {path} is valid for {lens}")
        sys.exit(0)


if __name__ == "__main__":
    main()
