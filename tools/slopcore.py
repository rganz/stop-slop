"""Language-independent parts of the stop-slop analyzer.

The core masks code, links and quotes, splits markdown into sentences and
paragraphs, runs the spaCy parse, checks visuals and document-wide patterns,
and computes metrics that need no word lists. Everything that depends on a
language (word lists, patterns, checks, thresholds, messages) lives in a
language profile, a module named profile_<language> that declares PROFILE, a
Profile. Profile is the whole interface between the core and a profile.
Profiles import only the public names of this module, not the ones with a
leading underscore.
"""

from __future__ import annotations

import bisect
import importlib
import re
import statistics
from dataclasses import dataclass, field
from typing import Callable

try:
    from lexicalrichness import LexicalRichness
except Exception:  # the entry script reports missing dependencies
    LexicalRichness = None

# Languages that have a profile module. "auto" picks one of them.
LANGUAGES = ("en", "de")

# Leading markdown decoration, stripped before the sentence-start anchors run.
# The consuming skill lints markdown, where "- You're absolutely right" and
# "**You're absolutely right**" are common.
MARKDOWN_PREFIX_RE = re.compile(r"^(?:[>\-*+#]+\s*|\d+[.)]\s*|[*_`]{1,3})+")

# A link, footnote, "et al.", a year in parentheses, a DOI or an arXiv id in
# the same sentence is a source, so the attribution is no longer unsourced.
# Checked on the sentence as written, because link targets are masked.
CITATION_RE = re.compile(
    r"\]\(|https?://|\[\^|\[\d+\]|\bet al\b|\((?:[^()]*\s)?(?:19|20)\d\d[a-z]?\)"
    r"|\bdoi\b|doi\.org|\barxiv\b",
    re.IGNORECASE,
)

# Citation and wrapper debris that chatbots leave in pasted text. The list
# follows Wikipedia's Signs of AI writing/Markup and the provider table in
# LOGIN's vermenschlichen pattern catalog. Matched on the sentence as written,
# because the debris sits in URLs and brackets that masking blanks.
CHAT_ARTIFACT_RE = re.compile(
    r"utm_source=(?:chatgpt\.com|openai|copilot\.com)|referrer=grok\.com|"
    r"\boaicite\b|\boai_citation\b|:contentReference\b|\battributableIndex\b|"
    r"\bturn\d+(?:search|news|view)\d+\b|\bgrok_render_citation_card\b|"
    r"\[cite:\s*\d+(?:,\s*\d+)*\]|\[span_\d+\]|【\d+†[^】]*】|"
    r"\[(?:web|attached_file):\d+\]|:::writing\{"
)

EM_DASH = "\u2014"
# An en dash or a double hyphen with a space on each side stands in for an
# em dash. An unspaced en dash marks a range ("2020\u20132024") and stays out.
SPACED_DASH_RE = re.compile(r"\s(?:\u2013|--)\s")
# Curly quotes and apostrophes. Weak alone, because editors curl them too
# (blader/humanizer, pattern 21), so they are counted, not flagged.
CURLY_QUOTES = "\u201c\u201d\u2018\u2019"

# Minimum POS tokens before syntactic-template rates are stable enough to
# report. Matches the conservative floors used for hapax/Yule's K/MTLD.
TEMPLATE_MIN_TOKENS = 100
MERMAID_WARN_NODES = 10
MERMAID_SPLIT_NODES = 20
MERMAID_LABEL_WORDS = 7
MERMAID_SUBGRAPH_DEPTH = 2
EMOJI_RE = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]")
BOLD_RE = re.compile(r"(\*\*|__)(.+?)\1", re.DOTALL)
MERMAID_ID = r"[A-Za-z_]\w*(?:-\w+)*"
# Flowchart shapes, longest delimiters first: (((x))) ((x)) ([x]) [[x]] [(x)] {{x}} [/x/] >x] [x] (x) {x}
NODE_LABEL_RE = re.compile(
    rf"\b({MERMAID_ID})\s*(?:"
    r"\(\(\((.*?)\)\)\)|\(\((.*?)\)\)|\(\[(.*?)\]\)|\[\[(.*?)\]\]|\[\((.*?)\)\]|\{\{(.*?)\}\}"
    r"|\[[/\\](.*?)[/\\]\]|>(.*?)\]|\[(.*?)\]|\((.*?)\)|\{(.*?)\})"
)
MERMAID_DIRECTIVE_RE = re.compile(
    r"^(?:%%|flowchart\b|graph\b|classDef\b|class\b|style\b|click\b|linkStyle\b|direction\b)",
    re.IGNORECASE,
)
MERMAID_PIPE_LABEL_RE = re.compile(r"\|[^|]*\|")
MERMAID_EDGE_TEXT_RE = re.compile(r"(?<![-.=<])(?:--|==|-\.)(?![-.=>])\s+.+?\s+(?=[-.=<]{2,})")
MERMAID_EDGE_RE = re.compile(r"<?[-.=]{2,}[>xo]?|&")
MERMAID_ID_RE = re.compile(MERMAID_ID)
# Paragraphs with at least this many sequence words read as steps.
SEQUENCE_MARKER_MIN = 3

FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEADING_RE = re.compile(r"^\s{0,3}#{1,6}\s+")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-+*]\s+|\d+[.)]\s+)")
BLOCKQUOTE_RE = re.compile(r"^\s*>\s?")
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
SENTENCE_BREAK_RE = re.compile(r"(?<=[.!?])\s+")
BLANK_LINE_RE = re.compile(r"\n[ \t]*\n")
ORDERED_MARKER_RE = re.compile(r"\s*(?:>\s*)*\d+[.)]")
WORD_CHAR_RE = re.compile(r"\w")
INLINE_CODE_RE = re.compile(r"(?<!`)(`+)(?!`)[^`\n]+?(?<!`)\1(?!`)")
LINK_TARGET_RE = re.compile(r"(?<=\])\([^)\s]*(?:\s+\"[^\"]*\")?\)")
BARE_URL_RE = re.compile(r"https?://[^\s<>]*[^\s<>.,;:!?)\]]")
# Text in straight or curly double quotes on one line. A quoted word is
# mentioned, not used: `("load-bearing", "not merely")` must not count as
# writing "load-bearing". Single quotes stay, because ' and ’ are also
# apostrophes. The length cap keeps an unmatched quote from blanking a line.
# The reader still reads a quoted word, so length metrics keep it.
# German quotes („…“, «…», »…«) count too.
QUOTED_RE = re.compile(
    r'"[^"\n]{1,200}"|“[^”\n]{1,200}”|„[^“”\n]{1,200}[“”]|«[^»\n]{1,200}»|»[^«\n]{1,200}«'
)

# Requirement lines follow a mandated template (criteria with an ID such as
# "C1-5:", or a template that each profile names in REQUIREMENT_RE), so style
# findings on them cannot be acted on.
REQUIREMENT_ID_RE = re.compile(
    r"^(?:\*\*|__)?\[?[A-Z][A-Za-z0-9]{0,7}(?:[-.]\d+)+[a-z]?\]?(?:\*\*|__)?\s*[:)\]]"
)
# "**Root cause:** ..." turns prose into a form; reported when two or more
# paragraphs open this way, so a single "**Note:**" stays quiet.
BOLD_LABEL_RE = re.compile(r"^\s*(?:[-+*]\s+|\d+[.)]\s+)?(\*\*|__)([^*_\n]{1,60}?)(?::\1|\1:)")
BOLD_LABEL_MIN = 2
REPEAT_MIN_WORDS = 6
REPEAT_JACCARD = 0.8
# A colon, semicolon or dash inside a span of the parse almost always means
# the parser joined two clauses: "Trigger: what fires each run ... or a schedule".
CLAUSE_BREAKS = {":", ";", "—", "–", "--"}


def mask_non_prose(text: str, quotes: bool = True) -> str:
    """Blank inline code, link targets, bare URLs and quoted text, keeping every offset.

    With quotes=False, quoted text stays, for metrics that measure what the
    reader reads.
    """
    for pattern in (INLINE_CODE_RE, LINK_TARGET_RE, BARE_URL_RE):
        text = pattern.sub(lambda match: " " * len(match.group(0)), text)
    if quotes:
        text = QUOTED_RE.sub(_blank_quote, text)
    return text


def _blank_quote(match) -> str:
    """Blank a quote but keep the period, question or exclamation mark that ends it.

    In 'removed "pinpointed." Reproducing ...' the period inside the quote also
    ends the sentence, and blanking it would merge two sentences.
    """
    quoted = match.group(0)
    end = re.search(r"[.!?]+(?=[\"”“»«]$)", quoted)
    if not end:
        return " " * len(quoted)
    return " " * end.start() + end.group(0) + " " * (len(quoted) - end.end())


# For the parser only, inline code, bare URLs and quoted text become one
# placeholder word instead of spaces, like readcheck does. Blanked, they left
# sentences without a subject or object: "`Resolver` (plain strings) and
# `Provider` (one per tenant) change only the database name." The word count
# and the word lists keep the blanked text. "Tok" fills spans under 7 characters.
PLACEHOLDERS = ("Codetok", "Tok")


def _placeholder(length: int) -> str:
    word = next((w for w in PLACEHOLDERS if len(w) <= length), "")
    return word + " " * (length - len(word))


def _parse_text(text: str) -> tuple[str, dict[int, str]]:
    """The text the parser reads, and the original of each placeholder by offset."""
    originals: dict[int, str] = {}

    def replace(match, keep_end: bool = False) -> str:
        found = match.group(0)
        # A quote keeps the period that ends it, as in _blank_quote.
        end = re.search(r"[.!?]+(?=[\"”]$)", found) if keep_end else None
        body = end.start() if end else len(found)
        if body >= len(PLACEHOLDERS[-1]):
            originals[match.start()] = found
        if not end:
            return _placeholder(body)
        return _placeholder(body) + end.group(0) + " " * (len(found) - end.end())

    text = LINK_TARGET_RE.sub(lambda match: " " * len(match.group(0)), text)
    for pattern in (INLINE_CODE_RE, BARE_URL_RE):
        text = pattern.sub(replace, text)
    text = QUOTED_RE.sub(lambda match: replace(match, keep_end=True), text)
    return text, originals


