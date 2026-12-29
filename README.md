# Locale Preflight

Catch missing translations and accidental draft entries before building a multilingual site. Run this as a CI check on a UTF-8 JSON manifest with one record per article and language. Python 3.9+ with no third-party dependencies.

```sh
python3 preflight.py example.json
python3 -m unittest -v
```

Try removing the English record. The command reports `garden: missing en` and exits with code 1. Use `python3 preflight.py manifest.json --languages en fr` for a bilingual site.

Each ID must use lowercase ASCII letters, digits and optional separating hyphens. Each article needs exactly one record per requested language (default en, zh-CN and zh-Hant). The path must match `articles/<id>/<lang>.md`. Status must be `published` and date must be YYYY-MM-DD on or before the machine's local date.

Exit codes are 0 for success, 1 for validation errors and 2 for input or argument errors. The tool only checks manifest metadata. It does not open article files, verify approvals, inspect content for secrets, or deploy anything.
