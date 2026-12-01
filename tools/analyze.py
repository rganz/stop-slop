#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = [
#   "textstat>=0.7.0",
#   "spacy>=3.8.0,<3.9",
#   "lexicalrichness>=0.5.0",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
#   "de_core_news_sm @ https://github.com/explosion/spacy-models/releases/download/de_core_news_sm-3.8.0/de_core_news_sm-3.8.0-py3-none-any.whl",
# ]
# ///
"""AI slop detector — analyzes text for common AI-generated writing patterns.

Metrics:
  - Burstiness: sentence length variance (low = AI-like uniformity)
  - Lexical diversity: type-token ratio (low = repetitive vocabulary)
  - AI vocabulary density: Kobak et al. frequency-ratio words per 1000 words
  - Passive voice rate: fraction of sentences with passive constructions
  - Readability: Flesch-Kincaid grade level via textstat

Usage:
  echo "your text" | python analyze.py           # human-readable
  echo "your text" | python analyze.py --json     # machine-readable
  python analyze.py --file input.txt --json       # from file
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

# The core and the language profiles sit next to this script. uv puts the
# script's folder on the import path, but an import by file path does not.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import slopcore  # noqa: E402
from slopcore import LANGUAGES, analyze_text  # noqa: E402

# --findings prints at most this many findings.
COMPACT_LIMIT = 10

# --- Required dependencies: main() prints a banner and exits 3 without them ---

_missing_deps = []

try:
    import textstat  # noqa: F401
except Exception as exc:
    _missing_deps.append(("textstat", exc))

try:
    import spacy
except Exception as exc:
    _missing_deps.append(("spacy", exc))
else:
    # Importing a model package is cheap: its pipeline loads on first use, so
    # only the profile in use loads one.
    for _language in LANGUAGES:
        _model = slopcore.profile(_language).model
        try:
            importlib.import_module(_model)
        except Exception as exc:
            _missing_deps.append((_model, exc))

try:
    from lexicalrichness import LexicalRichness  # noqa: F401
except Exception as exc:
    _missing_deps.append(("lexicalrichness", exc))


def _format_human(result: dict) -> str:
    """Format results for human reading."""
    lines = []
    lines.append("═══ AI Slop Analysis ═══\n")

    if result["language_warning"]:
        lines.append(f"⚠ {result['language_warning']}")
        lines.append("")

    lines.append(f"Words: {result['word_count']}  |  Sentences: {result['sentence_count']}")
    lines.append("")

    # Metrics with thresholds
    b = result["burstiness"]
    b_flag = " ⚠ AI-like (uniform sentence lengths)" if b < 0.3 and result["sentence_count"] > 2 else ""
    lines.append(f"Burstiness:          {b:.3f}{b_flag}")

    ttr = result["ttr"]
    ttr_flag = " ⚠ AI-like (repetitive vocabulary)" if ttr < 0.4 and result["word_count"] > 20 else ""
    lines.append(f"TTR:                 {ttr:.3f}{ttr_flag}")

    lines += slopcore.profile(result["language"]).metric_lines(result)

    lines.append("")

    # Sentence stats
    lines.append(
        f"Sentence lengths: mean={result.get('sentence_length_mean', 0):.1f}, "
        f"stdev={result.get('sentence_length_stdev', 0):.1f}, "
        f"min={result.get('sentence_length_min', 0)}, "
        f"max={result.get('sentence_length_max', 0)}"
    )
    lines.append("")

    # Findings
    findings = result["findings"]
    if findings:
        lines.append(f"── Findings ({len(findings)} sentences flagged) ──\n")
        for f in findings:
            lines.append(f"  [{f['line']}] {f['sentence']}")
            for issue in f["issues"]:
                lines.append(f"      → {issue}")
            lines.append("")
    else:
        lines.append("No per-sentence findings. Text looks clean.\n")

    visual_findings = result.get("visual_findings") or []
    if visual_findings:
        lines.append(f"── Visual findings ({len(visual_findings)} flagged) ──\n")
        for finding in visual_findings:
            lines.append(f"  [{finding['line']}] {finding['issue']}")
        lines.append("")

    return "\n".join(lines)


def _format_findings(result: dict) -> str:
    """At most COMPACT_LIMIT findings, one per line: S<n> for sentence n, L<n> for source line n."""
    rows = [f"S{f['line']} \"{f['sentence']}\": {'; '.join(f['issues'])}" for f in result["findings"]]
    rows += [f"L{v['line']} {v['issue']}" for v in result["visual_findings"]]
    if len(rows) > COMPACT_LIMIT:
        rows = rows[:COMPACT_LIMIT] + [f"... {len(rows) - COMPACT_LIMIT} more; --json lists all"]
    # Without the warning, a German text would read "No findings." and look clean.
    warning = [f"Warning: {result['language_warning']}"] if result["language_warning"] else []
    return "\n".join(warning + (rows or ["No findings."]))


def _missing_deps_banner() -> str:
    rule = "═" * 72
    lines = [rule, "  STOP-SLOP ANALYZER: REQUIRED DEPENDENCIES MISSING, NO RESULTS", rule]
    lines += [f"  ✗ {name}: {type(exc).__name__}: {exc}" for name, exc in _missing_deps]
    lines += [
        "",
        "  The analyzer needs spaCy with en_core_web_sm and de_core_news_sm, textstat",
        "  and lexicalrichness.",
        "  Fix with uv (zero setup): brew install uv, then run tools/slopometer",
        "  Fix with pip: pip install -r tools/requirements.txt (includes both models)",
        rule,
    ]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Analyze text for AI-generated writing patterns."
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="Output as JSON")
    output.add_argument("--findings", action="store_true",
                        help=f"Print at most {COMPACT_LIMIT} findings, one per line, without metrics")
    parser.add_argument("--file", type=str, help="Read from file instead of stdin")
    parser.add_argument("--lang", choices=("auto",) + LANGUAGES, default="auto",
                        help="Language of the text (default: auto)")
    variants = tuple(dict.fromkeys(v for lang in LANGUAGES for v in slopcore.profile(lang).variants))
    parser.add_argument("--variant", choices=variants, default=None,
                        help="Standard for German text: ch (Switzerland, default) or de (Germany)")
    args = parser.parse_args()

    # Markdown is UTF-8. Without this, Windows Python before 3.15 reads and
    # prints with the code page, which fails on curly quotes and box lines.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    # Exit codes: 1 missing input file, 2 bad arguments (argparse), 3 missing dependencies.
    if args.file:
        try:
            with open(args.file, encoding="utf-8") as fh:
                text = fh.read()
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
    else:
        text = sys.stdin.read()

    # Read input first: a caller that writes stdin before reading stderr
    # deadlocks on macOS pipes if we exit with the banner unread.
    if not _missing_deps:
        # A model can import and still fail to load, for example one built
        # for another spaCy version. Load the one in use before analyzing.
        model = slopcore.profile(slopcore.resolve_language(args.lang, text)).model
        try:
            slopcore.load_model(model)
        except Exception as exc:
            _missing_deps.append((model, exc))
    if _missing_deps:
        print(_missing_deps_banner(), file=sys.stderr)
        sys.exit(3)

    result = analyze_text(text, language=args.lang, variant=args.variant)

    if args.json:
        print(json.dumps(result, indent=2))
    elif args.findings:
        print(_format_findings(result))
    else:
        print(_format_human(result))


if __name__ == "__main__":
    main()