def is_placeholder(tok) -> bool:
    return tok.text in PLACEHOLDERS and tok.idx in tok.doc.user_data.get("originals", {})


def shown_token(tok) -> str:
    """The token as written: a placeholder shows the code, URL or quote again."""
    return tok.doc.user_data.get("originals", {}).get(tok.idx, tok.text)


def _trimmed_span(text: str, start: int, end: int) -> tuple[int, int] | None:
    """Return the non-space span inside text[start:end]."""
    segment = text[start:end]
    left = len(segment) - len(segment.lstrip())
    right = len(segment.rstrip())
    if left >= right:
        return None
    return start + left, start + right


def _sentence_spans_in_block(text: str, masked: str, start: int, end: int, prof) -> list[dict]:
    """Split one prose block at sentence ends found in the masked text.

    Spans are trimmed on the original text, so leading or trailing inline
    code and URLs stay inside; parts with no word character are dropped.
    The profile's keeps_sentence(before, after) keeps a sentence whole across
    a point that ends an abbreviation or an ordinal.
    """
    trimmed = _trimmed_span(text, start, end)
    if trimmed is None:
        return []

    block_start, block_end = trimmed
    content = masked[block_start:block_end]
    cuts = [
        match.start() for match in SENTENCE_BREAK_RE.finditer(content)
        if not ORDERED_MARKER_RE.fullmatch(content[:match.start()])
        and not prof.keeps_sentence(content[:match.start()], content[match.end():])
    ]
    spans = []
    for left, right in zip([0] + cuts, cuts + [len(content)]):
        part = _trimmed_span(text, block_start + left, block_start + right)
        if part and WORD_CHAR_RE.search(masked[part[0]:part[1]]):
            spans.append({"start": part[0], "end": part[1]})
    return spans


def _fence_segments(text: str) -> list[tuple[str | None, int, list[tuple[int, int, int, str]]]]:
    """Split text at code fences into (fence, opening_line, lines) runs.

    fence is None for prose and the fence's info word (for example "mermaid")
    inside a fence. Each line is (line_no, start, end, text); delimiter lines
    are dropped.
    """
    segments = []
    fence, opened, lines = None, 0, []
    pos = 0
    for line_no, raw in enumerate(text.splitlines(keepends=True), 1):
        line = raw.rstrip("\r\n")
        start, pos = pos, pos + len(raw)
        match = FENCE_RE.match(line)
        if not match:
            lines.append((line_no, start, start + len(line), line))
            continue
        segments.append((fence, opened, lines))
        fence = (line[match.end():].split() or [""])[0].lower() if fence is None else None
        opened, lines = line_no, []
    segments.append((fence, opened, lines))
    return segments


def _block_kind(text: str, start: int, end: int, prof) -> str:
    """Classify a prose block as "heading", "requirement" or "prose"."""
    first_line = text[start:end].split("\n", 1)[0]
    if HEADING_RE.match(first_line):
        return "heading"
    body = LIST_ITEM_RE.sub("", BLOCKQUOTE_RE.sub("", first_line, count=1), count=1).lstrip()
    # The block without its list or quote marker, so a profile can anchor
    # its template at the start of the block.
    block = body + text[start:end][len(first_line):]
    if REQUIREMENT_ID_RE.match(body) or prof.requirement_re.search(block):
        return "requirement"
    return "prose"


def _split_sentence_spans(text: str, masked: str, prof) -> list[dict]:
    """Split markdown prose into sentence spans. Code fences and tables are skipped.

    Headings and blockquote lines stand alone; a list item keeps its
    continuation lines, like a paragraph. Boundaries come from the masked text.
    Each span carries the "kind" of its block (see _block_kind).
    """
    spans = []

    def emit(block):
        if block:
            kind = _block_kind(text, *block, prof)
            spans.extend(
                {**span, "kind": kind} for span in _sentence_spans_in_block(text, masked, *block, prof)
            )

    for fence, _, lines in _fence_segments(masked):
        if fence is not None:
            continue
        block = None
        for _, start, end, line in lines:
            if not line.strip() or TABLE_ROW_RE.match(line):
                emit(block)
                block = None
            elif HEADING_RE.match(line) or BLOCKQUOTE_RE.match(line):
                emit(block)
                emit((start, end))
                block = None
            elif block is None or LIST_ITEM_RE.match(line):
                emit(block)
                block = (start, end)
            else:
                block = (block[0], end)
        emit(block)
    return spans


def _paragraph_ids(text: str, sentence_spans: list[dict]) -> list[int]:
    """Number each sentence's paragraph. Blank lines separate paragraphs."""
    breaks = [match.start() for match in BLANK_LINE_RE.finditer(text)]
    return [bisect.bisect_right(breaks, span["start"]) for span in sentence_spans]


