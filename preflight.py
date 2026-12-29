"""Validate a multilingual publication manifest without opening article files."""
import json
import re
import sys
from datetime import date
from pathlib import Path


def validate(rows, languages, today):
    if not isinstance(rows, list) or not rows:
        return ["Expected a nonempty JSON array"]
    errors, groups = [], {}
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not all(isinstance(row.get(k), str)
                for k in ("id", "lang", "status", "date", "path")):
            errors.append(f"Row {i}: missing or non-string field")
            continue
        key, lang = row["id"], row["lang"]
        if not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", key) or lang not in languages:
            errors.append(f"Row {i}: invalid ID or unexpected language")
            continue
        seen = groups.setdefault(key, set())
        if lang in seen:
            errors.append(f"Row {i}: duplicate translation")
        seen.add(lang)
        if row["path"] != f"articles/{key}/{lang}.md":
            errors.append(f"Row {i}: path mismatch")
        if row["status"] != "published":
            errors.append(f"Row {i}: publication status required")
        try:
            d = date.fromisoformat(row["date"])
            if d.isoformat() != row["date"] or d > today:
                raise ValueError
        except ValueError:
            errors.append(f"Row {i}: invalid or future date")
    for key, seen in groups.items():
        for lang in sorted(languages - seen):
            errors.append(f"{key}: missing {lang}")
    return errors


def main():
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest", type=Path)
    p.add_argument("--languages", nargs="+", default=["en", "zh-CN", "zh-Hant"])
    args = p.parse_args()
    if not all(re.fullmatch("[A-Za-z]+(-[A-Za-z0-9]+)*", x) for x in args.languages):
        p.error("Invalid language code")
    try:
        rows = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        p.error("Cannot read manifest as UTF-8 JSON")
    errors = validate(rows, set(args.languages), date.today())
    for error in errors:
        print(error, file=sys.stderr)
    if not errors:
        print(f"Passed: {len(rows)} records")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
