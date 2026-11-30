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
from slopcore import COMPACT_LIMIT, LANGUAGES, analyze_text  # noqa: E402,F401
from profile_en import ALL_AI_WORDS, HEDGE_WORD_RE, PLAIN_SWAPS  # noqa: E402,F401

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
        _model = slopcore.profile(_language).MODEL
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

    if result.get("language_warning"):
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

    if result.get("language") == "en":
        lines += _english_metric_lines(result)
    else:
        lines += _german_metric_lines(result)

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


def _german_metric_lines(result: dict) -> list[str]:
    """The metrics of the German profile."""
    lines = [
        f"Flesch (Amstad):     {result.get('flesch_amstad', 0):.1f} (higher is easier)",
        f"Wiener Sachtextformel: {result.get('wiener_sachtextformel', 0):.1f} (school grade)",
        "Readability formulas explain roughly a quarter to a third of reader difficulty.",
    ]
    for key, label in (("mtld", "MTLD"), ("hapax_ratio", "Hapax ratio"), ("yules_k", "Yule's K")):
        if result.get(key) is not None:
            lines.append(f"{label + ':':21}{result[key]:.3f}")
    lines.append(f"Em dashes:           {result.get('em_dash_count', 0)}")
    lines.append(f"Spaced dashes:       {result.get('spaced_dash_count', 0)}")
    return lines


def _english_metric_lines(result: dict) -> list[str]:
    """The metrics of the English profile, with their thresholds."""
    lines = []
    density = result["ai_vocabulary_density"]
    d_flag = " ⚠ High AI vocabulary density" if density > 10 else ""
    lines.append(f"AI vocab density:    {density:.1f}/1000 words{d_flag}")

    pvr = result["passive_voice_rate"]
    pvr_flag = " ⚠ High passive voice rate" if pvr > 0.2 else ""
    lines.append(f"Passive voice rate:  {pvr:.1%}{pvr_flag}")

    fk = result["flesch_kincaid_grade"]
    lines.append(f"Flesch-Kincaid:      {fk:.1f}")
    lines.append(f"SMOG:                {result.get('smog_index', 0):.1f}")
    lines.append(f"Dale-Chall:          {result.get('dale_chall_score', 0):.1f}")
    lines.append(f"Difficult words:     {result.get('difficult_word_rate', 0):.1%}")
    lines.append(
        "Readability formulas explain roughly a quarter to a third of reader difficulty."
    )

    mtld = result.get("mtld")
    if mtld is not None:
        mtld_flag = " ⚠ AI-like (low lexical diversity)" if mtld < 50 else ""
        lines.append(f"MTLD:                {mtld:.1f}{mtld_flag}")

    hapax = result.get("hapax_ratio")
    if hapax is not None:
        hapax_flag = " ⚠ AI-like (low hapax ratio)" if hapax < 0.58 else ""
        lines.append(f"Hapax ratio:         {hapax:.3f}{hapax_flag}")

    yules = result.get("yules_k")
    if yules is not None:
        yules_flag = " ⚠ AI-like (high vocabulary repetition)" if yules > 100 else ""
        lines.append(f"Yule's K:            {yules:.1f}{yules_flag}")

    cr = result.get("contraction_rate", 0)
    cr_note = " (formal/AI-like)" if cr == 0 and result["sentence_count"] > 3 else ""
    lines.append(f"Contraction rate:    {cr:.2f}/sentence{cr_note}")

    t2 = result.get("tier2_density", 0)
    lines.append(f"Tier-2 density:      {t2:.1f}/1000 words (flagged only in clusters)")

    c10 = result.get("kobak_common10_density", 0)
    c10_flag = " ⚠ Kobak common-10 cluster" if c10 > 20 else ""
    lines.append(f"Kobak common-10:     {c10:.1f}/1000 words{c10_flag}")

    em = result.get("em_dash_count", 0)
    em_note = " (house style: remove)" if em else ""
    lines.append(f"Em dashes:           {em}{em_note}")
    spaced = result.get("spaced_dash_count", 0)
    spaced_note = " (house style: remove)" if spaced else ""
    lines.append(f"Spaced dashes:       {spaced}{spaced_note}")
    curly = result.get("curly_quote_count", 0)
    if curly:
        lines.append(f"Curly quotes:        {curly} (weak alone: editors curl quotes too)")

    templates = result.get("syntactic_templates")
    if templates is not None:
        tr = templates["template_rate"]
        lines.append(
            f"Template rate:       {tr:.3f} "
            f"({templates['pos_token_count']} POS tokens; rises with length, "
            f"compare like-sized texts only)"
        )

    coordinations = result.get("coordination_lengths") or {}
    if any(coordinations.values()):
        lines.append(
            f"Coordinations:       {coordinations['pairs']} pairs, "
            f"{coordinations['triads']} triads, {coordinations['longer']} longer "
            f"(no threshold, compare like-sized texts only)"
        )

    stacks = result.get("noun_stacks") or []
    if stacks:
        lines.append(
            f"Noun stacks:         {len(stacks)} ({', '.join(stacks[:5])}"
            f"{', ...' if len(stacks) > 5 else ''})"
        )

    human = result.get("human_verbs") or []
    if human:
        lines.append(
            f"Human verbs:         {len(human)} ({', '.join(human[:5])}"
            f"{', ...' if len(human) > 5 else ''})"
        )

    markers = result.get("signature_markers") or {}
    if markers:
        rendered = ", ".join(f"{k}×{v}" for k, v in sorted(markers.items()))
        lines.append(f"Signature markers:   {rendered}")
    return lines


def _format_findings(result: dict) -> str:
    """At most COMPACT_LIMIT findings, one per line: S<n> for sentence n, L<n> for source line n."""
    rows = [f"S{f['line']} \"{f['sentence']}\": {'; '.join(f['issues'])}" for f in result["findings"]]
    rows += [f"L{v['line']} {v['issue']}" for v in result["visual_findings"]]
    if len(rows) > COMPACT_LIMIT:
        rows = rows[:COMPACT_LIMIT] + [f"... {len(rows) - COMPACT_LIMIT} more; --json lists all"]
    # Without the warning, a German text would read "No findings." and look clean.
    warning = [f"Warning: {result['language_warning']}"] if result.get("language_warning") else []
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
        "  Fix with pip: pip install -r tools/requirements.txt, then",
        "  python -m spacy download en_core_web_sm && python -m spacy download de_core_news_sm",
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
    variants = tuple(dict.fromkeys(v for lang in LANGUAGES for v in getattr(slopcore.profile(lang), "VARIANTS", ())))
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
        model = slopcore.profile(slopcore.resolve_language(args.lang, text)).MODEL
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