# Words as the English profile counts them. A profile for a language with
# other letters ("Größe") sets its own word_re.
ASCII_WORD_RE = re.compile(r"[a-z]+(?:[-'][a-z]+)*")
LETTER_WORD_RE = re.compile(r"[^\W\d_]+(?:[-'’][^\W\d_]+)*")


def word_tokenize(text: str, word_re: re.Pattern = ASCII_WORD_RE) -> list[str]:
    """Simple whitespace + punctuation tokenizer."""
    return word_re.findall(text.lower())


def word_tokens(tokens: list) -> list:
    """spaCy tokens that a reader counts as words: a letter or digit, so masked code,
    spaces and markdown symbols add nothing, as in "10 words apart"."""
    return [tok for tok in tokens if not tok.is_space and any(ch.isalnum() for ch in tok.text)]


def stopword_share(words: list[str], stop_words: set[str]) -> float:
    """The share of words that are stop words of a language, to three places."""
    if not words:
        return 0.0
    return round(sum(1 for w in words if w in stop_words) / len(words), 3)


def _compute_burstiness(sentence_lengths: list[int]) -> float:
    """Burstiness = stdev / mean of sentence word counts. 0 if ≤1 sentence."""
    if len(sentence_lengths) < 2:
        return 0.0
    mean = statistics.mean(sentence_lengths)
    if mean == 0:
        return 0.0
    stdev = statistics.stdev(sentence_lengths)
    return round(stdev / mean, 4)


def _compute_ttr(words: list[str]) -> float:
    """Type-token ratio = unique words / total words."""
    if not words:
        return 0.0
    return round(len(set(words)) / len(words), 4)


def _spacy_analyze(text: str, nlp) -> dict:
    """Single spaCy pass over the full text. Returns reusable parser data."""
    doc = nlp(text)
    lemmas = {}
    for tok in doc:
        lower = tok.text.lower()
        if lower not in lemmas:
            lemmas[lower] = tok.lemma_.lower()

    return {"doc": doc, "lemmas": lemmas}


def _tokens_by_sentence(doc, sentence_spans: list[dict]) -> list[list]:
    """Map spaCy tokens to our markdown sentences by character offset, in one pass."""
    mapped = [[] for _ in sentence_spans]
    index = 0
    for tok in doc:
        if tok.is_space:
            continue
        while index < len(sentence_spans) and tok.idx >= sentence_spans[index]["end"]:
            index += 1
        if index == len(sentence_spans):
            break
        if tok.idx >= sentence_spans[index]["start"]:
            mapped[index].append(tok)
    return mapped


def _mean_dependency_distance(sentence_tokens: list[list]) -> float:
    sentence_means = []
    for tokens in sentence_tokens:
        clean = [tok for tok in tokens if not tok.is_punct]
        positions = {tok.i: idx for idx, tok in enumerate(clean)}
        distances = [
            abs(positions[tok.i] - positions[tok.head.i])
            for tok in clean
            if tok.head.i in positions and tok.head.i != tok.i
        ]
        if distances:
            sentence_means.append(statistics.mean(distances))
    if not sentence_means:
        return 0.0
    return round(statistics.mean(sentence_means), 4)


def _find_mermaid_visuals(segments: list, prof) -> list[dict]:
    """Size, label and nesting checks for each mermaid fence, bare IDs included.

    Label words are counted with the profile's word_re.
    """
    visuals = prof.visuals
    findings = []
    for fence, opened, lines in segments:
        if fence != "mermaid":
            continue
        nodes = set()
        depth = 0
        depth_reported = False
        for line_no, _, _, line in lines:
            stripped = line.strip()
            if stripped.lower().startswith("subgraph"):
                depth += 1
                if depth > MERMAID_SUBGRAPH_DEPTH and not depth_reported:
                    findings.append({
                        "line": line_no,
                        "kind": "mermaid",
                        "issue": visuals.subgraph_depth.format(depth=MERMAID_SUBGRAPH_DEPTH),
                    })
                    depth_reported = True
                continue
            if stripped == "end":
                depth = max(0, depth - 1)
                continue
            if not stripped or MERMAID_DIRECTIVE_RE.match(stripped):
                continue

            # ponytail: regex Mermaid parser. Misses one-line `graph TD; A-->B` diagrams,
            # `~~~` links, numeric IDs and v11 `@{ shape }` nodes; swap in a real parser
            # if one lands in Python.
            for match in NODE_LABEL_RE.finditer(line):
                label = next(g for g in match.groups()[1:] if g is not None).strip().strip("\"'")
                if EMOJI_RE.search(label):
                    findings.append({"line": line_no, "kind": "emoji", "issue": visuals.emoji})
                for label_line in re.split(r"<br\s*/?>", label, flags=re.IGNORECASE):
                    if len(word_tokenize(label_line, prof.word_re)) > MERMAID_LABEL_WORDS:
                        findings.append({
                            "line": line_no,
                            "kind": "mermaid",
                            "issue": visuals.label_words.format(words=MERMAID_LABEL_WORDS),
                        })
                        break
            bare = NODE_LABEL_RE.sub(lambda match: match.group(1), line)
            bare = MERMAID_EDGE_TEXT_RE.sub("", MERMAID_PIPE_LABEL_RE.sub(" ", bare))
            for part in MERMAID_EDGE_RE.split(bare):
                node = part.split(":::")[0].strip().rstrip(";")
                if MERMAID_ID_RE.fullmatch(node):
                    nodes.add(node)

        count = len(nodes)
        if count > MERMAID_SPLIT_NODES:
            findings.append({"line": opened, "kind": "mermaid", "issue": visuals.split_diagram.format(count=count)})
        elif count > MERMAID_WARN_NODES:
            findings.append({"line": opened, "kind": "mermaid", "issue": visuals.large_diagram.format(count=count)})
    return findings


