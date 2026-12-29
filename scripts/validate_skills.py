#!/usr/bin/env python3
"""Validate SKILL.md structure, single-line YAML frontmatter, and cross-skill invariants."""

from __future__ import annotations

import re
import sys
from pathlib import Path

REQUIRED_TOKENS: dict[str, list[str]] = {
    "core-engineering-reasoning-contract": ["Not verified at runtime", "active decisions"],
    "adversarial-audit": [
        "Not verified at runtime",
        "Blocker",
        "High",
        "Medium",
        "Conditional Pass",
        "No material defects found",
    ],
    "senior-operator": ["Not verified at runtime"],
    "spec-before-build": ["Ready for senior-operator", "Blocked by open questions"],
    "decision-log": ["DEC-YYYYMMDD-NN", "Kill Criterion", "Supersedes:"],
}

BANNED_SUBSTRINGS = ("meeting briefs", "task triage")
LEGACY_DEC_PATTERN = re.compile(r"\bDEC-(?:\d{3}|\[NNN\]|<NNN>|YYYY-MM-DD)(?!\w)")
FENCE_OPEN_PATTERN = re.compile(r"^(`{3,})")


def parse_frontmatter(text: str, rel: Path) -> tuple[dict[str, str], str, list[str]]:
    errors: list[str] = []
    if not text.startswith("---\n"):
        return {}, text, [f"{rel}: missing opening YAML frontmatter '---'"]

    end_idx = text.find("\n---\n", 4)
    if end_idx == -1:
        return {}, text, [f"{rel}: missing closing YAML frontmatter '---'"]

    fm_block = text[4:end_idx]
    body = text[end_idx + 5 :]
    data: dict[str, str] = {}

    for offset, raw_line in enumerate(fm_block.splitlines(), start=2):
        line = raw_line.rstrip()
        if not line:
            continue
        if line[0].isspace():
            errors.append(f"{rel}:{offset}: multiline/indented YAML is not allowed")
            continue
        if ":" not in line:
            errors.append(f"{rel}:{offset}: invalid frontmatter line (expected 'key: value')")
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            errors.append(f"{rel}:{offset}: empty YAML key")
            continue
        if key in data:
            errors.append(f"{rel}:{offset}: duplicate YAML key '{key}'")
            continue
        if val in (">", ">-", "|", "|-"):
            errors.append(f"{rel}:{offset}: multiline scalar '{val}' is forbidden for '{key}'")
            continue
        data[key] = val

    return data, body, errors


def check_h1_headings(body: str, rel: Path) -> list[str]:
    h1_lines: list[int] = []
    active_fence_len = 0

    for idx, line in enumerate(body.splitlines(), start=1):
        fence_match = FENCE_OPEN_PATTERN.match(line)
        if fence_match:
            ticks = len(fence_match.group(1))
            if active_fence_len == 0:
                active_fence_len = ticks
            elif ticks >= active_fence_len and line.strip() == "`" * ticks:
                active_fence_len = 0
            continue
        if active_fence_len == 0 and re.match(r"^# [^#]", line):
            h1_lines.append(idx)

    if len(h1_lines) != 1:
        return [f"{rel}: expected exactly 1 H1 heading outside code fences, found {len(h1_lines)} ({h1_lines})"]
    return []


def check_yaml_description(desc: str, rel: Path) -> list[str]:
    errors: list[str] = []
    if not desc:
        return [f"{rel}: frontmatter 'description' is empty"]

    is_quoted = len(desc) >= 2 and desc[0] == desc[-1] and desc[0] in ('"', "'")
    if not is_quoted:
        if ": " in desc or desc.endswith(":"):
            errors.append(f"{rel}: unquoted description contains ': ' (quote it or remove colon)")
        if desc.startswith(("#", "*", "&", "!", "{", "[", "@", "`")):
            errors.append(f"{rel}: unquoted description starts with YAML indicator '{desc[0]}'")
        if " #" in desc:
            errors.append(f"{rel}: unquoted description contains ' #' (may parse as YAML comment)")
    return errors


def validate_skill_file(skill_dir: Path, root: Path) -> tuple[list[str], list[str]]:
    skill_file = skill_dir / "SKILL.md"
    rel = skill_file.relative_to(root)
    errors: list[str] = []
    infos: list[str] = []

    if not skill_file.is_file():
        return [f"{rel}: file not found"], infos

    text = skill_file.read_text(encoding="utf-8").replace("\r\n", "\n")
    fm, body, fm_errors = parse_frontmatter(text, rel)
    errors.extend(fm_errors)

    name = fm.get("name", "")
    if not name:
        errors.append(f"{rel}: missing frontmatter 'name'")
    elif name != skill_dir.name:
        errors.append(f"{rel}: frontmatter name '{name}' != directory '{skill_dir.name}'")

    errors.extend(check_yaml_description(fm.get("description", ""), rel))
    errors.extend(check_h1_headings(body, rel))

    for dash_char, label in (("\u2014", "em-dash"), ("\u2013", "en-dash")):
        hit_lines = [i for i, line in enumerate(text.splitlines(), start=1) if dash_char in line]
        if hit_lines:
            sample = ", ".join(str(n) for n in hit_lines[:5])
            suffix = f" (+{len(hit_lines) - 5} more)" if len(hit_lines) > 5 else ""
            errors.append(f"{rel}: found {label} on line(s) {sample}{suffix}")

    lower_text = text.lower()
    for banned in BANNED_SUBSTRINGS:
        if banned in lower_text:
            errors.append(f"{rel}: contains removed/ghost reference '{banned}'")

    for token in REQUIRED_TOKENS.get(skill_dir.name, []):
        if token not in text:
            errors.append(f"{rel}: missing required token '{token}'")

    if skill_dir.name == "decision-log":
        legacy_hits = sorted(set(LEGACY_DEC_PATTERN.findall(text)))
        if legacy_hits:
            errors.append(f"{rel}: legacy DEC ID format found: {legacy_hits} (use DEC-YYYYMMDD-NN)")

    placeholders = len(re.findall(r"\[ЗАПОЛНИТЬ\b", text))
    if placeholders:
        infos.append(f"{rel}: {placeholders} template placeholder(s) [ЗАПОЛНИТЬ]")

    return errors, infos


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent.parent
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        print(f"ERROR: skills directory not found: {skills_dir}", file=sys.stderr)
        return 1

    skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir())
    if not skill_dirs:
        print(f"ERROR: no skill directories found in {skills_dir}", file=sys.stderr)
        return 1

    all_errors: list[str] = []
    all_infos: list[str] = []
    seen_names: set[str] = set()

    for skill_dir in skill_dirs:
        if skill_dir.name in seen_names:
            all_errors.append(f"skills/{skill_dir.name}: duplicate skill directory")
            continue
        seen_names.add(skill_dir.name)
        errs, infos = validate_skill_file(skill_dir, root)
        all_errors.extend(errs)
        all_infos.extend(infos)

    for info in all_infos:
        print(f"INFO:  {info}")

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print(f"\nFAIL: {len(all_errors)} error(s) across {len(skill_dirs)} skill(s).", file=sys.stderr)
        return 1

    print(f"PASS: {len(skill_dirs)} skill(s) validated with 0 errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