def _paragraphs_for_steps(prose_lines: list[tuple[int, str]]) -> list[tuple[int, str]]:
    """Plain paragraphs (no lists, headings, quotes or tables) with their first line number."""
    paragraphs = []
    current = []
    first = 0
    for line_no, line in prose_lines + [(0, "")]:
        if not line.strip() or any(
            pattern.match(line) for pattern in (TABLE_ROW_RE, HEADING_RE, LIST_ITEM_RE, BLOCKQUOTE_RE)
        ):
            if current:
                paragraphs.append((first, " ".join(current)))
            current = []
            continue
        if not current:
            first = line_no
        current.append(line.strip())
    return paragraphs


def _detect_visuals(text: str, prose_word_count: int, prof) -> tuple[list[dict], float]:
    segments = _fence_segments(text)
    findings = _find_mermaid_visuals(segments, prof)
    visuals = prof.visuals

    prose_lines = []
    for fence, _, lines in segments:
        if fence is None:
            prose_lines.extend((line_no, line) for line_no, _, _, line in lines)
        else:
            prose_lines.append((0, ""))

    for line_no, line in prose_lines:
        stripped = line.lstrip()
        list_match = LIST_ITEM_RE.match(stripped)
        first_token = stripped[list_match.end():].split()[:1] if list_match else []
        if (HEADING_RE.match(stripped) and EMOJI_RE.search(stripped)) or (
            first_token and EMOJI_RE.search(first_token[0])
        ):
            findings.append({"line": line_no, "kind": "emoji", "issue": visuals.emoji})

    if visuals.sequence_marker_re is not None:
        for line_no, paragraph in _paragraphs_for_steps(prose_lines):
            if len(visuals.sequence_marker_re.findall(paragraph)) >= SEQUENCE_MARKER_MIN:
                findings.append({"line": line_no, "kind": "steps", "issue": visuals.steps})

    prose = mask_non_prose("\n".join(line for _, line in prose_lines))
    bold = [
        match for match in BOLD_RE.finditer(prose)
        # ponytail: lowercase __name__ spans read as Python dunders, not bold.
        if not (match.group(1) == "__" and re.fullmatch(r"[a-z][a-z0-9_]*", match.group(2)))
    ]
    bold_density = round(len(bold) / prose_word_count * 100, 2) if prose_word_count else 0
    return findings, bold_density


def _compute_hapax_ratio(words: list[str]) -> float | None:
    """Hapax legomena ratio = words appearing exactly once / unique words.
    AI: 0.45-0.60, Human: 0.60-0.85 (Opara 2024, top-4 feature).
    Returns None if fewer than 50 words (unstable on short text)."""
    if len(words) < 50:
        return None
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    unique = len(freq)
    if unique == 0:
        return 0.0
    hapax = sum(1 for c in freq.values() if c == 1)
    return round(hapax / unique, 4)


def _compute_yules_k(words: list[str]) -> float | None:
    """Yule's K = 10⁴ × (M₂ − N) / N² where N=total words, M₂=Σ(fᵢ²).
    Higher K = more repetitive = more AI-like.
    AI: 80-200, Human: 20-100 (multi_detector.py, Retengart/entropy-analysis).
    Returns None if fewer than 50 words."""
    if len(words) < 50:
        return None
    n = len(words)
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1
    m2 = sum(f * f for f in freq.values())
    if n * n == 0:
        return 0.0
    return round(10000 * (m2 - n) / (n * n), 2)


def _compute_syntactic_templates(pos_tags: list[str]) -> dict | None:
    """POS n-gram template repetition (Shaib et al. 2024, arXiv:2407.00211).

    A template is a POS n-gram that repeats at least twice. The rate is the
    fraction of n-gram positions covered by a repeated n-gram, averaged over
    n in 4..8.

    The rate is NOT length-invariant: it climbs with document size because
    longer texts give every n-gram more chances to recur. Measured on one
    human-written corpus it ran 0.13 at 150 words and 0.61 at 28k words, so
    the number is only comparable between texts of similar length and carries
    no AI-like threshold.

    Returns None below TEMPLATE_MIN_TOKENS POS tokens.
    """
    if len(pos_tags) < TEMPLATE_MIN_TOKENS:
        return None

    by_n = {}
    top_templates = []
    for n in range(4, 9):
        if len(pos_tags) < n:
            continue
        ngrams = [tuple(pos_tags[i:i + n]) for i in range(len(pos_tags) - n + 1)]
        counts = {}
        for gram in ngrams:
            counts[gram] = counts.get(gram, 0) + 1
        repeated = sum(1 for gram in ngrams if counts[gram] >= 2)
        by_n[n] = round(repeated / len(ngrams), 4)
        if n == 6:
            ranked = sorted(counts.items(), key=lambda kv: -kv[1])
            top_templates = [
                {"pattern": " ".join(gram), "count": count}
                for gram, count in ranked[:3] if count >= 2
            ]

    if not by_n:
        return None

    return {
        "template_rate": round(sum(by_n.values()) / len(by_n), 4),
        "by_n": by_n,
        "top_templates": top_templates,
        "pos_token_count": len(pos_tags),
    }


def match_labels(sent: str, patterns: list) -> list[str]:
    """Return the matched substrings for every pattern that fires."""
    hits = []
    for pattern in patterns:
        found = pattern.search(sent)
        if found:
            hits.append(found.group(0).strip())
    return hits


def excerpt(sentence: str) -> str:
    return sentence[:120] + ("..." if len(sentence) > 120 else "")


def _glossary_entry(sentence: str, match) -> bool:
    """A bold term with a colon alone on its line, the definition below it.

    That is the glossary format of the domain-modeling skill ("**Order**:" and
    the definition on the next line). The term is the content, not a field name.
    A list item ("- **Term**: explanation") still counts as a label.
    """
    rest_of_line = sentence[match.end():].split("\n", 1)[0]
    return not rest_of_line.strip() and not re.match(r"\s*(?:[-+*]|\d+[.)])\s", sentence)


def _document_issues(shown: list[str], kinds: list[str], prof) -> dict[int, list[str]]:
    """Issues that need the whole document: bold-label openers and repeated sentences.

    The profile words the messages: bold_label_message takes {label},
    repeat_message takes {sentence}.
    """
    issues: dict[int, list[str]] = {}
    prose = [idx for idx, kind in enumerate(kinds) if kind == "prose"]

    labels = [
        (idx, match.group(0).strip()) for idx in prose
        if (match := BOLD_LABEL_RE.match(shown[idx])) and not _glossary_entry(shown[idx], match)
    ]
    if len(labels) >= BOLD_LABEL_MIN:
        for idx, label in labels:
            issues.setdefault(idx, []).append(prof.bold_label_message.format(label=label))

    # Compared on the original text: code, hashes and paths distinguish log
    # lines that share a template once masked.
    seen: list[tuple[int, set[str]]] = []
    for idx in prose:
        words = set(re.findall(r"\w+", shown[idx].lower()))
        if len(words) < REPEAT_MIN_WORDS:
            continue
        for earlier, other in seen:
            if len(words & other) / len(words | other) >= REPEAT_JACCARD:
                issues.setdefault(idx, []).append(prof.repeat_message.format(sentence=earlier + 1))
                break
        seen.append((idx, words))
    return issues


def _apply_block_kinds(
    findings: list[dict], kinds: list[str], heading_prefixes: tuple[str, ...],
) -> list[dict]:
    """Drop findings on requirement lines; keep only word-choice issues on headings.

    heading_prefixes names the issues that apply to a heading, from the profile.
    """
    kept = []
    for finding in findings:
        kind = kinds[finding["line"] - 1]
        if kind == "requirement":
            continue
        if kind == "heading":
            finding["issues"] = [i for i in finding["issues"] if i.startswith(heading_prefixes)]
            if not finding["issues"]:
                continue
        kept.append(finding)
    return kept


def _never_keeps(before: str, after: str) -> bool:
    return False


@dataclass(frozen=True)
class VisualChecks:
    """How a profile words the core's visual findings, and its sequence words.

    subgraph_depth takes {depth}, label_words takes {words}, large_diagram and
    split_diagram take {count}. Without sequence_marker_re the check for steps
    in prose stays off, and steps is not used.
    """

    emoji: str
    subgraph_depth: str
    label_words: str
    large_diagram: str
    split_diagram: str
    sequence_marker_re: re.Pattern | None = None
    steps: str = ""

    def __post_init__(self):
        if self.sequence_marker_re is not None and not self.steps:
            raise ValueError("VisualChecks: sequence_marker_re needs a steps message")


@dataclass(frozen=True)
class Profile:
    """A Language profile (GLOSSARY.md): all that the core and the CLI need from one Language.

    Each module profile_<language> declares one as PROFILE.

    name is the language code and model the spaCy pipeline. word_re finds the
    words that the core counts. requirement_re marks a Requirement line. The
    core searches it on a block without its list or quote marker.
    heading_issue_prefixes starts the messages of the Findings that a heading
    keeps.
    bold_label_message takes {label} and repeat_message takes {sentence}, for
    the core's document checks. visuals words the visual findings.

    findings(doc) returns the per-sentence findings, {"line", "sentence",
    "issues"}, before the core drops those on requirement lines and headings
    and adds the document checks. metrics(doc, final_findings) returns the
    profile's metrics, given the findings after that step, and empty_metrics()
    returns them for an empty text, with the same keys. Both include
    "language_warning", None or a warning that the text is not in this
    language. metric_lines(result) returns the profile's metric lines for the
    human report.

    variants lists the national standards, the default first, or is empty.
    keeps_sentence(before, after) is True when the point at the end of before
    does not end the sentence.
    """

    name: str
    model: str
    word_re: re.Pattern
    requirement_re: re.Pattern
    heading_issue_prefixes: tuple[str, ...]
    bold_label_message: str
    repeat_message: str
    visuals: VisualChecks
    findings: Callable[[Document], list[dict]]
    metrics: Callable[[Document, list[dict]], dict]
    empty_metrics: Callable[[], dict]
    metric_lines: Callable[[dict], list[str]]
    variants: tuple[str, ...] = ()
    keeps_sentence: Callable[[str, str], bool] = _never_keeps


_profiles: dict[str, Profile] = {}
_models: dict = {}


def profile(language: str) -> Profile:
    """The Profile for a language in LANGUAGES, from the PROFILE of its module."""
    if language not in LANGUAGES:
        raise ValueError(f"no profile for language {language!r}; use one of {', '.join(LANGUAGES)}")
    if language not in _profiles:
        declared = importlib.import_module(f"profile_{language}").PROFILE
        if not isinstance(declared, Profile) or declared.name != language:
            raise TypeError(f"profile_{language}.PROFILE must be a Profile named {language!r}")
        _profiles[language] = declared
    return _profiles[language]


def load_model(name: str):
    """The spaCy pipeline with this name, loaded on first use."""
    if name not in _models:
        import spacy

        _models[name] = spacy.load(name)
    return _models[name]


@dataclass
class Document:
    """A text split into sentences and parsed, as the profiles read it.

    sentences have code, URLs and quotes blanked; shown are the sentences as
    written. sentence_lengths and read_text keep quoted words, because the
    reader reads them.
    """

    text: str
    raw_text: str
    sentences: list[str]
    shown: list[str]
    kinds: list[str]
    paragraph_ids: list[int]
    words: list[str]
    prose_text: str
    read_text: str
    read_word_count: int
    sentence_lengths: list[int]
    sentence_tokens: list[list] = field(default_factory=list)
    spacy_lemmas: dict = field(default_factory=dict)
    variant: str | None = None
    # Results a profile computes once and uses in both findings() and metrics().
    profile_cache: dict = field(default_factory=dict)


def _empty_core_metrics() -> dict:
    """The core's metrics of an empty text. _core_metrics returns the same keys in this order."""
    return {
        "word_count": 0,
        "sentence_count": 0,
        "burstiness": 0,
        "ttr": 0,
        "hapax_ratio": None,
        "yules_k": None,
        "em_dash_count": 0,
        "spaced_dash_count": 0,
        "curly_quote_count": 0,
        "syntactic_templates": None,
        "syntactic_templates_unavailable_reason": None,
        "sentence_length_mean": 0,
        "sentence_length_stdev": 0,
        "sentence_length_min": 0,
        "sentence_length_max": 0,
        "mean_dependency_distance": 0,
        "visual_findings": [],
        "bold_density": 0,
    }


def _result(core: dict, profile_metrics: dict, findings: list[dict], mtld: float | None,
            language: str, variant: str | None) -> dict:
    """The result schema: the core's metrics, the profile's, the findings, MTLD, language and variant."""
    return {
        **core,
        **profile_metrics,
        "findings": findings,
        "mtld": mtld,
        "language": language,
        "variant": variant,
    }


def _read_document(text: str, raw_text: str, prof) -> tuple[Document, list[dict]]:
    """Mask, split and count a stripped text, before the parse. Also returns the sentence spans."""
    # Inline code, link targets, URLs and quoted text become spaces, so offsets still line up.
    masked = mask_non_prose(text)
    spans = _split_sentence_spans(text, masked, prof)
    word_re = prof.word_re
    sentences = [masked[span["start"]:span["end"]].strip() for span in spans]
    prose_text = "\n".join(sentences)
    # A quoted word is a mention for the detectors, but the reader still reads
    # it, so word count, sentence length and readability keep quoted text.
    as_read = mask_non_prose(text, quotes=False)
    read_sentences = [as_read[span["start"]:span["end"]].strip() for span in spans]
    read_text = "\n".join(read_sentences)
    return Document(
        text=text,
        raw_text=raw_text,
        sentences=sentences,
        shown=[text[span["start"]:span["end"]] for span in spans],
        kinds=[span["kind"] for span in spans],
        paragraph_ids=_paragraph_ids(text, spans),
        words=word_tokenize(prose_text, word_re),
        prose_text=prose_text,
        read_text=read_text,
        read_word_count=len(word_tokenize(read_text, word_re)),
        sentence_lengths=[len(word_tokenize(s, word_re)) for s in read_sentences],
    ), spans


def detect_language(text: str) -> str:
    """German when the prose has more German than English function words, else English.

    Code, link targets and quotes don't count, so German quoted in an English
    sentence stays English. A text in another language goes to English, whose
    profile warns that the text does not look like English.
    """
    from spacy.lang.de.stop_words import STOP_WORDS as GERMAN
    from spacy.lang.en.stop_words import STOP_WORDS as ENGLISH

    words = LETTER_WORD_RE.findall(mask_non_prose(text).lower())
    german = sum(1 for word in words if word in GERMAN and word not in ENGLISH)
    english = sum(1 for word in words if word in ENGLISH and word not in GERMAN)
    return "de" if german > english else "en"


def resolve_language(language: str, text: str = "") -> str:
    """The language that "auto" stands for in this text, or the language as given."""
    return detect_language(text) if language == "auto" else language


def _resolve_variant(prof, variant: str | None) -> str | None:
    """The variant for a profile that has variants, else None. None picks the profile's first."""
    variants = prof.variants
    if not variants:
        return None
    if variant is None:
        return variants[0]
    if variant not in variants:
        raise ValueError(f"no variant {variant!r} for {prof.name}; use one of {', '.join(variants)}")
    return variant


def analyze_text(text: str, language: str = "auto", variant: str | None = None) -> dict:
    """Analyze text and return a metrics dictionary.

    language is "auto" or one of LANGUAGES. variant is the national standard
    for a language that has more than one, from the profile's variants; None
    picks the profile's default. Other languages ignore it. The result names
    the language whose profile checked the text, and the variant, or None.
    """
    language = resolve_language(language, text)
    prof = profile(language)
    variant = _resolve_variant(prof, variant)
    raw_text = text
    text = raw_text.strip()
    if not text:
        return _result(_empty_core_metrics(), prof.empty_metrics(), [], None, language, variant)

    doc, spans = _read_document(text, raw_text, prof)
    doc.variant = variant
    parse_text, originals = _parse_text(text)
    spacy_data = _spacy_analyze(parse_text, load_model(prof.model))
    spacy_data["doc"].user_data["originals"] = originals
    doc.spacy_lemmas = spacy_data["lemmas"]
    doc.sentence_tokens = _tokens_by_sentence(spacy_data["doc"], spans)

    findings = _apply_block_kinds(prof.findings(doc), doc.kinds, prof.heading_issue_prefixes)
    by_line = {finding["line"]: finding for finding in findings}
    for idx, issues in _document_issues(doc.shown, doc.kinds, prof).items():
        if idx + 1 in by_line:
            by_line[idx + 1]["issues"].extend(issues)
        else:
            findings.append({"line": idx + 1, "sentence": excerpt(doc.shown[idx]), "issues": issues})
    findings.sort(key=lambda finding: finding["line"])

    return _result(
        _core_metrics(doc, prof), prof.metrics(doc, findings), findings,
        _compute_mtld(doc.words, doc.prose_text), language, variant,
    )


def _core_metrics(doc: Document, prof: Profile) -> dict:
    """The core's metrics of a parsed text, in the order of _empty_core_metrics."""
    pos_tags = [tok.pos_ for tokens in doc.sentence_tokens for tok in tokens if not tok.is_punct]
    lengths = doc.sentence_lengths
    visual_findings, bold_density = _detect_visuals(doc.raw_text, doc.read_word_count, prof)
    return {
        "word_count": doc.read_word_count,
        "sentence_count": len(doc.sentences),
        "burstiness": _compute_burstiness(lengths),
        "ttr": _compute_ttr(doc.words),
        "hapax_ratio": _compute_hapax_ratio(doc.words),
        "yules_k": _compute_yules_k(doc.words),
        "em_dash_count": doc.prose_text.count(EM_DASH),
        "spaced_dash_count": len(SPACED_DASH_RE.findall(doc.prose_text)),
        # Counted on the sentences as written, because quoted spans are masked
        "curly_quote_count": sum(sum(s.count(q) for q in CURLY_QUOTES) for s in doc.shown),
        "syntactic_templates": _compute_syntactic_templates(pos_tags),
        "syntactic_templates_unavailable_reason": None,
        "sentence_length_mean": round(statistics.mean(lengths), 2) if lengths else 0,
        "sentence_length_stdev": round(statistics.stdev(lengths), 2) if len(lengths) >= 2 else 0,
        "sentence_length_min": min(lengths) if lengths else 0,
        "sentence_length_max": max(lengths) if lengths else 0,
        "mean_dependency_distance": _mean_dependency_distance(doc.sentence_tokens),
        "visual_findings": visual_findings,
        "bold_density": bold_density,
    }


def _compute_mtld(words: list[str], prose_text: str) -> float | None:
    """MTLD via lexicalrichness, from 50 words on, where it is stable."""
    if len(words) < 50 or LexicalRichness is None:
        return None
    try:
        return round(LexicalRichness(prose_text).mtld(threshold=0.72), 2)
    except Exception:
        return None
