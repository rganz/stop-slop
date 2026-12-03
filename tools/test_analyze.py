"""Tests for analyze.py — AI slop detection tool."""

import json
import re
import subprocess
import sys
import textwrap
import time
from pathlib import Path

import pytest

TOOL = str(Path(__file__).parent / "analyze.py")

# ---------------------------------------------------------------------------
# Fixtures — designed far from thresholds for stability
# ---------------------------------------------------------------------------

# Uniform sentence lengths, AI vocabulary, passive voice — classic AI slop
AI_TEXT = textwrap.dedent("""\
    The landscape of modern technology has undergone a transformative shift in recent years.
    This pivotal development delves into the multifaceted nature of digital innovation today.
    It is worth noting that the implications are significant for all stakeholders involved.
    The ecosystem has been fundamentally reshaped by these groundbreaking advancements overall.
    Each organization navigates this nuanced terrain with comprehensive and holistic approaches.
    The paradigm showcases how cutting-edge solutions foster synergy across the realm today.
    Moreover, this tapestry of innovation underscores the pivotal role of transformative tech.
    The landscape has been bolstered by meticulous efforts to streamline intricate processes.
    Furthermore, the comprehensive ecosystem elucidates the multifaceted interplay of factors.
    It is important to note that these developments have garnered significant attention lately.
""")

# Varied sentence lengths, no AI words, active voice, contractions
HUMAN_TEXT = textwrap.dedent("""\
    I fixed the bug Tuesday. Three hours of printf debugging — brutal.
    The parser choked on nested brackets because I'd forgotten to pop the stack after matching.
    Sarah caught it in review.
    We shipped the patch at 3am.
    Nobody complained, which honestly surprised me given how many users hit that endpoint daily.
    Next sprint I'm adding fuzz tests so we catch this stuff before it gets to prod.
""")

# Dedicated fixture: sentences with identical word counts for low burstiness
UNIFORM_SENTENCES = (
    "The system processes the input data. "
    "The module handles the output stream. "
    "The server manages the client request. "
    "The function returns the final result. "
    "The program validates the user input. "
    "The service monitors the active state. "
) * 3

# Dedicated fixture: wildly varied sentence lengths for high burstiness
VARIED_SENTENCES = (
    "No. "
    "I spent three weeks debugging that race condition in the connection pool and finally traced it "
    "to a missing mutex on the shared counter that two goroutines both wrote to under load. "
    "Fixed it. "
    "The whole cluster came back up, and latency dropped from 800ms p99 to under 12ms, which "
    "meant the on-call team could finally sleep through the night without getting paged every "
    "forty minutes about timeout errors that weren't even real timeouts. "
    "Done. "
)

# Dedicated fixture: heavy repetition for low TTR
REPETITIVE_TEXT = (
    "The system is good. The system is great. The system is fine. "
    "The system works well. The system runs well. The system performs well. "
    "The system is good. The system is great. The system is fine. "
    "The system handles things. The system manages things. The system does things. "
) * 3

# Dedicated fixture: passive voice
PASSIVE_TEXT = (
    "The report was written by the team. "
    "The system was tested by engineers. "
    "The decision was made by management. "
    "The code was reviewed by senior developers. "
    "The deployment was handled by operations. "
    "The bug was discovered during testing. "
)

# Non-repeating human prose, long enough for stable template rates (C8).
# VARIED_SENTENCES * 3 would repeat verbatim and score ~1.0 templated,
# which would make the comparison vacuous.
VARIED_LONG_TEXT = HUMAN_TEXT + " " + VARIED_SENTENCES

SINGLE_SENTENCE = "Hello world."
EMPTY_TEXT = ""
WHITESPACE_TEXT = "   \n\n  \t  "

# Every signature marker from the model-era tic family (C1)
SIGNATURE_TEXT = (
    "That constraint is load-bearing for the whole design. "
    "The load bearing wall analogy keeps coming up. "
    "My honest take is that the migration slipped a week. "
    "You caught the regression, and that is not nothing. "
    "Sit with that for a moment before you reply. "
    "The word critical there is doing a lot of work. "
    "The structural seams of the abstraction are undocumented. "
)

# One marker buried in ~780 filler words: density stays far under 10/1000 (C2)
RARE_MARKER_TEXT = (
    "The team met on Tuesday and moved the task to the next column. " * 60
    + "That retry check is load-bearing."
)

# "decisive" in its importance-inflation frames (C11)
DECISIVE_TEXT = (
    "The migration proved decisive for the quarter. "
    "Leadership must act decisively on the remaining backlog."
)

# Tier-2 words with no other signal present (C6)
TIER2_ONLY_TEXT = "The comprehensive review gave us crucial insights this week."

# Tier-2 words sharing a sentence with a tier-1 word (C6)
TIER2_WITH_SIGNAL_TEXT = "The comprehensive review delves into crucial insights."

# Five of the Kobak common-10 words (C7)
COMMON10_TEXT = (
    "Additionally the comprehensive study exhibited crucial insights within scope."
)

# Exactly two em dashes (C10)
EM_DASH_TEXT = "The build broke — twice — before lunch."

REAL_BEFORE_AFTER_PAIRS = [
    (
        "pair 1",
        "Trigger: the coherent task or session boundary has been reached with no active criteria and no blocking issue, or the user explicitly requested extract. It turns raw outcomes into durable knowledge under `raw/`, `wiki/`, and `schema.md`.",
        "Turn this task's raw outcomes into durable knowledge under `raw/`, `wiki/`, and `schema.md`. Terminal phase, runs at most once.",
    ),
    (
        "pair 2",
        "The current pull request gives every child model one healthy dummy entity to confirm the deployment succeeded. The diagram labels that entity as a deployment check because it does not measure domain health. Replace it with the platform and system flows the domain provides.",
        "Add monitoring signals to each child model before using its state to assess domain health.",
    ),
    (
        "pair 3",
        "For each ALZ domains you might create a specific health model that represents the system flows of that domain, with the resources that contribute to it. You can use a mix of manually build entities and modelling and combine it with discovery rules for places where you don't control the life cycle of the contributing resources.",
        "Combine manually modeled entities with discovery rules where resources change often. Split paths that fail independently, set the rollup behavior on each parent entity, then set an objective on the root.",
    ),
    (
        "pair 9",
        textwrap.dedent("""\
            - Tick `[x]` on the criterion when its test goes green. **Do this immediately. Do not batch check-offs for later.**
            - Paste raw shortened evidence (command output, test result, key lines) directly under the criterion line. Every `[x]` must have its proof inline — a checkmark without evidence is not a checkmark.
            - If you resolve an unknown during implementation, add it to the Decisions table with its VOI level and source.
            - If you discover a requirement not in the original EARS, note it but do NOT add it to the criteria. That's review's job.
            - Work only on the current correction's active criteria. Archived criteria remain out of scope unless the blueprint marks their baseline proof invalidated.
        """).strip(),
        textwrap.dedent("""\
            - Tick `[x]` the moment its test goes green. **Do not batch check-offs for later.**
            - Paste raw shortened evidence (command output, test result, key lines) directly under the criterion line. A checkmark without inline proof is not a checkmark.
            - Add any unknown you resolved to the Decisions table with its VOI level and source.
            - Note a requirement you discover outside the original EARS, and leave it out of the criteria. Inspect owns that call.
            - Work only on the current correction's active criteria. Archived criteria stay out of scope unless the blueprint marks their baseline proof invalidated.
        """).strip(),
    ),
    (
        "pair 13",
        "What it does not carry is dependency. Every alert rule is deployed independently of every other one, so nothing in the system knows that an ExpressRoute circuit, a firewall and a gateway are three parts of one connectivity service. Three alerts fire, and a human decides whether that adds up to an outage.",
        "AMBA-ALZ does not model dependencies between alert rules. An ExpressRoute circuit, a firewall, and a gateway can support one connectivity service, but their alerts remain independent. An operator must assess their combined effect.",
    ),
    (
        "pair 14",
        textwrap.dedent("""\
            - **Fewer alerts, not fewer measurements.** Alerting moves from every rule to the entities you decide matter, so notification volume tracks the number of real problems rather than the size of the estate.
            - **Criticality is expressed once, in the graph.** A dependency says which components a service actually needs, so importance comes from position in the graph instead of a severity set per rule.
            - **Recovery is visible, and measurable.** You see when something clears, and how long it was broken.
        """).strip(),
        textwrap.dedent("""\
            - **Consolidated alerts.** Multiple signals determine one entity state. An alert on that entity fires once when its state changes to degraded or unhealthy.
            - **Explicit dependencies.** Relationships describe which components a service depends on and how their health affects the parent entity.
            - **Health history.** Graph and timeline views show current and past entity states.
        """).strip(),
    ),
    (
        "pair 15",
        "`harvest` also reads the persisted task brief's Decisions table and \"Discovered during review\" section to learn what categories of criteria the EARS consistently misses — that meta-learning feeds the director's process memory and sharpens future EARS nudges.",
        "`harvest` also reads the persisted task brief's Decisions table and \"Discovered during review\" section to learn what categories of criteria the EARS consistently misses. That meta-learning feeds the director's process memory and sharpens future EARS nudges.",
    ),
]

# Same clause skeleton repeated: high POS n-gram template rate (C8)
TEMPLATED_TEXT = (
    "The system processes the input data quickly. "
    "The module handles the output stream quickly. "
    "The server manages the client request quickly. "
    "The function returns the final result quickly. "
    "The program validates the user input quickly. "
    "The service monitors the active state quickly. "
    "The worker collects the pending message quickly. "
    "The router forwards the inbound packet quickly. "
)

# Structurally repeated but NOT verbatim-duplicated. TEMPLATED_TEXT * 2 would
# score exactly 1.0 through duplication alone, proving nothing (C8).
TEMPLATED_LONG_TEXT = TEMPLATED_TEXT + (
    "The handler accepts the queued payload quickly. "
    "The parser rejects the malformed header quickly. "
    "The client retries the failed upload quickly. "
    "The daemon reloads the changed config quickly. "
    "The broker drops the expired session quickly. "
    "The agent reports the current status quickly. "
    "The filter removes the duplicate record quickly. "
    "The cache evicts the coldest entry quickly. "
)


# ---------------------------------------------------------------------------
# Function-level tests (import analyze module directly)
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def analyze_module():
    """Import analyze.py as a module."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("analyze", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def profile_en(analyze_module):
    """The English profile module, for tests that compare its word lists with the catalogs.
    analyze.py puts tools/ on the import path."""
    import importlib
    return importlib.import_module("profile_en")


@pytest.fixture(scope="module")
def profile_de(analyze_module):
    """The German profile module, for tests that compare its CHECKS registry with the catalog."""
    import importlib
    return importlib.import_module("profile_de")


class TestBurstiness:
    """Burstiness = stdev(sentence_lengths) / mean(sentence_lengths)."""

    def test_uniform_sentences_low_burstiness(self, analyze_module):
        result = analyze_module.analyze_text(UNIFORM_SENTENCES)
        assert result["burstiness"] < 0.2, f"Expected <0.2, got {result['burstiness']}"

    def test_varied_sentences_high_burstiness(self, analyze_module):
        result = analyze_module.analyze_text(VARIED_SENTENCES)
        assert result["burstiness"] > 0.5, f"Expected >0.5, got {result['burstiness']}"


class TestVocabularyDensity:
    """AI vocabulary density = count of Kobak words per 1000 words."""

    def test_ai_text_high_density(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert result["ai_vocabulary_density"] > 10, f"Expected >10, got {result['ai_vocabulary_density']}"

    def test_human_text_low_density(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        assert result["ai_vocabulary_density"] < 5, f"Expected <5, got {result['ai_vocabulary_density']}"


class TestLexicalDiversity:
    """TTR = unique words / total words."""

    def test_repetitive_text_low_ttr(self, analyze_module):
        result = analyze_module.analyze_text(REPETITIVE_TEXT)
        assert result["ttr"] < 0.3, f"Expected <0.3, got {result['ttr']}"

    def test_human_text_higher_ttr(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        assert result["ttr"] > 0.4, f"Expected >0.4, got {result['ttr']}"


class TestPassiveVoice:
    """Passive voice rate = passive sentences / total sentences."""

    def test_passive_text_high_rate(self, analyze_module):
        result = analyze_module.analyze_text(PASSIVE_TEXT)
        assert result["passive_voice_rate"] > 0.4, f"Expected >0.4, got {result['passive_voice_rate']}"

    def test_human_text_low_passive(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        assert result["passive_voice_rate"] < 0.2, f"Expected <0.2, got {result['passive_voice_rate']}"


class TestReadability:
    """Flesch-Kincaid grade level via textstat."""

    def test_readability_present(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert "flesch_kincaid_grade" in result
        assert isinstance(result["flesch_kincaid_grade"], (int, float))


class TestFindings:
    """Per-sentence findings with locations."""

    def test_ai_text_has_findings(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert len(result["findings"]) > 0
        finding = result["findings"][0]
        assert "sentence" in finding
        assert "issues" in finding
        assert "line" in finding

    def test_human_text_fewer_findings(self, analyze_module):
        ai_result = analyze_module.analyze_text(AI_TEXT)
        human_result = analyze_module.analyze_text(HUMAN_TEXT)
        assert len(human_result["findings"]) < len(ai_result["findings"])


class TestMarkdownSplitter:
    """Markdown block boundaries shape prose metrics."""

    @pytest.mark.parametrize(
        "text,expected_sentences,expected_words",
        [
            ("# Setup\nInstall the package.\nRun tests.", 3, 6),
            ("- Install dependencies\n- Run tests", 2, 4),
            ("> Quote here\nNormal line", 2, 4),
            ("| key | value |\n| a | b |\n\nThe prose stays.", 1, 3),
            ("Before text.\n```python\nprint('hello world')\n```\nAfter text.", 2, 4),
            ("This sentence wraps\nacross one newline before it ends.", 1, 9),
            ("1. Stop the worker.\n2. Restart it.\n3. Check logs.", 3, 7),
            ("- `--json`\n- `--file`\n- https://example.com/a/b\n\n## `analyze.py`\n\n"
             "The tool reads input from stdin today.", 1, 7),
        ],
    )
    def test_markdown_boundaries(self, analyze_module, text, expected_sentences, expected_words):
        result = analyze_module.analyze_text(text)
        assert result["sentence_count"] == expected_sentences
        assert result["word_count"] == expected_words

    @pytest.mark.parametrize("text", [
        "1. Stop the worker.",
        "> 1. Quoted step one.\n> 2. Quoted step two.",
        "- `--json`\n- https://example.com/a/b\n\nThe tool reads input from stdin today.",
    ], ids=["ordered-marker", "quoted-ordered-marker", "code-only-items"])
    def test_no_empty_sentences(self, analyze_module, text):
        """C5-4 - markers and code-only blocks never become sentences."""
        result = analyze_module.analyze_text(text)
        assert result["sentence_length_min"] > 0

    def test_hard_wrapped_bullet_is_one_sentence(self, analyze_module):
        """C4-9 - a continuation line stays in its list item."""
        text = "- " + " ".join(["alpha"] * 15) + "\n  " + " ".join(["beta"] * 15) + "."
        result = analyze_module.analyze_text(text)
        assert result["sentence_count"] == 1
        assert result["long_sentence_count"] == 1


class TestLongSentences:
    """C0-2 - sentences over 25 words are flagged."""

    def test_25_words_not_flagged(self, analyze_module):
        text = " ".join(["alpha"] * 25) + "."
        result = analyze_module.analyze_text(text)
        assert result["long_sentence_count"] == 0
        assert not any("Long sentence" in i for i in _issues_of(result))

    def test_26_words_flagged(self, analyze_module):
        text = " ".join(["alpha"] * 26) + "."
        result = analyze_module.analyze_text(text)
        assert result["long_sentence_count"] == 1
        assert any("Long sentence (26 words)" == i for i in _issues_of(result))


class TestPlainWordSwaps:
    """C0-3 - plain alternatives are reported once."""

    @pytest.mark.parametrize(
        "text,issue",
        [
            ('We utilize the cache.', 'Plain word: "utilize" -> "use"'),
            ('The job utilizes the cache.', 'Plain word: "utilizes" -> "use"'),
            ('The cache was Utilized today.', 'Plain word: "Utilized" -> "use"'),
            ('Run this in order to finish.', 'Plain word: "in order to" -> "to"'),
            ('It failed due to the fact that the disk filled.', 'Plain word: "due to the fact that" -> "because"'),
            ('Stop the worker prior to deploy.', 'Plain word: "prior to" -> "before"'),
        ],
    )
    def test_plain_swaps_flagged(self, analyze_module, text, issue):
        result = analyze_module.analyze_text(text)
        assert issue in _issues_of(result)

    def test_plain_words_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "We use the cache to finish because the disk filled before lunch."
        )
        assert not any("Plain word:" in i for i in _issues_of(result))

    @pytest.mark.parametrize("text", [
        "We implement the interface.",
        "However you configure it, the cache warms up.",
        "The job currently runs at night.",
    ])
    def test_technical_sense_alone_not_flagged(self, analyze_module, text):
        """Issue #3 item 5: these swaps misread technical prose when alone."""
        result = analyze_module.analyze_text(text)
        assert not any("Plain word:" in i for i in _issues_of(result)), text

    def test_technical_sense_flagged_next_to_another_issue(self, analyze_module):
        result = analyze_module.analyze_text("We implement the interface in order to finish.")
        issues = _issues_of(result)
        assert 'Plain word: "in order to" -> "to"' in issues
        assert 'Plain word: "implement" -> "do"' in issues

    def test_swap_list_has_no_ai_vocabulary(self, profile_en):
        """One word yields one issue: AI-list words stay out of the swap list."""
        assert set(profile_en.PLAIN_SWAPS) & profile_en.ALL_AI_WORDS == set()

    def test_every_swap_listed_in_phrases_reference(self, profile_en):
        """C0-15 - references/phrases.md lists the whole swap list."""
        phrases = (Path(__file__).parent.parent / "references" / "phrases.md").read_text()
        assert "## Plain Words" in phrases
        section = phrases.split("## Plain Words", 1)[1].split("\n## ", 1)[0]
        missing = [w for w in profile_en.PLAIN_SWAPS if f"| {w} |" not in section]
        assert missing == []


class TestNonProseMasking:
    """C4-3 - link targets, bare URLs and inline code are not prose."""

    URL = "https://example.com/" + "/".join(f"segment{i}" for i in range(26))

    @pytest.mark.parametrize("template", [
        "Read [the guide]({url}) before you start the migration next week, please.",
        "Read the guide {url} before you start the migration next week, please.",
    ], ids=["markdown-link", "bare-url"])
    def test_url_is_not_prose(self, analyze_module, template):
        result = analyze_module.analyze_text(template.format(url=self.URL))
        assert result["long_sentence_count"] == 0
        assert result["word_count"] == 11

    @pytest.mark.parametrize("text", [
        "`template_rate` is reported without a threshold.",
        "We utilize the pool, see https://example.com/pool/docs",
    ], ids=["leading-code", "trailing-url"])
    def test_findings_show_original_sentence(self, analyze_module, text):
        """C5-3 - masked code and URLs stay visible in findings."""
        result = analyze_module.analyze_text(text)
        assert [f["sentence"] for f in result["findings"]] == [text]

    @pytest.mark.parametrize("text,flagged,words", [
        ("Call `utilize()` on the pool.", False, 4),
        ("We utilize the pool.", True, 4),
    ])
    def test_inline_code_is_not_prose(self, analyze_module, text, flagged, words):
        result = analyze_module.analyze_text(text)
        assert any("Plain word:" in i for i in _issues_of(result)) is flagged
        assert result["word_count"] == words

    @pytest.mark.parametrize("text", [
        'Cut the tics of technical writing ("load-bearing", "not merely").',
        '"Implement an interface" stays.',
        "The word “utilize” is on the list.",
    ])
    def test_quoted_words_are_mentions(self, analyze_module, text):
        """Issue #3 item 3: a quoted word is mentioned, not used."""
        assert _issues_of(analyze_module.analyze_text(text)) == []

    def test_text_outside_quotes_still_checked(self, analyze_module):
        result = analyze_module.analyze_text('The "pool" utilizes memory.')
        assert 'Plain word: "utilizes" -> "use"' in _issues_of(result)

    def test_period_inside_quote_still_ends_sentence(self, analyze_module):
        result = analyze_module.analyze_text('We removed "exact" and "pinpointed." The rest stays as it was.')
        assert result["sentence_count"] == 2

    def test_quoted_text_counts_toward_word_count(self, analyze_module):
        """The reader still reads a quoted word, so it counts toward length."""
        assert analyze_module.analyze_text('Say "hello world" twice.')["word_count"] == 4

    def test_quoted_text_counts_toward_sentence_length(self, analyze_module):
        text = (
            'The team should write and validate the page called "Data and '
            'Confidentiality Rules for Every Approved AI Tool" before the '
            "planning review at the start of the next quarter."
        )
        result = analyze_module.analyze_text(text)
        assert result["long_sentence_count"] == 1
        assert "Long sentence (29 words)" in _issues_of(result)


class TestNominalizations:
    """C0-4 - stacked zombie nouns are flagged."""

    def test_nominalization_stack_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "The implementation of the configuration requires the utilization of resources."
        )
        assert result["nominalization_density"] > 0
        assert any(
            i == "Nominalizations: implementation, configuration, utilization"
            for i in _issues_of(result)
        )

    @pytest.mark.parametrize("text", [
        "We configured the service and deployed it twice.",
        "The configuration file lives in /etc.",
        "The sentence in this section cites the reference and its evidence.",
        "The references in each section give evidence for every sentence.",
    ])
    def test_nominalization_controls(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert not any("Nominalizations:" in i for i in _issues_of(result))


class TestAgentlessPassive:
    """C0-5 - only passive clauses without actors are findings."""

    def test_agentless_passive_flagged(self, analyze_module):
        result = analyze_module.analyze_text("The bug was discovered during testing.")
        assert "Passive voice with no actor: name who does it" in _issues_of(result)

    def test_passive_with_agent_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("The report was written by the team.")
        assert result["passive_voice_rate"] == 1.0
        assert not any("Passive voice with no actor" in i for i in _issues_of(result))


class TestMaskedPassive:
    """C5-2 - a passive counts only when its head verb is in the same sentence."""

    README_156 = (
        "`template_rate` is reported without a threshold. It is **not length-invariant**:\n"
        "on one human-written corpus it measured 0.13 at 150 words and 0.61 at 28,000\n"
        "words, because longer texts give every POS n-gram more chances to recur. Compare\n"
        "it only between texts of similar length. `pos_token_count` is reported alongside\n"
        "it so you can tell whether two numbers are comparable."
    )

    def test_imperative_after_code_led_sentence_not_passive(self, analyze_module):
        result = analyze_module.analyze_text(self.README_156)
        compare = [f for f in result["findings"] if f["sentence"].startswith("Compare")]
        assert not any("Passive voice" in i for f in compare for i in f["issues"])
        passive = [f["sentence"] for f in result["findings"] if any("Passive voice" in i for i in f["issues"])]
        assert any(s.startswith("`template_rate`") for s in passive)


class TestTrailingIngClause:
    """C0-6 - trailing present-participle clauses are flagged."""

    @pytest.mark.parametrize(
        "text,clause",
        [
            ("We shipped the patch, ensuring consistency across all regions.", "ensuring consistency"),
            ("The config is validated, highlighting the importance of careful review.", "highlighting the importance"),
        ],
    )
    def test_trailing_ing_flagged(self, analyze_module, text, clause):
        result = analyze_module.analyze_text(text)
        assert any(f'Trailing -ing clause: "{clause}"' in i for i in _issues_of(result))

    @pytest.mark.parametrize("text", [
        "Running the tests takes ten minutes.",
        "We kept testing the parser.",
        "After the release, using the new flag, we restarted the service.",
    ])
    def test_trailing_ing_controls(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert not any("Trailing -ing clause" in i for i in _issues_of(result))


class TestSubjectVerbDistance:
    """C0-7 - long subject to verb gaps are flagged."""

    def test_far_subject_verb_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "The service, which was deployed last week by the operations team after several delays, crashed."
        )
        assert result["mean_dependency_distance"] is not None
        assert any(
            'Subject far from verb: "service" ... "crashed"' in i
            for i in _issues_of(result)
        )

    def test_inline_code_subject_parsed_and_shown(self, analyze_module):
        """Inline code is one placeholder word for the parser, so it can be a subject."""
        result = analyze_module.analyze_text(
            "`PooledTenantConnectionStringResolver` (plain connection strings) and "
            "`PooledTenantNpgsqlDataSourceProvider` (one cached data source per tenant) "
            "change only the database name."
        )
        issues = [i for i in _issues_of(result) if i.startswith("Subject far from verb")]
        assert issues and '"`PooledTenantConnectionStringResolver`"' in issues[0]
        assert result["word_count"] == 15

    def test_ten_words_apart_flagged(self, analyze_module):
        """Distance counts like "10 words apart", as readcheck and the quick check do."""
        result = analyze_module.analyze_text(
            "Changes that involve destructive actions or hard-to-reverse decisions are one-way doors."
        )
        assert 'Subject far from verb: "Changes" ... "are" (10 words apart)' in _issues_of(result)

    def test_label_colon_not_flagged(self, analyze_module):
        """A colon between subject and verb means the parser joined two clauses."""
        result = analyze_module.analyze_text(
            "- **Trigger**: what fires each run, an **event** (a new email, a new issue) "
            "or a **schedule** (every morning)."
        )
        assert not any("Subject far from verb" in i for i in _issues_of(result))

    def test_close_subject_verb_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "The service crashed after the operations team deployed it last week."
        )
        assert not any("Subject far from verb" in i for i in _issues_of(result))


class TestReadabilityBattery:
    """C0-8 - textstat metrics are additive JSON keys."""

    def test_readability_keys_present(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert isinstance(result["smog_index"], (int, float))
        assert isinstance(result["dale_chall_score"], (int, float))
        assert isinstance(result["difficult_word_rate"], (int, float))

    def test_empty_input_has_new_keys(self, analyze_module):
        result = analyze_module.analyze_text("")
        for key in [
            "long_sentence_count",
            "plain_swap_count",
            "nominalization_density",
            "mean_dependency_distance",
            "smog_index",
            "dale_chall_score",
            "difficult_word_rate",
        ]:
            assert key in result

    def test_human_output_mentions_formula_limits(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        output = analyze_module._format_human(result)
        assert "quarter to a third" in output


class TestCompletenessDenial:
    """C0-9 - completeness denials are defensive negation."""

    def test_completeness_denial_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "This policy is one hardening step, not the complete fix for it."
        )
        assert any("Defensive negation" in i for i in _issues_of(result))

    def test_plain_contrast_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("Use the API, not the CLI.")
        assert not any("Defensive negation" in i for i in _issues_of(result))


def _visual_issues(result: dict) -> list[str]:
    return [finding["issue"] for finding in result["visual_findings"]]


def _total_issue_count(result: dict) -> int:
    return sum(len(finding["issues"]) for finding in result["findings"]) + len(result["visual_findings"])


def _mermaid_nodes(count: int) -> str:
    lines = ["```mermaid", "flowchart TD"]
    lines.extend(f"  n{i}[Node {i}]" for i in range(1, count + 1))
    lines.append("```")
    return "\n".join(lines)


class TestMermaidVisuals:
    """C1-2 - Mermaid diagram size and label checks."""

    @pytest.mark.parametrize(
        "node_count,expected",
        [
            (10, None),
            (11, "Mermaid diagram has 11 nodes"),
            (21, "Split Mermaid diagram"),
        ],
    )
    def test_mermaid_node_count(self, analyze_module, node_count, expected):
        result = analyze_module.analyze_text(_mermaid_nodes(node_count))
        issues = _visual_issues(result)
        if expected is None:
            assert not any("Mermaid diagram" in issue for issue in issues)
        else:
            assert any(expected in issue for issue in issues)

    @pytest.mark.parametrize(
        "label,flagged",
        [
            ("one two three four five six seven", False),
            ("one two three four five six seven eight", True),
        ],
    )
    def test_mermaid_label_words(self, analyze_module, label, flagged):
        text = f"```mermaid\nflowchart TD\n  A[{label}]\n```"
        result = analyze_module.analyze_text(text)
        has_label_issue = any("Mermaid label" in issue for issue in _visual_issues(result))
        assert has_label_issue is flagged

    @pytest.mark.parametrize(
        "body,flagged",
        [
            ("subgraph A\nsubgraph B\nx[Node]\nend\nend", False),
            ("subgraph A\nsubgraph B\nsubgraph C\nx[Node]\nend\nend\nend", True),
        ],
    )
    def test_mermaid_subgraph_depth(self, analyze_module, body, flagged):
        text = f"```mermaid\nflowchart TD\n{body}\n```"
        result = analyze_module.analyze_text(text)
        has_depth_issue = any("subgraph nesting" in issue for issue in _visual_issues(result))
        assert has_depth_issue is flagged

    @pytest.mark.parametrize(
        "text,expected",
        [
            ("```mermaid\nflowchart LR\n  " + " --> ".join(f"N{i}" for i in range(1, 26)) + "\n```",
             "Split Mermaid diagram (25 nodes)"),
            ("```mermaid\nflowchart TD\n  A --> B & C & D\n  B --> E & F\n  C --> G & H\n"
             "  D --> I & J\n  E --> K & L\n  A --> L\n```", "Mermaid diagram has 12 nodes"),
            ("~~~mermaid\nflowchart TD\n" + "\n".join(f"  n{i}[Node {i}]" for i in range(1, 13)) + "\n~~~",
             "Mermaid diagram has 12 nodes"),
            ("```mermaid\nflowchart TD\n" + "\n".join(f"  A{i % 10} -- yes --> A{(i + 1) % 10}" for i in range(30))
             + "\n```", None),
            ("```mermaid\nflowchart TD\n" + "\n".join(f"  n{i}((Node {i}))" for i in range(1, 22)) + "\n```",
             "Split Mermaid diagram (21 nodes)"),
            ("```mermaid\nflowchart TD\n" + "\n".join("  h" + str(i) + "{{Hex " + str(i) + "}}" for i in range(1, 22))
             + "\n```", "Split Mermaid diagram (21 nodes)"),
            ("```mermaid\nflowchart LR\n  A((circle)) --> B{{hex}} --> C(((dbl))) --> D>asym] --> E[/para/]"
             " --> F[(db)] --> G([stad]) --> H[[sub]] --> I --> J --> K\n```", "Mermaid diagram has 11 nodes"),
            ("```mermaid\nflowchart TD\n  A -- go --- B\n  B -- re-run --> C\n  C -->|go| D\n  D -. maybe .-> E\n"
             "  E == yes ==> F\n  F --- G\n  G --> H\n  H --> I\n  I --> J\n```", None),
        ],
        ids=["bare-chain-25", "chained-edges-12", "tilde-fence-12", "repeated-ids-edge-text-10",
             "circles-21", "hexagons-21", "mixed-shapes-11", "edge-text-10"],
    )
    def test_mermaid_unique_node_ids(self, analyze_module, text, expected):
        """C4-2 - count unique IDs, bare or labelled, in either fence style."""
        issues = _visual_issues(analyze_module.analyze_text(text))
        if expected is None:
            assert not any("Mermaid diagram" in issue for issue in issues), issues
        else:
            assert expected in issues, issues

    def test_plan_summary_design_diagram_has_no_node_count_finding(self, analyze_module):
        diagram = textwrap.dedent("""\
            ```mermaid
            flowchart TD
              IN["input text"] --> SPLIT["_split_sentences<br/>markdown-aware, skips code fences"]
              IN --> NLP["_spacy_analyze<br/>one parse"]
              NLP --> MAP["tokens per sentence<br/>by char offset"]
              SPLIT --> MAP
              MAP --> DET["per-sentence detectors<br/>existing + long,<br/>plain word, nominalization"]
              NLP --> DOC["doc metrics<br/>mean dependency distance"]
              IN --> TS["textstat<br/>FKGL + SMOG + Dale-Chall"]
              DET --> OUT["JSON / human report"]
              DOC --> OUT
              TS --> OUT
              IN --> VIS["_detect_visuals<br/>mermaid, emoji, steps in prose, bold_density"]
              VIS --> OUT
            ```
        """)
        result = analyze_module.analyze_text(diagram)
        assert not any("Mermaid diagram" in issue for issue in _visual_issues(result))


class TestDecorativeEmoji:
    """C1-3 - emoji as decoration is visual slop."""

    @pytest.mark.parametrize("text", [
        "## 🚀 Setup",
        "- ✅ Done",
        "```mermaid\nflowchart TD\n  A[✅ Done]\n```",
    ])
    def test_decorative_emoji_flagged(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert any("Emoji as decoration" in issue for issue in _visual_issues(result))

    def test_running_text_emoji_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("Ship it 🎉 today.")
        assert not any("Emoji as decoration" in issue for issue in _visual_issues(result))


class TestBoldDensity:
    """C1-4 - bold spans are a metric only."""

    def test_bold_density(self, analyze_module):
        result = analyze_module.analyze_text("**Bold** plain words here. __Strong__ more prose now.")
        assert result["bold_density"] == 25.0
        assert result["visual_findings"] == []

    def test_empty_bold_density(self, analyze_module):
        assert analyze_module.analyze_text("")["bold_density"] == 0

    @pytest.mark.parametrize("text", [
        "Plain words here.\n```python\nx = a**b**c\n```",
        "Pass `**kwargs**` to the call.",
        "Override __init__ and __repr__ in the class.",
    ], ids=["fence", "inline-code", "dunder"])
    def test_bold_density_ignores_code(self, analyze_module, text):
        """C4-8 - only prose bold counts."""
        assert analyze_module.analyze_text(text)["bold_density"] == 0


class TestStepsInProse:
    """C1-5 - dense sequences belong in numbered lists."""

    def test_steps_in_prose_flagged(self, analyze_module):
        text = "First, stop the worker, then clear the queue. Next, restart it. Finally, check logs."
        result = analyze_module.analyze_text(text)
        assert any("Steps in prose: use a numbered list" in issue for issue in _visual_issues(result))

    def test_two_markers_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("First, stop the worker, then restart it.")
        assert not any("Steps in prose" in issue for issue in _visual_issues(result))

    def test_numbered_list_not_flagged(self, analyze_module):
        text = "1. First, stop the worker.\n2. Then restart it.\n3. Finally, check logs."
        result = analyze_module.analyze_text(text)
        assert not any("Steps in prose" in issue for issue in _visual_issues(result))


class TestVisualFindingsContract:
    """C1-7 - visual findings use source line numbers."""

    def test_empty_and_plain_prose_visual_findings(self, analyze_module):
        assert analyze_module.analyze_text("")["visual_findings"] == []
        assert analyze_module.analyze_text("Plain prose only.")["visual_findings"] == []

    def test_visual_findings_shape_and_line(self, analyze_module):
        result = analyze_module.analyze_text("\nIntro.\n## 🚀 Setup")
        assert result["visual_findings"] == [
            {"line": 3, "kind": "emoji", "issue": "Emoji as decoration"}
        ]

    def test_human_output_prints_visual_findings(self, analyze_module):
        result = analyze_module.analyze_text(_mermaid_nodes(11))
        output = analyze_module._format_human(result)
        assert "Visual findings" in output


class TestRealBeforeAfterRegression:
    """C0-11 - real owner edits should reduce issue counts."""

    def test_regression_set_has_at_least_six_pairs(self):
        assert len(REAL_BEFORE_AFTER_PAIRS) >= 6

    @pytest.mark.parametrize("pair_id,before,after", REAL_BEFORE_AFTER_PAIRS)
    def test_before_has_more_issues_than_after(self, analyze_module, pair_id, before, after):
        before_count = _total_issue_count(analyze_module.analyze_text(before))
        after_count = _total_issue_count(analyze_module.analyze_text(after))
        assert before_count > after_count, (
            f"{pair_id}: before={before_count}, after={after_count}"
        )


class TestEdgeCases:
    """Empty, whitespace, single sentence — no crashes."""

    def test_empty_text(self, analyze_module):
        result = analyze_module.analyze_text(EMPTY_TEXT)
        assert result["burstiness"] == 0
        assert result["ttr"] == 0
        assert len(result["findings"]) == 0

    def test_whitespace_only(self, analyze_module):
        result = analyze_module.analyze_text(WHITESPACE_TEXT)
        assert result["burstiness"] == 0

    def test_single_sentence(self, analyze_module):
        result = analyze_module.analyze_text(SINGLE_SENTENCE)
        assert result["burstiness"] == 0  # can't compute variance with 1 sentence


class TestInflection:
    """Inflected forms of AI words must be detected (F1 fix)."""

    def test_verb_inflections_detected(self, analyze_module):
        text = (
            "The researcher delves into the topic. "
            "The team showcases their results. "
            "They fostered a culture of innovation. "
            "She is leveraging new technology. "
            "He bolstered the argument effectively."
        )
        result = analyze_module.analyze_text(text)
        assert result["ai_vocabulary_density"] > 30, (
            f"Inflected verbs not detected. Density: {result['ai_vocabulary_density']}"
        )

    def test_noun_plurals_detected(self, analyze_module):
        text = "The paradigms and ecosystems create synergies across realms."
        result = analyze_module.analyze_text(text)
        assert result["ai_vocabulary_density"] > 50, (
            f"Plural nouns not detected. Density: {result['ai_vocabulary_density']}"
        )


class TestMTLD:
    """MTLD metric from lexicalrichness (F3 fix)."""

    def test_mtld_present_for_long_text(self, analyze_module):
        # AI_TEXT is ~100 words, should be enough for MTLD
        result = analyze_module.analyze_text(AI_TEXT)
        assert "mtld" in result

    def test_mtld_none_for_short_text(self, analyze_module):
        result = analyze_module.analyze_text(SINGLE_SENTENCE)
        assert result["mtld"] is None


class TestHapaxRatio:
    """Hapax legomena ratio = words appearing once / unique words.
    AI: 0.45-0.60, Human: 0.60-0.85 (Opara 2024, StyloAI)."""

    def test_repetitive_text_low_hapax(self, analyze_module):
        result = analyze_module.analyze_text(REPETITIVE_TEXT)
        assert result["hapax_ratio"] is not None
        assert result["hapax_ratio"] < 0.15, (
            f"Repetitive text should have very low hapax ratio, got {result['hapax_ratio']}"
        )

    def test_ai_text_has_hapax(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert result["hapax_ratio"] is not None

    def test_human_text_higher_hapax_than_repetitive(self, analyze_module):
        result_human = analyze_module.analyze_text(HUMAN_TEXT)
        result_rep = analyze_module.analyze_text(REPETITIVE_TEXT)
        if result_human["hapax_ratio"] is not None and result_rep["hapax_ratio"] is not None:
            assert result_human["hapax_ratio"] > result_rep["hapax_ratio"], (
                f"Human hapax={result_human['hapax_ratio']} should be > "
                f"repetitive hapax={result_rep['hapax_ratio']}"
            )

    def test_none_for_short_text(self, analyze_module):
        result = analyze_module.analyze_text(SINGLE_SENTENCE)
        assert result["hapax_ratio"] is None


class TestYulesK:
    """Yule's K = 10⁴ × (M₂ − N) / N². Higher = more repetitive.
    AI: 80-200, Human: 20-100 (multi_detector.py, Retengart)."""

    def test_repetitive_text_high_k(self, analyze_module):
        result = analyze_module.analyze_text(REPETITIVE_TEXT)
        assert result["yules_k"] is not None
        assert result["yules_k"] > 80, (
            f"Repetitive text should have high Yule's K, got {result['yules_k']}"
        )

    def test_varied_text_lower_k(self, analyze_module):
        result_rep = analyze_module.analyze_text(REPETITIVE_TEXT)
        long_varied = VARIED_SENTENCES * 3
        result_var = analyze_module.analyze_text(long_varied)
        if result_var["yules_k"] is not None and result_rep["yules_k"] is not None:
            assert result_var["yules_k"] < result_rep["yules_k"], (
                f"Varied text K={result_var['yules_k']} should be < "
                f"repetitive text K={result_rep['yules_k']}"
            )

    def test_none_for_short_text(self, analyze_module):
        result = analyze_module.analyze_text(SINGLE_SENTENCE)
        assert result["yules_k"] is None


class TestContractionRate:
    """Contraction rate = contractions per sentence. AI uses fewer."""

    def test_human_text_has_contractions(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        assert result["contraction_rate"] > 0, (
            f"Human text with contractions should have rate > 0, got {result['contraction_rate']}"
        )

    def test_ai_text_no_contractions(self, analyze_module):
        result = analyze_module.analyze_text(AI_TEXT)
        assert result["contraction_rate"] == 0, (
            f"AI text fixture has no contractions, expected rate 0, got {result['contraction_rate']}"
        )


class TestSentenceStarters:
    """AI-typical sentence starters produce per-sentence findings."""

    def test_ai_starters_flagged(self, analyze_module):
        text = (
            "Furthermore, the system processes data efficiently. "
            "Moreover, the architecture supports scaling. "
            "Additionally, the team implemented caching. "
            "The server handles requests well."
        )
        result = analyze_module.analyze_text(text)
        starter_findings = [
            f for f in result["findings"]
            if any("AI-typical starter" in i for i in f["issues"])
        ]
        assert len(starter_findings) == 3, (
            f"Expected 3 AI-starter findings, got {len(starter_findings)}"
        )

    def test_normal_starters_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        starter_findings = [
            f for f in result["findings"]
            if any("AI-typical starter" in i for i in f["issues"])
        ]
        assert len(starter_findings) == 0, (
            f"Human text should have no AI-starter findings, got {len(starter_findings)}"
        )


def _issues_of(result: dict) -> list[str]:
    """Flatten every issue string across all findings."""
    return [issue for f in result["findings"] for issue in f["issues"]]


class TestSignatureMarkers:
    """C1/C2 — model-era tics are counted by occurrence, not by density."""

    def test_signature_markers_all_detected(self, analyze_module):
        result = analyze_module.analyze_text(SIGNATURE_TEXT)
        markers = result["signature_markers"]
        expected = {
            "load-bearing", "honest take", "not nothing",
            "sit with that", "doing a lot of work", "seam",
        }
        assert expected <= set(markers), f"Missing: {expected - set(markers)}"
        assert all(markers[m] >= 1 for m in expected), markers
        assert markers["load-bearing"] == 2, "both spellings must count"

    def test_rare_marker_survives_density_floor(self, analyze_module):
        result = analyze_module.analyze_text(RARE_MARKER_TEXT)
        assert result["word_count"] > 600, result["word_count"]
        assert result["ai_vocabulary_density"] < 10, (
            "premise broken: density must stay under the flag threshold, "
            f"got {result['ai_vocabulary_density']}"
        )
        assert result["signature_markers"].get("load-bearing") == 1
        assert any("load-bearing" in i for i in _issues_of(result)), (
            "single rare marker must still produce a per-sentence finding"
        )

    @pytest.mark.parametrize("sentence", [
        "The coal seam runs beneath the valley for three kilometres.",
        "Seam carving is a content-aware image resizing algorithm.",
        "She reinforced the seam with a double stitch.",
        "Check the weld seam for porosity before shipping.",
    ])
    def test_literal_domain_nouns_not_flagged(self, analyze_module, sentence):
        """`seam` is an ordinary noun in geology, imaging, sewing and welding."""
        result = analyze_module.analyze_text(sentence)
        assert result["signature_markers"] == {}, (
            f"false positive on: {sentence!r} -> {result['signature_markers']}"
        )

    def test_metaphorical_seam_flagged(self, analyze_module):
        result = analyze_module.analyze_text(
            "The load-bearing seams of the design are undocumented."
        )
        assert result["signature_markers"].get("seam") == 1

    def test_clean_text_has_no_markers(self, analyze_module):
        result = analyze_module.analyze_text(HUMAN_TEXT)
        assert result["signature_markers"] == {}


class TestNegativeParallelism:
    """C3 — negation-then-correction frames, without flagging plain negation."""

    @pytest.mark.parametrize("sentence", [
        "It's not a caching problem, it's a schema problem.",
        "The bottleneck isn't the disk, it's the lock contention.",
        "This is not just a refactor but a rewrite.",
        "It is not only slower but also harder to read.",
        "You spotted the leak, and that's not nothing.",
        "That is not a bug but a missing guard.",
    ])
    def test_constructions_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any("Negative parallelism" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "I did not fix it yesterday.",
        "The cache is not enabled on staging.",
        # Concessive "but": a new clause, not an alternative predicate.
        "The build is not reproducible but we ship it anyway.",
    ])
    def test_plain_negation_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Negative parallelism" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )


class TestDefensiveNegation:
    """Defensive tails that deny a weaker claim the reader never made."""

    @pytest.mark.parametrize("sentence", [
        "The test asserts elapsed time, not merely that an error came back.",
        "The guard must fail on a mutation, not merely succeed on a clean tree.",
        "It asserts on the engine's produced error, not just a config flag.",
        "Run the suite against the real API, not only the recorded fixtures.",
        "The assertions are load-bearing, not decorative.",
        "This is a required implementation detail, not an optional nicety.",
    ])
    def test_defensive_tails_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any("Defensive negation" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        # Restrictive negation with no trailing comma frame.
        "The runner does not merely warn on a failed gate.",
        "We did not just ship it without review.",
        # Resolves into "but", so negative parallelism owns this one.
        "This is not just a refactor, but a rewrite.",
        "The queue drains slowly, not because of the disk.",
    ])
    def test_non_defensive_negation_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Defensive negation" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    def test_one_negation_frame_yields_one_issue(self, analyze_module):
        """A sentence both detectors match is reported once.

        ", not just" satisfies the defensive tail and "not just ... but"
        satisfies negative parallelism. The guard is control flow rather than
        a lookahead, so it holds regardless of what sits between them.
        """
        sentence = "The build passes, not just on my machine, but it's broken in CI."
        issues = _issues_of(analyze_module.analyze_text(sentence))
        assert any("Negative parallelism" in i for i in issues), issues
        assert not any("Defensive negation" in i for i in issues), issues

    def test_pathological_whitespace_completes_promptly(self, analyze_module):
        """Ambiguous quantifiers over the same run of spaces backtrack.

        Measured at 8.2s for 20k spaces before the article was given its own
        whitespace, so this fails loudly rather than hanging the caller.
        """
        text = "The check is required, not" + " " * 20000 + "optional."
        start = time.perf_counter()
        analyze_module.analyze_text(text)
        assert time.perf_counter() - start < 2.0


class TestSycophancy:
    """C4 — validation openers, curly and straight apostrophes alike."""

    @pytest.mark.parametrize("sentence", [
        "You're absolutely right, the migration order was wrong.",
        "You\u2019re absolutely right, the migration order was wrong.",
        "You are absolutely right, the migration order was wrong.",
        "You're right to call that out.",
        "Great question! The retry budget is per-host.",
        "That's a sharp insight about the queue depth.",
    ])
    def test_openers_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any("Sycophantic opener" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "You right-shifted the deploy window by an hour.",
        "You will need the admin token for that endpoint.",
        # "right to left" is a direction, not a speech act.
        "You're right to left of the divider.",
    ])
    def test_ordinary_second_person_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Sycophantic opener" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "- You're absolutely right, the migration order was wrong.",
        "> You're absolutely right about that.",
        "**You're absolutely right**, the order was wrong.",
    ])
    def test_markdown_decorated_openers_flagged(self, analyze_module, sentence):
        """The consuming skill lints markdown, where openers carry list and
        emphasis prefixes."""
        result = analyze_module.analyze_text(sentence)
        assert any("Sycophantic opener" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )


class TestThroatClearing:
    """C5 — metadiscourse preamble before the actual content."""

    @pytest.mark.parametrize("sentence", [
        "Let me be honest, the index was never used.",
        "To be clear, the job runs hourly.",
        "Here's the thing: the worker never acked.",
        "Let's unpack why the retry loop stalled.",
        "I need to be brutally honest about the timeline.",
    ])
    def test_preambles_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any("Throat-clearing" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "The index was never used.",
        "I want to be clear-headed about this.",
        "To be fair to him, the spec was ambiguous.",
        "We need to be fair in the scheduling algorithm.",
        "The queue is designed to be fair.",
    ])
    def test_ordinary_use_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Throat-clearing" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )


class TestFillerPhrases:
    """The filler phrases listed in references/phrases.md are flagged."""

    @pytest.mark.parametrize("sentence,phrase", [
        ("When it comes to caching, the proxy wins.", "when it comes to"),
        ("At the end of the day, the proxy wins.", "at the end of the day"),
        ("The proxy is, at its core, a cache.", "at its core"),
        ("In a world where latency matters, the proxy wins.", "in a world where"),
        ("The reality is that the proxy wins.", "the reality is"),
    ])
    def test_filler_flagged(self, analyze_module, sentence, phrase):
        result = analyze_module.analyze_text(sentence)
        assert f'Filler phrase: "{phrase}"' in " | ".join(_issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "The backup runs at the end of the day.",
        "The reactor overheated at its core.",
        "The train brakes hard when it comes to a stop.",
        "The reality isn't settled yet.",
        "Its core module loads first.",
    ])
    def test_literal_use_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Filler phrase" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence,issue", [
        ("It's worth noting that the proxy caches.",
         'AI-typical phrase: "it is worth noting"'),
        ("It’s important to note that the proxy caches.",
         'AI-typical phrase: "it is important to note"'),
        ("In today’s market, the proxy wins.",
         "AI-typical starter: \"in today's\""),
    ])
    def test_contracted_and_curly_forms_flagged(self, analyze_module, sentence, issue):
        result = analyze_module.analyze_text(sentence)
        assert issue in _issues_of(result), f"not flagged: {sentence!r}"

    def test_every_listed_filler_phrase_flagged(self, analyze_module):
        """references/phrases.md and the analyzer cover the same filler phrases."""
        phrases = (Path(__file__).parent.parent / "references" / "phrases.md").read_text(
            encoding="utf-8"
        )
        section = phrases.split("Also cut these filler phrases:", 1)[1].split("\n## ", 1)[0]
        listed = re.findall(r'^- "(.+)"$', section, re.MULTILINE)
        assert listed, "the filler list in phrases.md was not found"
        labels = ("Filler phrase", "AI-typical phrase", "AI-typical starter")
        missed = []
        for item in listed:
            sentence = item.replace("[X]", "market") + ", the proxy wins."
            issues = _issues_of(analyze_module.analyze_text(sentence))
            if not any(i.startswith(labels) for i in issues):
                missed.append(item)
        assert missed == []


class TestVagueClaims:
    """Claims credited to nobody, and trends told without a number."""

    @pytest.mark.parametrize("sentence", [
        "Studies show that remote workers are happier.",
        "Research indicates that hybrid models win.",
        "Many experts agree that offices will shrink.",
        "It’s widely believed that caching fixes this.",
        "According to experts, the API is stable.",
        "Industry reports suggest the market is growing.",
        "Some people say the tool is slow.",
        "Postgres is widely regarded as the safe default.",
        "Observers note that the market shifted.",
    ])
    def test_unsourced_attribution_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Unsourced attribution") for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "Our research shows a drop in tail latency.",
        "The two studies found no effect.",
        "Google's researchers found the bug.",
        "Recent studies show a shift in vocabulary [1].",
        "Studies show the shift ([Kobak et al.](https://arxiv.org/abs/2406.07016)).",
        "The experts on call agreed to roll back.",
        "The study shows no regression.",
    ])
    def test_named_or_cited_source_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Unsourced attribution") for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "In recent years, remote hiring has significantly increased.",
        "Usage grew rapidly after the launch.",
        "This greatly reduces memory use.",
        "Over the past few years, the team has expanded.",
    ])
    def test_unquantified_trend_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Unquantified trend") for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "Remote hiring increased by 40% between 2021 and 2024.",
        "Latency dropped sharply from 900 ms to 120 ms.",
        "The rapidly changing schema broke the parser.",
        "Memory use fell after the cache change.",
    ])
    def test_quantified_or_plain_trend_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Unquantified trend") for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )


class TestDiscussionClaims:
    """A topic said to shape discussions, and facts tied to a wider whole."""

    @pytest.mark.parametrize("sentence", [
        "The album has shaped conversations about grief in pop music.",
        "The ruling sparked a broader debate on privacy.",
        "Her work prompted broader reflection on memory.",
        "The novel raises profound philosophical questions.",
        "The project contributed to wider discussions about open data.",
        "The building remains part of debates about urban renewal.",
        "The case generated considerable debate.",
    ])
    def test_discussion_claim_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Discussion claim") for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "We discussed the naming in the review.",
        "The meeting raised three questions about the schema.",
        "The flag shapes the output of the parser.",
        "The ruling sparked a debate on privacy ([Smith 2024](https://example.org/smith)).",
    ])
    def test_named_or_plain_discussion_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Discussion claim") for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    def test_wider_whole_flagged(self, analyze_module):
        result = analyze_module.analyze_text("The festival forms part of the wider cultural life of the region.")
        assert any(i.startswith("Wider-whole claim") for i in _issues_of(result))

    def test_plain_part_of_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("This module forms part of the build pipeline.")
        assert not any(i.startswith("Wider-whole claim") for i in _issues_of(result))


class TestNotabilityClaims:
    """Notability told through media coverage or an online presence."""

    @pytest.mark.parametrize("sentence", [
        "The band has been featured in various national publications.",
        "The startup received widespread media attention.",
        "The museum garnered significant coverage.",
        "It drew international media coverage.",
        "The chef was featured in outlets such as Vogue.",
    ])
    def test_media_coverage_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Media-coverage claim") for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "The release got attention from two reviewers.",
        "We need more attention on the flaky test.",
        "The patch received a review from Anna.",
    ])
    def test_plain_attention_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Media-coverage claim") for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "The author maintains an active social media presence.",
        "The company has a strong digital presence.",
    ])
    def test_online_presence_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Online-presence claim") for i in _issues_of(result))

    def test_web_presence_team_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("Our web presence team owns the site.")
        assert not any(i.startswith("Online-presence claim") for i in _issues_of(result))


class TestChatArtifacts:
    """Citation and wrapper debris that chatbots leave in pasted text."""

    @pytest.mark.parametrize("text, artifact", [
        ("See [the article](https://example.com/x?utm_source=chatgpt.com) for details.", "utm_source=chatgpt.com"),
        ("The town has 4000 inhabitants.:contentReference[oaicite:0]{index=0}", ":contentReference"),
        ("Founded in 1990 [cite: 1].", "[cite: 1]"),
        ("The bridge opened in 1932 【85†L261-269】.", "【85†L261-269】"),
        ("Revenue rose [web:1].", "[web:1]"),
        (':::writing{variant="standard" id="12"}', ":::writing{"),
    ])
    def test_artifact_flagged(self, analyze_module, text, artifact):
        result = analyze_module.analyze_text(text)
        assert f'Chatbot artifact: "{artifact}": remove it' in _issues_of(result)

    def test_artifact_in_inline_code_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text("The `oaicite` marker comes from ChatGPT.")
        assert not any(i.startswith("Chatbot artifact") for i in _issues_of(result))


class TestRecapFrames:
    """Closing recaps and opening previews that restate instead of adding."""

    @pytest.mark.parametrize("sentence,label", [
        ("In summary, remote work is shaped by these factors.", "Recap opener"),
        ("To sum up: the cache wins.", "Recap opener"),
        ("- In short, the proxy wins.", "Recap opener"),
        ("When it comes to remote work, there are several key factors to consider.",
         "Preview frame"),
        ("There are many things to keep in mind before you deploy.", "Preview frame"),
    ])
    def test_frames_flagged(self, analyze_module, sentence, label):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith(label) for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "Overall, latency fell 30% after the change.",
        "In short order the queue drained.",
        "There are three ways to install the tool.",
        "There are several ways to install the tool.",
        "The summary lists the steps in short form.",
    ])
    def test_ordinary_use_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(
            i.startswith(("Recap opener", "Preview frame")) for i in _issues_of(result)
        ), f"false positive on: {sentence!r}"


class TestHedges:
    """Hedge words within a sentence, paragraph hedges within a paragraph."""

    def test_every_listed_hedge_word_matched(self, profile_en):
        """references/structures.md and HEDGE_WORD_RE list the same hedges."""
        structures = (Path(__file__).parent.parent / "references" / "structures.md").read_text(
            encoding="utf-8"
        )
        line = structures.split("**Hedge words to watch:**", 1)[1].split("\n", 1)[0]
        listed = [w.strip().rstrip(".") for w in line.split(",") if w.strip()]
        assert len(listed) > 10, "the hedge list in structures.md was not found"
        missed = [w for w in listed if not profile_en.HEDGE_WORD_RE.fullmatch(w)]
        assert missed == []

    def test_contracted_hedge_counts(self, analyze_module):
        result = analyze_module.analyze_text("It's possible that the cache may fail.")
        assert any(i.startswith("Hedge stacking: 2") for i in _issues_of(result))

    @pytest.mark.parametrize("text", [
        "It's worth noting that remote teams vary. "
        "It's important to remember that culture matters.",
        "That said, the picture is mixed. Of course, this isn't the whole picture.",
        "- That said, the cache helps.\n- Of course, it costs memory.",
    ])
    def test_paragraph_hedge_stack_flagged(self, analyze_module, text):
        issues = [i for i in _issues_of(analyze_module.analyze_text(text))
                  if i.startswith("Paragraph hedge stack")]
        assert len(issues) == 1, f"expected one issue for: {text!r}, got {issues}"

    @pytest.mark.parametrize("text", [
        "That said, the cache helps.\n\nOf course, it costs memory.",
        "That said, the cache helps. It costs memory.",
        "The plan needed a change of course. Anyone that said otherwise was wrong.",
        "Retries are a matter of course here. The whole picture is in the dashboard.",
    ])
    def test_single_or_literal_not_flagged(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert not any(i.startswith("Paragraph hedge stack") for i in _issues_of(result)), (
            f"false positive on: {text!r}"
        )


class TestBuzzwordClusters:
    """Three different AI-list words in one paragraph."""

    @pytest.mark.parametrize("text", [
        "This will unlock new value and elevate your journey.",
        "Delve into the tapestry of this landscape.",
        "We leverage the cache. It is robust. The ecosystem grows.",
        "It is a game-changer that will elevate and unlock the team.",
    ])
    def test_cluster_flagged_once(self, analyze_module, text):
        issues = [i for i in _issues_of(analyze_module.analyze_text(text))
                  if i.startswith("Buzzword cluster")]
        assert len(issues) == 1, f"expected one issue for: {text!r}, got {issues}"

    @pytest.mark.parametrize("text", [
        "Rotate the API key. The key is stored in the vault. Each key expires.",
        "We leverage the cache.\n\nIt is robust.\n\nThe ecosystem grows.",
        "Unlock the mutex before you return.",
        "Map the customer journey before the workshop.",
    ])
    def test_repeats_and_spread_not_flagged(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert not any(i.startswith("Buzzword cluster") for i in _issues_of(result)), (
            f"false positive on: {text!r}"
        )


class TestInflatedVerbs:
    """Dramatic verbs where a plain one says the same."""

    @pytest.mark.parametrize("sentence,plain", [
        ("The post drew 100 votes.", '"got"'),
        ("She delivered a keynote at the summit.", '"gave"'),
        ("The two firms forged a strategic partnership last spring.", '"made"'),
        ("Apple unveiled the new laptop on Tuesday.", '"showed"'),
        ("The README serves as the entry point.", '"is"'),
        ("The proxy functions as a cache.", '"is"'),
        ("Signups skyrocketed after launch.", '"rose"'),
        ("The new cache supercharges the build.", '"speeds up"'),
    ])
    def test_inflated_verbs_flagged(self, analyze_module, sentence, plain):
        issues = [i for i in _issues_of(analyze_module.analyze_text(sentence))
                  if i.startswith("Inflated verb")]
        assert issues and plain in issues[0], f"not flagged: {sentence!r} -> {issues}"

    @pytest.mark.parametrize("sentence", [
        "The smith forged the blade by hand.",
        "The courier delivered the package.",
        "She drew a diagram of the flow.",
        "He drew 3 cards from the deck.",
        "The build serves static files.",
        "The dog stands at the door.",
    ])
    def test_ordinary_senses_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Inflated verb") for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )


TRIAD_TEXT = (
    "The platform is fast, reliable, and secure. "
    "It saves time, money, and effort. "
    "We tested it, fixed it, and shipped it."
)


class TestChatLeftovers:
    """Issue #3 item 6: sign-offs and knowledge-cutoff disclaimers."""

    @pytest.mark.parametrize("text", [
        "The fix is on main.\n\nI hope this helps! Let me know if you have any questions.",
        "The fix is on main. Would you like me to add tests?",
        "Feel free to reach out with more questions.",
    ])
    def test_sign_off_in_last_paragraph_flagged(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert any(i.startswith("Chatbot sign-off") for i in _issues_of(result)), text

    @pytest.mark.parametrize("text", [
        "Let me know if you need the logs from Monday.\n\nThe API returns JSON.",
        "Let me know if Tuesday works.",
    ])
    def test_request_mid_text_or_specific_not_flagged(self, analyze_module, text):
        result = analyze_module.analyze_text(text)
        assert not any(i.startswith("Chatbot sign-off") for i in _issues_of(result)), text

    @pytest.mark.parametrize("sentence", [
        "As of my last update, the API had three endpoints.",
        "Based on available information, the release ships in May.",
        "As an AI language model, I cannot browse the web.",
        "As an AI, I have no opinion on tabs.",
        "While specific details are limited, the firm grew fast.",
    ])
    def test_cutoff_disclaimer_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any(i.startswith("Cutoff disclaimer") for i in _issues_of(result)), sentence

    @pytest.mark.parametrize("sentence", [
        "As of the last update, the API had three endpoints.",
        "The training data lives in S3.",
        "The guide frames uniform rhythm as an AI tell.",
    ])
    def test_ordinary_use_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any(i.startswith("Cutoff disclaimer") for i in _issues_of(result)), sentence


GERMAN_TEXT = (
    "Es ist wichtig zu beachten, dass dieses robuste System nicht nur schnell, "
    "sondern auch zuverlässig ist. Die Lösung bietet eine nahtlose Integration "
    "in bestehende Abläufe und stärkt die Zusammenarbeit im Team. Darüber hinaus "
    "spielt sie eine zentrale Rolle für die digitale Transformation."
)


class TestLanguageOption:
    """The language option picks the profile that checks the text."""

    def test_result_names_the_language(self, analyze_module):
        result = analyze_module.analyze_text("The cache fills on the first request.")
        assert result["language"] == "en"

    def test_empty_text_names_the_language(self, analyze_module):
        assert analyze_module.analyze_text("   ")["language"] == "en"

    def test_language_without_profile_is_rejected(self, analyze_module):
        with pytest.raises(ValueError, match="'fr'"):
            analyze_module.analyze_text("Le cache se remplit.", language="fr")

    def test_explicit_english_matches_auto(self, analyze_module):
        text = "Studies show that the robust cache fills on the first request."
        assert analyze_module.analyze_text(text, language="en") == analyze_module.analyze_text(text)

    def test_cli_takes_the_language(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json", "--lang", "en"],
            input="The cache fills on the first request.", capture_output=True, text=True, timeout=120,
        )
        assert proc.returncode == 0, proc.stderr
        assert json.loads(proc.stdout)["language"] == "en"

    def test_cli_reads_a_utf8_file(self, tmp_path):
        """--file reads UTF-8 on every platform, not the Windows code page."""
        path = tmp_path / "note.md"
        path.write_text("The cache — it fills on “first” use.\n", encoding="utf-8")
        # PYTHONUTF8=0 gives the locale default of Python 3.14 and older,
        # which the script still supports. Python 3.15 defaults to UTF-8.
        env = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
        env["PYTHONUTF8"] = "0"
        proc = subprocess.run(
            [sys.executable, TOOL, "--json", "--file", str(path)],
            capture_output=True, text=True, encoding="utf-8", timeout=120, env=env,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        assert json.loads(proc.stdout)["em_dash_count"] == 1

    def test_cli_rejects_a_language_without_profile(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json", "--lang", "fr"],
            input="Le cache se remplit.", capture_output=True, text=True, timeout=120,
        )
        assert proc.returncode == 2
        assert "fr" in proc.stderr


FRENCH_TEXT = (
    "Le système vérifie chaque demande avant de la transmettre au serveur. Si la "
    "vérification échoue, il renvoie une erreur et enregistre la cause dans le journal. "
    "Les administrateurs peuvent ensuite consulter ce journal pour corriger la configuration."
)


class TestGermanDetection:
    """auto picks the German profile for German prose, and English for the rest."""

    def test_german_text_is_german(self, analyze_module):
        assert analyze_module.analyze_text(GERMAN_TEXT)["language"] == "de"

    def test_short_german_text_is_german(self, analyze_module):
        result = analyze_module.analyze_text("Die Lösung ist schnell und zuverlässig.")
        assert result["language"] == "de"

    def test_german_prose_with_english_terms_is_german(self, analyze_module):
        text = (
            "Der Build läuft auf dem Runner und pusht das Image in die Registry. "
            "Danach startet `docker compose up -d` die Services, und der Health Check "
            "meldet, ob die API antwortet."
        )
        assert analyze_module.analyze_text(text)["language"] == "de"

    def test_english_prose_quoting_german_is_english(self, analyze_module):
        text = (
            "The customer wrote \"Die Rechnung ist falsch\" in the ticket, and the "
            "support team forwarded it to us on Monday because the totals did not match."
        )
        assert analyze_module.analyze_text(text)["language"] == "en"

    def test_english_prose_quoting_german_in_reversed_guillemets_is_english(self, analyze_module):
        text = (
            "The customer wrote »Die Rechnung ist falsch und die Mahnung kam zu früh« in the ticket, "
            "and support forwarded it on Monday."
        )
        assert analyze_module.analyze_text(text)["language"] == "en"

    def test_other_language_falls_back_to_english_with_warning(self, analyze_module):
        result = analyze_module.analyze_text(FRENCH_TEXT)
        assert result["language"] == "en"
        assert "does not look like English" in result["language_warning"]

    def test_explicit_german_matches_auto(self, analyze_module):
        assert analyze_module.analyze_text(GERMAN_TEXT, language="de") == analyze_module.analyze_text(GERMAN_TEXT)

    def test_empty_text_with_german(self, analyze_module):
        assert analyze_module.analyze_text("  ", language="de")["language"] == "de"

    def test_german_words_keep_umlauts(self, analyze_module):
        result = analyze_module.analyze_text("Die Größe der Lösung ändert sich nie.", language="de")
        assert result["word_count"] == 7

    def test_cli_takes_german(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json", "--lang", "de"],
            input=GERMAN_TEXT, capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        assert json.loads(proc.stdout)["language"] == "de"

    @pytest.mark.parametrize("flag", [[], ["--findings"]])
    def test_cli_prints_german_reports(self, flag):
        proc = subprocess.run(
            [sys.executable, TOOL, "--lang", "de", *flag],
            input=GERMAN_TEXT, capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        assert "does not look like English" not in proc.stdout


def _german_issues(analyze_module, text, variant="ch"):
    result = analyze_module.analyze_text(text, language="de", variant=variant)
    return [issue for finding in result["findings"] for issue in finding["issues"]]


class TestVariant:
    """German text follows the Swiss standard (ch) unless the variant is de."""

    def test_german_defaults_to_swiss(self, analyze_module):
        assert analyze_module.analyze_text(GERMAN_TEXT)["variant"] == "ch"

    def test_variant_for_germany(self, analyze_module):
        assert analyze_module.analyze_text(GERMAN_TEXT, variant="de")["variant"] == "de"

    def test_english_has_no_variant(self, analyze_module):
        assert analyze_module.analyze_text("The cache fills on the first request.")["variant"] is None

    def test_unknown_variant_is_rejected(self, analyze_module):
        with pytest.raises(ValueError, match="'at'"):
            analyze_module.analyze_text(GERMAN_TEXT, variant="at")

    def test_cli_takes_the_variant(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json", "--variant", "de"],
            input="Die Straße ist gesperrt, und der Umweg dauert eine Stunde.",
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        data = json.loads(proc.stdout)
        assert data["variant"] == "de"
        assert data["findings"] == []


class TestGermanSentences:
    """German ordinals and abbreviations end with a point but not the sentence."""

    @pytest.mark.parametrize("text", [
        "Das Treffen findet am 3. Mai statt, und alle sind eingeladen.",
        "Die Stadt entstand im 19. Jahrhundert am Fluss.",
        "Wir brauchen z. B. einen Cache vor der Datenbank.",
        "Wir brauchen z.B. einen Cache vor der Datenbank.",
        "Das Abo kostet Fr. 20 pro Monat und Benutzer.",
        "Siehe Nr. 5 im Anhang, dort steht die Liste.",
        "Laut Art. 5 Abs. 2 gilt die Frist von dreissig Tagen.",
        "Der Umbau dauert ca. drei Wochen.",
        "Die Firma hat rund 2 Mio. Franken investiert.",
    ])
    def test_one_sentence(self, analyze_module, text):
        assert analyze_module.analyze_text(text, language="de")["sentence_count"] == 1

    @pytest.mark.parametrize("text", [
        "Der Server startete neu. Die Daten blieben erhalten.",
        "Wir zählten 2022 genau 145. Im Jahr darauf waren es mehr.",
        "Der Import ist fertig! Morgen folgt der Export.",
        "Wir zählten 12. Danach kam niemand mehr.",
        "Er wählte Variante B. Danach lief alles.",
    ])
    def test_two_sentences(self, analyze_module, text):
        assert analyze_module.analyze_text(text, language="de")["sentence_count"] == 2


class TestGermanRequirementLines:
    """A requirement in the template "Das System muss ..." gets no findings."""

    @pytest.mark.parametrize("text", [
        "Das System muss die Straße sperren, wenn der Monat abgeschlossen ist.",
        "Wenn der Monat abgeschlossen ist, soll die Anwendung den Export der Straße sperren.",
        "- Der Dienst darf keine Straße speichern.",
    ])
    def test_requirement_without_findings(self, analyze_module, text):
        assert _german_issues(analyze_module, text) == []

    def test_requirement_with_other_system_nouns(self, analyze_module):
        assert _german_issues(analyze_module, "Der Server muss die Straße sperren, wenn der Monat endet.") == []

    def test_must_later_in_a_prose_block_keeps_findings(self, analyze_module):
        text = "Der Bericht ist fertig. Die Anwendung muss danach neu starten, weil die Straße gesperrt ist."
        assert _german_issues(analyze_module, text) == ['Eszett: "Straße": in der Schweiz "Strasse" schreiben']

    def test_person_who_must_keeps_findings(self, analyze_module):
        issues = _german_issues(analyze_module, "Der Benutzer muss die Straße kennen.")
        assert issues == ['Eszett: "Straße": in der Schweiz "Strasse" schreiben']

    def test_english_shall_is_not_a_german_requirement(self, analyze_module):
        issues = _german_issues(analyze_module, "Die Straße shall bleiben.")
        assert issues == ['Eszett: "Straße": in der Schweiz "Strasse" schreiben']


class TestGermanMetrics:
    """German readability after Amstad and the Wiener Sachtextformel, as metrics."""

    EASY = "Der Server lief. Dann fiel er aus. Wir haben ihn neu gestartet. Jetzt läuft er wieder."
    HARD = (
        "Die Inbetriebnahme der hochverfügbaren Infrastrukturkomponenten erfordert eine "
        "umfassende Berücksichtigung sicherheitsrelevanter Konfigurationsparameter, "
        "insbesondere hinsichtlich der Authentifizierungsmechanismen und Verschlüsselungsverfahren."
    )

    def test_easy_text_reads_easier(self, analyze_module):
        easy = analyze_module.analyze_text(self.EASY, language="de")
        hard = analyze_module.analyze_text(self.HARD, language="de")
        assert easy["flesch_amstad"] > hard["flesch_amstad"]
        assert easy["wiener_sachtextformel"] < hard["wiener_sachtextformel"]

    def test_german_stopword_share(self, analyze_module):
        assert analyze_module.analyze_text(GERMAN_TEXT, language="de")["german_stopword_share"] > 0.2

    def test_empty_text_has_the_german_metrics(self, analyze_module):
        result = analyze_module.analyze_text("", language="de")
        assert result["flesch_amstad"] == 0
        assert result["wiener_sachtextformel"] == 0
        assert result["german_stopword_share"] == 0

    def test_english_readability_stays_english(self, analyze_module):
        text = "The cache fills on the first request and stays warm for an hour."
        before = analyze_module.analyze_text(text)["flesch_kincaid_grade"]
        analyze_module.analyze_text(self.HARD, language="de")
        assert analyze_module.analyze_text(text)["flesch_kincaid_grade"] == before

    def test_human_output_shows_german_readability(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--lang", "de"],
            input=self.EASY, capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        assert "Flesch (Amstad):" in proc.stdout
        assert "Wiener Sachtextformel:" in proc.stdout


def _tells(analyze_module, text, variant="ch"):
    return analyze_module.analyze_text(text, language="de", variant=variant)["german_lookups"]


class TestGermanTells:
    """German word lookups count per check. Each needs calibration before it adds findings."""

    @pytest.mark.parametrize("label,text", [
        ("Bedeutung aufgebläht", "Das Modul spielt eine zentrale Rolle im Abrechnungsprozess."),
        ("Bedeutung aufgebläht", "Der Release markiert einen Wendepunkt für das Team."),
        ("Relevanz angekündigt", "Das ist wichtig, weil die Daten sonst verloren gehen."),
        ("Relevanz angekündigt", "Die Lösung ist mehr als nur ein Werkzeug für die Buchhaltung."),
        ("Werbesprache", "Das Dorf liegt eingebettet in eine Hügellandschaft."),
        ("Werbesprache", "Vom Pass aus ist die Aussicht atemberaubend."),
        ("Werbesprache", "Im Herzen der Altstadt steht das Rathaus."),
        ("Helferton", "Die Funktion hilft Ihnen dabei, Rechnungen schneller zu prüfen."),
        ("Selbstkommentar", "Es ist wichtig zu beachten, dass der Import nachts läuft."),
        ("Selbstkommentar", "Erwähnenswert ist auch die neue Exportfunktion."),
        ("Schlussformel", "Zusammenfassend lässt sich sagen, dass das Projekt gelang."),
        ("Schlussformel", "Insgesamt zeigt sich, dass die Umstellung funktioniert."),
        ("Absicherungsformel", "Basierend auf verfügbaren Informationen dürfte der Server ausgefallen sein."),
        ("Absicherungsformel", "Die Firma ist nicht zu verwechseln mit der gleichnamigen Bank."),
        ("Chatbot-Floskel", "Gerne! Hier ist die Zusammenfassung der Sitzung."),
        ("Chatbot-Floskel", "Ich hoffe, das hilft dir bei der Planung."),
        ("Kontrastreflex", "Das System ist nicht nur schnell, sondern auch zuverlässig."),
        ("Konnektor am Satzanfang", "Darüber hinaus prüft der Job die Zahlen."),
        ("Konnektor am Satzanfang", "Des Weiteren läuft der Export jede Nacht."),
        ("Kopula umgangen", "Die Tabelle dient als Grundlage für den Bericht."),
        ("Kopula umgangen", "Der Gateway fungiert als Eingang für alle Anfragen."),
        ("Kopula umgangen", "Die Migration stellt eine grosse Herausforderung dar."),
        ("Debattenrahmung", "Der Entscheid löste eine breite Debatte aus."),
        ("Online-Präsenz", "Die Firma unterhält eine aktive Präsenz in sozialen Medien."),
        ("Bekanntheit behauptet", "Die Firma wurde in nationalen Medien besprochen."),
        ("Debattenrahmung", "Der Entscheid prägte die Diskussion über den Datenschutz."),
        ("Bedeutung aufgebläht", "Das Projekt ist Teil eines grösseren Wandels."),
        ("Kopula umgangen", "Das Modul verfügt über einen Export."),
    ])
    def test_tell_counted(self, analyze_module, label, text):
        assert _tells(analyze_module, text).get(label) == 1

    @pytest.mark.parametrize("text", [
        "Der Server startete neu und die Daten blieben erhalten.",
        "Die Rolle des Administrators hat Schreibrechte auf alle Tabellen.",
        "Das Team spielte am Freitag Fussball.",
        "Der Kunde wünscht nicht nur eine Offerte.",
        "Wir prüfen darüber hinaus nichts.",
        "Zusätzlich zur Miete fallen Nebenkosten an.",
        "Die Firma dient ihren Kunden seit 1990.",
        "Das Diagramm stellt die Abläufe dar, die wir messen.",
        "Insgesamt kostet das Projekt 40'000 Franken.",
        "Gerne schicken wir Ihnen die Offerte bis Freitag.",
    ])
    def test_plain_sentence_not_counted(self, analyze_module, text):
        assert _tells(analyze_module, text) == {}

    def test_tells_in_code_and_quotes_not_counted(self, analyze_module):
        text = 'Der Kunde schrieb "spielt eine zentrale Rolle" und wir setzten `Darüber hinaus` als Wert.'
        assert _tells(analyze_module, text) == {}

    def test_empty_text_has_no_tells(self, analyze_module):
        assert analyze_module.analyze_text("", language="de")["german_lookups"] == {}


class TestSwissLookups:
    """ch: Swiss word rules. Lookups, so they need calibration before they add findings."""

    @pytest.mark.parametrize("label,text", [
        ("Salär", "Die Salärdaten liegen im Ordner der Buchhaltung."),
        ("Salär", "Das Salär wird am 25. ausbezahlt."),
        ("etwa als Beispiel", "Wir bauen einen Endpoint, etwa für den Export der Rechnungen."),
        ("etwa als Beispiel", "Einige Felder, wie etwa das Datum, fehlen im Export."),
        ("Wort aus Deutschland", "Der Hausmeister öffnet den Raum um acht Uhr."),
        ("Wort aus Deutschland", "Sie ist bis Montag im Urlaub."),
        ("Wort aus Deutschland", "Wir müssen den Bereitschaftsdienst neu planen."),
    ])
    def test_lookup_counted(self, analyze_module, label, text):
        assert _tells(analyze_module, text).get(label) == 1

    @pytest.mark.parametrize("text", [
        "Der Lohn wird am 25. ausbezahlt.",
        "Die Migration dauert etwa drei Wochen.",
        "Etwa die Hälfte der Kunden nutzt den Export.",
        "Das kostet etwa 20 Franken pro Monat.",
        "Sie ist bis Montag in den Ferien.",
        "Die Tabelle `salaer_daten` bleibt, wie sie ist.",
    ])
    def test_swiss_sentence_not_counted(self, analyze_module, text):
        tells = _tells(analyze_module, text)
        assert not {k for k in tells if k in ("Salär", "etwa als Beispiel", "Wort aus Deutschland")}

    def test_germany_has_no_swiss_lookups(self, analyze_module):
        tells = _tells(analyze_module, "Das Salär ist hoch, und sie ist im Urlaub.", variant="de")
        assert "Salär" not in tells and "Wort aus Deutschland" not in tells

    def test_message_names_the_swiss_word(self, analyze_module):
        result = analyze_module.analyze_text("Sie ist bis Montag im Urlaub.", language="de")
        assert result["german_lookup_examples"]["Wort aus Deutschland"] == [
            'Wort aus Deutschland: "Urlaub": in der Schweiz "Ferien"'
        ]


class TestUncalibratedGermanTells:
    """Tells under the calibration bar count in german_lookups but add no finding."""

    @pytest.mark.parametrize("text", [
        "Das System ist nicht nur schnell, sondern auch zuverlässig.",
        "Die Tabelle dient als Grundlage für den Bericht.",
        "Das Modul spielt eine zentrale Rolle im Abrechnungsprozess.",
        "Das Salär wird am 25. ausbezahlt.",
    ])
    def test_uncalibrated_check_is_only_counted(self, analyze_module, text):
        assert _german_issues(analyze_module, text) == []
        assert _tells(analyze_module, text)


class TestGermanConnectorOpener:
    """Calibrated: 188 of 199 corpus matches real."""

    def test_connector_is_a_finding(self, analyze_module):
        assert _german_issues(analyze_module, "Darüber hinaus prüft der Job die Zahlen.") == [
            'Konnektor am Satzanfang: "Darüber hinaus": streichen oder den Zusammenhang nennen'
        ]

    def test_preposition_zusaetzlich_zu_is_not_a_connector(self, analyze_module):
        """Real false positive from the calibration corpus."""
        assert _german_issues(analyze_module, "Zusätzlich zur Miete fallen Nebenkosten an.") == []


class TestSwissEtwaExample:
    """Calibrated: 35 of 36 corpus matches real."""

    def test_etwa_before_example_is_a_finding(self, analyze_module):
        assert _german_issues(analyze_module, "Wir bauen einen Endpoint, etwa für den Export der Rechnungen.") == [
            'etwa als Beispiel: "etwa": "z.B." schreiben'
        ]


class TestSwissGermanyWords:
    """Calibrated: 88 of 105 corpus matches real. The misses were names and German legal terms."""

    def test_germany_word_is_a_finding(self, analyze_module):
        assert _german_issues(analyze_module, "Sie ist bis Montag im Urlaub.") == [
            'Wort aus Deutschland: "Urlaub": in der Schweiz "Ferien"'
        ]

    def test_only_for_ch(self, analyze_module):
        assert _german_issues(analyze_module, "Sie ist bis Montag im Urlaub.", variant="de") == []

    def test_two_swiss_forms(self, analyze_module):
        assert _german_issues(analyze_module, "Wir liefern binnen vier Wochen.") == [
            'Wort aus Deutschland: "binnen": in der Schweiz "innert" oder "innerhalb"'
        ]

    @pytest.mark.parametrize("text", [
        "Er arbeitete am Rudolf-Virchow-Krankenhaus in Berlin.",
        "Die Deutsche Krankenhausgesellschaft vertritt die Träger.",
        "Der Gehalt an Zucker ist zu hoch.",
    ])
    def test_names_and_other_meanings_not_flagged(self, analyze_module, text):
        """Real false positives from the calibration corpus, and "Gehalt" as content."""
        assert not [i for i in _german_issues(analyze_module, text) if i.startswith("Wort aus Deutschland")]


def _examples(analyze_module, text, label, variant="ch"):
    result = analyze_module.analyze_text(text, language="de", variant=variant)
    return result["german_lookup_examples"].get(label, [])


class TestGermanVerbBracket:
    """Satzklammer: words between the finite auxiliary and the verb at the clause end."""

    LONG = ("Wir haben die Konfiguration der Schnittstelle zum Lohnsystem nach den Rückmeldungen "
            "aus dem Test mit den drei Pilotkunden im Oktober angepasst.")

    def test_long_bracket_counted(self, analyze_module):
        assert _examples(analyze_module, self.LONG, "Satzklammer") == [
            'Satzklammer: "haben … angepasst": 18 Wörter in der Klammer, umstellen oder teilen'
        ]

    @pytest.mark.parametrize("text", [
        "Nach dem Test haben wir die Schnittstelle angepasst.",
        "Wir prüfen es, weil wir die Konfiguration der Schnittstelle zum Lohnsystem nach den "
        "Rückmeldungen aus dem Test mit den drei Pilotkunden im Oktober angepasst haben.",
        "Der Kunde hat gestern angerufen.",
    ])
    def test_short_or_verb_final_not_counted(self, analyze_module, text):
        assert "Satzklammer" not in _tells(analyze_module, text)

    def test_calibrated_from_twelve_words(self, analyze_module):
        """Calibrated: 22 of 32 brackets of 12 words or more were real, none under 10."""
        twelve = "Wir haben die Schnittstelle zum Lohnsystem nach dem Test mit den drei neuen Pilotkunden angepasst."
        eleven = "Wir haben die Schnittstelle zum Lohnsystem nach dem Test mit den drei Pilotkunden angepasst."
        assert _german_issues(analyze_module, twelve) == [
            'Satzklammer: "haben … angepasst": 12 Wörter in der Klammer, umstellen oder teilen'
        ]
        assert _german_issues(analyze_module, eleven) == []


class TestGermanGenitiveChain:
    """Genitivkette: two or more genitive attributes in a row."""

    def test_chain_counted(self, analyze_module):
        text = "Die Prüfung der Einhaltung der Vorgaben des Datenschutzes dauert lange."
        assert _examples(analyze_module, text, "Genitivkette") == [
            'Genitivkette: "Prüfung der Einhaltung der Vorgaben des Datenschutzes": auflösen'
        ]

    @pytest.mark.parametrize("text", [
        "Die Liste der Kunden ist lang.",
        "Der Lohn des Monats und die Spesen der Reise sind bezahlt.",
    ])
    def test_single_genitive_not_counted(self, analyze_module, text):
        assert "Genitivkette" not in _tells(analyze_module, text)


class TestGermanLongCompound:
    """Langes Kompositum: a noun with many letters, or three hyphenated parts."""

    @pytest.mark.parametrize("text,message", [
        ("Das Mandantenkonfigurationsänderungsprotokoll ist voll.",
         'Langes Kompositum: "Mandantenkonfigurationsänderungsprotokoll": 41 Buchstaben, auflösen'),
        ("Wir drucken die Offene-Rechnungen-Kundenliste aus.",
         'Langes Kompositum: "Offene-Rechnungen-Kundenliste": 27 Buchstaben, auflösen'),
        ("Der Fach-Arzt-Termin ist morgen.", 'Langes Kompositum: "Fach-Arzt-Termin": 3 Teile, auflösen'),
    ])
    def test_long_compound_counted(self, analyze_module, text, message):
        assert _examples(analyze_module, text, "Langes Kompositum") == [message]

    @pytest.mark.parametrize("text", [
        "Die Lohnabrechnung ist fertig.",
        "Die E-Mail-Adresse fehlt im Formular.",
        "Die SAP-HR-Schnittstelle läuft.",
    ])
    def test_short_or_known_compound_not_counted(self, analyze_module, text):
        assert "Langes Kompositum" not in _tells(analyze_module, text)


class TestGermanSupportVerbs:
    """Funktionsverbgefüge: a pale verb and a noun that carries the action."""

    @pytest.mark.parametrize("text,phrases", [
        ("Wir müssen eine Entscheidung treffen und das Verfahren kommt zur Anwendung.",
         ["Entscheidung treffen", "zur Anwendung kommen"]),
        ("Wir führen die Prüfung der Unterlagen morgen durch.", ["Prüfung durchführen"]),
        ("Das Team zieht eine Verschiebung in Erwägung.", ["in Erwägung ziehen"]),
    ])
    def test_support_verb_counted(self, analyze_module, text, phrases):
        assert _examples(analyze_module, text, "Funktionsverbgefüge") == [
            f'Funktionsverbgefüge: "{phrase}": das Verb nehmen' for phrase in phrases
        ]

    @pytest.mark.parametrize("text", [
        "Wir treffen uns am Freitag.",
        "Die Anwendung kommt morgen.",
        "Wir führen den Hund durch den Park.",
    ])
    def test_plain_verbs_not_counted(self, analyze_module, text):
        assert "Funktionsverbgefüge" not in _tells(analyze_module, text)

    @pytest.mark.parametrize("text", [
        "Wir stellen die Daten ab Montag zur Verfügung.",
        "Die Firma nimmt das neue Rechenzentrum im März in Betrieb.",
        "Der Kanton trifft Massnahmen gegen die Trockenheit.",
    ])
    def test_fixed_terms_not_counted(self, analyze_module, text):
        """Real false positives from the calibration corpus: fixed terms with no plainer verb."""
        assert "Funktionsverbgefüge" not in _tells(analyze_module, text)

    def test_calibrated_is_a_finding(self, analyze_module):
        """Calibrated: 59 of 71 matches real, once the fixed terms above stay out."""
        assert _german_issues(analyze_module, "Die Auszahlung erfolgt am Monatsende.") == [
            'Funktionsverbgefüge: "Auszahlung erfolgen": das Verb nehmen'
        ]


class TestGermanNounStyle:
    """Nominalstil: a sentence with several nouns on -ung, -heit, -keit or -tion."""

    def test_noun_style_counted(self, analyze_module):
        text = "Nach Durchführung der Prüfung erfolgt die Sicherstellung der Verfügbarkeit."
        assert _examples(analyze_module, text, "Nominalstil") == [
            'Nominalstil: "Durchführung, Prüfung, Sicherstellung, Verfügbarkeit": Verben nehmen'
        ]

    def test_few_nominalizations_not_counted(self, analyze_module):
        text = "Nachdem wir die Unterlagen geprüft haben, schicken wir die Rechnung."
        assert "Nominalstil" not in _tells(analyze_module, text)


class TestSwissCommaBeforeUnd:
    """ch house rule: no comma before und or oder between main clauses, items or equal clauses."""

    @pytest.mark.parametrize("text,conjunction", [
        ("Der Server startet neu, und die Daten bleiben erhalten.", "und"),
        ("Backend, Frontend, und Datenbank laufen.", "und"),
        ("Wir prüfen, weil der Build läuft, und weil die Tests grün sind.", "und"),
        ("Wir verschieben den Release, oder wir lassen das Feature weg.", "oder"),
    ])
    def test_comma_counted(self, analyze_module, text, conjunction):
        assert _examples(analyze_module, text, "Komma vor und") == [
            f'Komma vor und: ", {conjunction}": Komma streichen'
        ]

    @pytest.mark.parametrize("text", [
        "Er sagt, dass der Test grün ist, und schliesst das Ticket.",
        "Er versuchte, das Problem zu lösen, und ging dann nach Hause.",
        "Der Server, der gestern abstürzte, und die Datenbank laufen wieder.",
        "Wir ändern das Format, und zwar sofort.",
        "Der Server startet neu und die Daten bleiben erhalten.",
        "Der Server startet neu, und",
    ])
    def test_needed_or_missing_comma_not_counted(self, analyze_module, text):
        assert "Komma vor und" not in _tells(analyze_module, text)

    @pytest.mark.parametrize("text", [
        "Sie gründete einen Verein, dem vier Firmen angehörten, und leitete ihn zehn Jahre.",
        "Wir schicken die Datei per Mail, zum Beispiel an das Sekretariat, oder per Post.",
        "Wir warten, weil der Kunde verlangt, dass alle Daten stimmen, und weil der Test noch läuft.",
        "Die Bank wird Sie nie bitten, Ihr Passwort zu nennen, oder Ihnen einen Link schicken.",
        "Kein Plan, und sei er noch so klug, übersteht den ersten Tag.",
        "Das Team nutzt mehrere Werkzeuge, darunter ein Skript für die Tests, und arbeitet damit schneller.",
    ])
    def test_comma_closing_clause_or_insertion_not_counted(self, analyze_module, text):
        """Shapes of real false positives from the calibration corpus."""
        assert "Komma vor und" not in _tells(analyze_module, text)

    def test_germany_keeps_the_comma(self, analyze_module):
        text = "Der Server startet neu, und die Daten bleiben erhalten."
        assert "Komma vor und" not in _tells(analyze_module, text, variant="de")

    def test_calibrated_is_a_finding(self, analyze_module):
        """Calibrated: 98 of 108 corpus matches real."""
        assert _german_issues(analyze_module, "Der Server startet neu, und die Daten bleiben erhalten.") == [
            'Komma vor und: ", und": Komma streichen'
        ]

    def test_cli_prints_the_finding(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--lang", "de", "--findings"],
            input="Der Server startet neu, und die Daten bleiben erhalten.\n",
            capture_output=True, text=True, encoding="utf-8", timeout=120,
        )
        assert proc.returncode == 0, proc.stderr[-400:]
        assert 'Komma vor und: ", und": Komma streichen' in proc.stdout


class TestGermanInterpretationTail:
    """Angehängte Deutung: a tail that interprets the sentence, like English ", highlighting ..."."""

    @pytest.mark.parametrize("text", [
        "Der Server lief ein Jahr ohne Ausfall, was die Qualität des Teams unterstreicht.",
        "Die Firma baute ein zweites Werk, wodurch ihre Stellung im Markt gestärkt wurde.",
        "Der Umsatz stieg um 20 Prozent, was zeigt, dass die Strategie aufgeht.",
    ])
    def test_tail_counted(self, analyze_module, text):
        assert _tells(analyze_module, text).get("Angehängte Deutung") == 1

    @pytest.mark.parametrize("text", [
        "Er fragte, was das Diagramm zeigt.",
        "Wir senken die Preise, wodurch der Umsatz sinkt.",
    ])
    def test_plain_clause_not_counted(self, analyze_module, text):
        assert "Angehängte Deutung" not in _tells(analyze_module, text)


class TestGermanLongSentence:
    """Langer Satz: more words than the German threshold."""

    LONG = ("Der Kunde hat am Montag angerufen, weil die Rechnung für den Oktober zwei Positionen "
            "enthält, die er nicht bestellt hat, und er möchte, dass wir sie bis Ende der Woche korrigieren.")

    def test_long_sentence_counted(self, analyze_module):
        assert _examples(analyze_module, self.LONG, "Langer Satz") == [
            "Langer Satz (31 Wörter): beim zweiten Verb neu anfangen"
        ]

    def test_calibrated_from_28_words(self, analyze_module):
        """Calibrated: 25 of 37 sentences of 28 words or more were real, none from 20 to 27."""
        assert "Langer Satz (31 Wörter): beim zweiten Verb neu anfangen" in _german_issues(analyze_module, self.LONG)
        words = " ".join(["Wort"] * 26)
        assert "Langer Satz" not in _tells(analyze_module, f"Der {words}.")  # 27 words
        assert "Langer Satz" in _tells(analyze_module, f"Der {words} Wort.")  # 28 words

    def test_short_sentence_and_heading_not_counted(self, analyze_module):
        heading = "# " + self.LONG.rstrip(".")
        assert "Langer Satz" not in _tells(analyze_module, "Der Kunde hat am Montag angerufen.")
        assert "Langer Satz" not in _tells(analyze_module, heading)


class TestGermanPlaceholders:
    """Placeholders match exact strings, so they add findings without calibration."""

    @pytest.mark.parametrize("text", [
        "Bitte bis [Datum einfügen] antworten.",
        "Der Vertrag gilt ab TT.MM.JJJJ für alle Kunden.",
    ])
    def test_placeholder_is_a_finding(self, analyze_module, text):
        assert [i for i in _german_issues(analyze_module, text) if i.startswith("Platzhalter:")]


class TestGermanChatArtifacts:
    """Chatbot debris matches exact strings, so it adds findings without calibration."""

    def test_debris_is_a_finding(self, analyze_module):
        text = "Quelle: https://example.org/a?utm_source=chatgpt.com steht unten."
        assert [i for i in _german_issues(analyze_module, text) if i.startswith("Chatbot-Artefakt:")]


class TestSwissMoney:
    """ch: Franken and Rappen are separated by a point (CHF 12.50)."""

    @pytest.mark.parametrize("text,amount,swiss", [
        ("Das Abo kostet CHF 12,50 pro Monat.", "CHF 12,50", "CHF 12.50"),
        ("Das Abo kostet 12,50 Franken pro Monat.", "12,50 Franken", "12.50 Franken"),
        ("Der Umbau kostet Fr. 1'250,80 insgesamt.", "Fr. 1'250,80", "Fr. 1'250.80"),
    ])
    def test_comma_in_amount_flagged(self, analyze_module, text, amount, swiss):
        assert _german_issues(analyze_module, text) == [
            f'Geldbetrag: "{amount}": in der Schweiz "{swiss}" schreiben'
        ]

    @pytest.mark.parametrize("text", [
        "Das Abo kostet CHF 12.50 pro Monat.",
        "Die Quote stieg auf 3,5 Prozent.",
        "Das Abo kostet 12 Franken pro Monat.",
    ])
    def test_swiss_amounts_and_other_numbers_not_flagged(self, analyze_module, text):
        assert not [i for i in _german_issues(analyze_module, text) if i.startswith("Geldbetrag")]

    def test_germany_keeps_the_comma(self, analyze_module):
        assert _german_issues(analyze_module, "Das Abo kostet 12,50 Euro.", variant="de") == []


REPO = Path(__file__).parent.parent
GERMAN_SKILL_FILES = [REPO / "skills" / "stop-slop-de" / "SKILL.md"] + sorted(
    p for p in (REPO / "references" / "de").glob("*.md") if p.name != "helvetismen.md"
)


def _prose_only(markdown: str) -> str:
    """Markdown without code blocks and inline code, where examples of wrong spelling may stand."""
    markdown = re.sub(r"```.*?```", " ", markdown, flags=re.S)
    return re.sub(r"`[^`\n]*`", " ", markdown)


class TestGermanSkillSpelling:
    """The German skill files follow their own ch rules outside code."""

    def test_skill_files_exist(self):
        names = {p.name for p in GERMAN_SKILL_FILES}
        assert {"SKILL.md", "phrasen.md", "strukturen.md", "pruefung.md", "beispiele.md"} <= names

    @pytest.mark.parametrize("path", GERMAN_SKILL_FILES, ids=lambda p: p.name)
    def test_no_eszett_or_typographic_quotes(self, path):
        prose = _prose_only(path.read_text(encoding="utf-8"))
        assert "ß" not in prose
        assert not re.search("[„“”«»‹›]", prose)


def _findings_table() -> dict[str, str]:
    """Label to its "Art" cell, from the table under "Befunde des Slopometers" in phrasen.md.
    A row may name several labels, separated by commas."""
    text = (REPO / "references" / "de" / "phrasen.md").read_text(encoding="utf-8")
    section = text.split("\n## Befunde des Slopometers\n", 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] == "Befund" or set(cells[0]) <= {"-"}:
            continue
        for label in cells[0].split(", "):
            rows[label] = cells[1]
    return rows


def _table_kind(check) -> str:
    """The "Art" cell that the catalog shows for a check in the registry."""
    ch = ", nur `ch`" if check.ch_only else ""
    if check.kind == "document":
        return "Dokumentprüfung"
    if check.kind == "visual":
        return "Darstellung"
    if check.kind == "exact":
        return "exakt" + ch
    calibration = check.calibration
    if calibration is None:
        return "Kennzahl"
    threshold = f"{calibration.threshold} " if calibration.threshold else ""
    rate = f"{threshold}{calibration.real} von {calibration.labeled}{ch}"
    return f"kalibriert, {rate}" if check.reports else f"Kennzahl, {rate}"


def _mermaid(label: str, nodes: int = 2) -> str:
    """A flowchart whose first node has this label, with this many nodes."""
    edges = "".join(f"  N{i} --> N{i + 1}\n" for i in range(1, nodes - 1))
    return f"```mermaid\nflowchart TD\n  N0[{label}] --> N1\n{edges}```\n"


class TestGermanVisuals:
    """German text gets the visual findings in German, counts label words with umlauts as one word
    each, and has no check for steps in prose, whose sequence words are English."""

    def test_long_label_in_german(self, analyze_module):
        result = analyze_module.analyze_text(_mermaid("Daten der Kunden aus dem alten System holen und dann pruefen"), language="de")
        assert [v["issue"] for v in result["visual_findings"]] == [
            "Lange Beschriftung (mehr als 7 Wörter): auf 5 Wörter kürzen, den Rest in den Text schreiben"
        ]

    def test_same_label_in_english_text_stays_english(self, analyze_module):
        result = analyze_module.analyze_text(_mermaid("Daten der Kunden aus dem alten System holen und dann pruefen"), language="en")
        assert [v["issue"] for v in result["visual_findings"]] == ["Mermaid label has more than 7 words"]

    def test_umlauts_do_not_split_label_words(self, analyze_module):
        """Six words: the English tokenizer read "Größe" as "gr" and "e"."""
        result = analyze_module.analyze_text(_mermaid("Größe über Länge prüfen und ändern"), language="de")
        assert result["visual_findings"] == []

    def test_large_diagram_in_german(self, analyze_module):
        result = analyze_module.analyze_text(_mermaid("Start", nodes=14), language="de")
        assert [v["issue"] for v in result["visual_findings"]] == [
            "Grosses Diagramm (14 Knoten): nur die Knoten behalten, die der Leser braucht"
        ]

    def test_emoji_in_german(self, analyze_module):
        result = analyze_module.analyze_text("## 🚀 Start\n\nDer Dienst läuft seit Montag.\n", language="de")
        assert [v["issue"] for v in result["visual_findings"]] == ["Emoji als Schmuck: streichen"]

    def test_no_step_check_for_german(self, analyze_module):
        text = "First wird gebaut, then wird getestet, finally wird ausgeliefert.\n"
        assert analyze_module.analyze_text(text, language="de")["visual_findings"] == []


class TestGermanCatalogCoverage:
    """The findings table in phrasen.md lists every German check with its kind and calibration, as the
    profile's registry declares them, so a finding can be looked up and a rate can't drift."""

    def test_findings_table_matches_the_registry(self, profile_de):
        assert _findings_table() == {label: _table_kind(check) for label, check in profile_de.CHECKS.items()}


SLOPOMETER_DOC = REPO / "references" / "slopometer.md"


class TestSlopometerPage:
    """The shared slopometer page names the Bash wrapper and, for PowerShell, the uv call: PowerShell can't
    run the extensionless wrapper, and Windows asks which app opens it. Both paths resolve from the page."""

    def test_page_names_the_uv_call(self):
        text = SLOPOMETER_DOC.read_text(encoding="utf-8")
        assert "uv run --quiet --script ../tools/analyze.py --findings --file" in text
        assert (SLOPOMETER_DOC.parent / "../tools/analyze.py").resolve().exists()

    def test_page_names_the_bash_wrapper(self):
        text = SLOPOMETER_DOC.read_text(encoding="utf-8")
        assert "../tools/slopometer --findings --file" in text
        assert (SLOPOMETER_DOC.parent / "../tools/slopometer").resolve().exists()


def _github_anchor(heading: str) -> str:
    """The anchor GitHub gives a heading: lowercase, punctuation dropped, spaces to hyphens."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def _anchors(path: Path) -> set[str]:
    text = re.sub(r"```.*?```", " ", path.read_text(encoding="utf-8"), flags=re.S)
    return {_github_anchor(h) for h in re.findall(r"^#{1,6} (.+)$", text, flags=re.M)}


class TestSkillPointers:
    """Each SKILL.md points to the catalog sections it relies on, and the anchors resolve,
    so a renamed heading can't break a pointer silently."""

    @pytest.mark.parametrize("skill,target", [
        ("stop-slop", "../../references/slopometer.md"),
        ("stop-slop", "../../references/review.md#editing-existing-text"),
        ("stop-slop", "../../references/examples.md"),
        ("stop-slop-de", "../../references/slopometer.md"),
        ("stop-slop-de", "../../references/de/pruefung.md#überarbeiten"),
        ("stop-slop-de", "../../references/de/beispiele.md"),
        ("stop-slop-de", "../../references/de/strukturen.md#erweiterte-partizipialattribute"),
        ("stop-slop-de", "../../references/de/phrasen.md#einstieg-und-nachdruck"),
    ])
    def test_skill_links_to_section(self, skill, target):
        text = (REPO / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert f"]({target})" in text


ENGLISH_SKILL_FILES = [REPO / "skills" / "stop-slop" / "SKILL.md"] + sorted((REPO / "references").glob("*.md"))


class TestSkillLinks:
    """Every relative link in the English and German skill files points to an existing file."""

    @pytest.mark.parametrize("path", ENGLISH_SKILL_FILES + GERMAN_SKILL_FILES,
                             ids=lambda p: str(p.relative_to(REPO)))
    def test_relative_links_resolve(self, path):
        links = re.findall(r"\]\((?!https?://|#)([^)#\s]+)", _prose_only(path.read_text(encoding="utf-8")))
        assert not [link for link in links if not (path.parent / link).exists()]

    @pytest.mark.parametrize("path", ENGLISH_SKILL_FILES + GERMAN_SKILL_FILES + [REPO / "README.md"],
                             ids=lambda p: str(p.relative_to(REPO)))
    def test_anchors_resolve(self, path):
        links = re.findall(r"\]\((?!https?://)([^)#\s]*\.md)?#([^)\s]+)\)", _prose_only(path.read_text(encoding="utf-8")))
        broken = [f"{file}#{anchor}" for file, anchor in links
                  if (path.parent / (file or path.name)).exists()
                  and anchor.lower() not in _anchors(path.parent / (file or path.name))]
        assert not broken

    def test_anchor_helper_matches_github(self):
        assert _github_anchor('Clauses Without "That"') == "clauses-without-that"
        assert _github_anchor("Example 21: What `harvest` reads") == "example-21-what-harvest-reads"
        assert _github_anchor("Nominalstil und Funktionsverbgefüge") == "nominalstil-und-funktionsverbgefüge"


AGENT_FILES = sorted((REPO / "agents").glob("*.md"))


def _frontmatter(path: Path) -> dict[str, str]:
    block = path.read_text(encoding="utf-8").split("---")[1]
    return dict(line.split(": ", 1) for line in block.strip().splitlines())


class TestReviewAgents:
    """The plugin agents find their files through ${CLAUDE_PLUGIN_ROOT}, which Claude Code expands in an
    agent's body. They link to the skills and catalogs instead of copying rules, so no copy can drift.
    Both skills hand long reviews to the reviewer and keep their own review steps for agents without it."""

    def test_agents_exist(self):
        assert {p.stem for p in AGENT_FILES} == {"reviewer", "fact-checker"}

    @pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.name)
    def test_frontmatter(self, path):
        meta = _frontmatter(path)
        assert meta["name"] == path.stem
        assert meta["model"] == "sonnet"
        assert meta["description"] and meta["tools"]

    @pytest.mark.parametrize("path", AGENT_FILES, ids=lambda p: p.name)
    def test_plugin_paths_exist(self, path):
        paths = re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`]+)", path.read_text(encoding="utf-8"))
        assert not [p for p in paths if not (REPO / p.rstrip(".,")).exists()]

    def test_reviewer_reads_both_skills_and_review_files(self):
        text = _read("agents", "reviewer.md")
        for target in ("skills/stop-slop/SKILL.md", "skills/stop-slop-de/SKILL.md",
                       "references/review.md", "references/de/pruefung.md", "references/slopometer.md"):
            assert "${CLAUDE_PLUGIN_ROOT}/" + target in text

    @pytest.mark.parametrize("heading,target", [
        ("Editing existing text", "references/review.md"),
        ("Überarbeiten", "references/de/pruefung.md"),
    ])
    def test_reviewer_headings_exist(self, heading, target):
        assert f'"{heading}"' in _read("agents", "reviewer.md")
        assert _github_anchor(heading) in _anchors(REPO / target)

    def test_reviewer_reports_where_the_fact_check_ran(self):
        text = _read("agents", "reviewer.md")
        assert "stop-slop:fact-checker" in text
        assert "not independent" in text

    def test_cut_claims_are_listed_not_restored(self):
        assert "cut claim" in _read("agents", "fact-checker.md")
        assert "Cut claims:" in _read("agents", "reviewer.md")

    @pytest.mark.parametrize("skill,fallback", [
        ("stop-slop", "../../references/review.md#editing-existing-text"),
        ("stop-slop-de", "../../references/de/pruefung.md#überarbeiten"),
    ])
    def test_skills_delegate_and_keep_the_fallback(self, skill, fallback):
        text = (REPO / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "`stop-slop:reviewer`" in text
        assert "400" in text
        assert f"]({fallback})" in text


class TestGermanDocumentMessages:
    """The document-wide checks speak the language of the text."""

    def test_bold_labels_in_german(self, analyze_module):
        text = "**Ursache:** Der Cache war leer.\n\n**Lösung:** Wir füllen ihn beim Start."
        assert _german_issues(analyze_module, text) == [
            'Fetter Feldname: "**Ursache:**": den Satz ohne Feldnamen schreiben',
            'Fetter Feldname: "**Lösung:**": den Satz ohne Feldnamen schreiben',
        ]

    def test_repeated_sentence_in_german(self, analyze_module):
        text = (
            "Der Import läuft jede Nacht um zwei Uhr. Danach prüft das Team die Liste. "
            "Der Import läuft jede Nacht um zwei Uhr."
        )
        assert _german_issues(analyze_module, text) == ["Wiederholt Satz 1: einmal sagen genügt"]


class TestSwissEszett:
    """ch: "ß" is always "ss" in Switzerland. A character check, so no calibration."""

    def test_eszett_flagged_with_the_swiss_spelling(self, analyze_module):
        issues = _german_issues(analyze_module, "Die Straße ist gesperrt, also nehmen wir den Umweg.")
        assert issues == ['Eszett: "Straße": in der Schweiz "Strasse" schreiben']

    def test_each_word_once(self, analyze_module):
        issues = _german_issues(analyze_module, "Das große Paket kommt, weil die große Lieferung groß ist.")
        assert issues == [
            'Eszett: "große": in der Schweiz "grosse" schreiben',
            'Eszett: "groß": in der Schweiz "gross" schreiben',
        ]

    def test_germany_keeps_eszett(self, analyze_module):
        assert _german_issues(analyze_module, "Die Straße ist gesperrt.", variant="de") == []

    @pytest.mark.parametrize("text", [
        "Der Schalter `--maß` setzt die Einheit für den Export.",
        "Der Kunde schrieb „Die Straße ist gesperrt“ ins Ticket.",
        "Die Strasse ist gesperrt, also nehmen wir den Umweg.",
    ])
    def test_code_quotes_and_ss_not_flagged(self, analyze_module, text):
        assert not [i for i in _german_issues(analyze_module, text) if i.startswith("Eszett")]

    def test_heading_keeps_the_finding(self, analyze_module):
        issues = _german_issues(analyze_module, "## Grüße aus Bern\n\nDer Text folgt hier.")
        assert issues == ['Eszett: "Grüße": in der Schweiz "Grüsse" schreiben']


class TestSwissQuotes:
    """ch house rule: straight quotes, never „…“ or Guillemets."""

    @pytest.mark.parametrize("text,quote", [
        ("Er nannte es „fertig“, obwohl Tests fehlten.", "„…“"),
        ("Er nannte es «fertig», obwohl Tests fehlten.", "«…»"),
        ("Er nannte es ‹fertig›, obwohl Tests fehlten.", "‹…›"),
        ("Er nannte es »fertig«, obwohl Tests fehlten.", "»…«"),
    ])
    def test_typographic_quotes_flagged(self, analyze_module, text, quote):
        issues = _german_issues(analyze_module, text)
        assert issues == [f'Anführungszeichen: {quote}: gerade Anführungszeichen "…" verwenden']

    @pytest.mark.parametrize("text", [
        'Er nannte es "fertig", obwohl Tests fehlten.',
        "Der Wert steht in `„x“` im Code.",
        "Das ist Röbis Laptop, und er gehört der Firma.",
    ])
    def test_straight_quotes_code_and_apostrophes_not_flagged(self, analyze_module, text):
        assert not [i for i in _german_issues(analyze_module, text) if i.startswith("Anführungszeichen")]

    def test_germany_keeps_german_quotes(self, analyze_module):
        assert _german_issues(analyze_module, "Er nannte es „fertig“.", variant="de") == []


class TestSwissThousands:
    """ch: thousands take an apostrophe (1'000), not a point (1.000)."""

    @pytest.mark.parametrize("text,number,swiss", [
        ("Die Datenbank hat 1.000 Einträge.", "1.000", "1'000"),
        ("Das Budget beträgt 12.500.000 Franken.", "12.500.000", "12'500'000"),
        ("Die Lizenz kostet 1.234,50 Euro im Jahr.", "1.234", "1'234"),
    ])
    def test_point_separator_flagged(self, analyze_module, text, number, swiss):
        issues = _german_issues(analyze_module, text)
        assert issues == [f'Tausendertrennzeichen: "{number}": in der Schweiz "{swiss}" schreiben']

    @pytest.mark.parametrize("text", [
        "Die Datenbank hat 1'000 Einträge.",
        "Der Kaffee kostet 4.50 Franken.",
        "Der Vertrag gilt ab 30.03.2022 für ein Jahr.",
        "Der Server hat die Adresse 192.168.100.1 im Netz.",
        "Die Abfrage dauert 0.125 Sekunden.",
        "Wir setzen Version 2.100 ein.",
    ])
    def test_other_numbers_not_flagged(self, analyze_module, text):
        assert not [i for i in _german_issues(analyze_module, text) if i.startswith("Tausender")]

    def test_germany_keeps_the_point(self, analyze_module):
        assert _german_issues(analyze_module, "Die Datenbank hat 1.000 Einträge.", variant="de") == []


class TestProfileInterface:
    """The profiles use the core only through its public names, so the core's private helpers can change."""

    @pytest.mark.parametrize("language", ["en", "de"])
    def test_profiles_import_only_public_core_names(self, language):
        import ast
        tree = ast.parse((Path(__file__).parent / f"profile_{language}.py").read_text(encoding="utf-8"))
        names = [
            alias.name for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == "slopcore" for alias in node.names
        ]
        names += [
            node.attr for node in ast.walk(tree)
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "slopcore"
        ]
        assert names and [name for name in names if name.startswith("_")] == []


class TestResultSchema:
    """One result shape for every language, and an empty text has the keys of a full one,
    so a caller of --json never has to guess whether a key exists."""

    SAMPLES = {"en": AI_TEXT, "de": GERMAN_TEXT}

    @pytest.mark.parametrize("language", ["en", "de"])
    def test_empty_result_has_the_keys_of_a_full_one(self, analyze_module, language):
        full = analyze_module.analyze_text(self.SAMPLES[language], language=language)
        empty = analyze_module.analyze_text("", language=language)
        assert set(empty) == set(full)

    @pytest.mark.parametrize("language", ["en", "de"])
    def test_core_keys_keep_their_order(self, analyze_module, language):
        """Only the profile's metrics may come in another order in an empty result."""
        full = analyze_module.analyze_text(self.SAMPLES[language], language=language)
        empty = analyze_module.analyze_text("", language=language)
        profile_keys = set(analyze_module.slopcore.profile(language).empty_metrics())
        assert [k for k in empty if k not in profile_keys] == [k for k in full if k not in profile_keys]

    @pytest.mark.parametrize("language", ["en", "de"])
    def test_every_result_names_a_language_warning(self, analyze_module, language):
        result = analyze_module.analyze_text(self.SAMPLES[language], language=language)
        assert result["language_warning"] is None


class TestLanguageCheck:
    """Issue #3 item 4: non-English text must not come back looking clean."""

    def test_compact_output_warns_before_no_findings(self, analyze_module):
        output = analyze_module._format_findings(analyze_module.analyze_text(FRENCH_TEXT))
        assert output.splitlines()[0].startswith("Warning: The text does not look like English")
        assert output.splitlines()[-1] == "No findings."

    def test_warning_names_both_languages(self, analyze_module):
        warning = analyze_module.analyze_text(FRENCH_TEXT)["language_warning"]
        assert "checks English and German only (--lang de for German)" in warning

    def test_german_text_warned_when_checked_as_english(self, analyze_module):
        result = analyze_module.analyze_text(GERMAN_TEXT, language="en")
        assert result["word_count"] >= 30
        assert result["english_stopword_share"] < 0.10
        assert "does not look like English" in result["language_warning"]

    def test_human_output_leads_with_warning(self, analyze_module):
        output = analyze_module._format_human(analyze_module.analyze_text(FRENCH_TEXT))
        assert output.splitlines()[2].startswith("⚠ The text does not look like English")

    @pytest.mark.parametrize("text", [AI_TEXT, HUMAN_TEXT])
    def test_english_text_not_warned(self, analyze_module, text):
        assert analyze_module.analyze_text(text)["language_warning"] is None

    def test_short_text_not_judged(self, analyze_module):
        result = analyze_module.analyze_text("Die Lösung ist schnell und zuverlässig.", language="en")
        assert result["language_warning"] is None

    def test_empty_input_has_language_keys(self, analyze_module):
        result = analyze_module.analyze_text("")
        assert result["english_stopword_share"] == 0
        assert result["language_warning"] is None


class TestCoordinationLengths:
    """Pairs, triads and longer series are counted, with no threshold."""

    def test_triads_counted(self, analyze_module):
        result = analyze_module.analyze_text(TRIAD_TEXT)
        assert result["coordination_lengths"] == {"pairs": 0, "triads": 3, "longer": 0}

    def test_pairs_and_longer_series_counted(self, analyze_module):
        text = TRIAD_TEXT + (
            " It runs on Windows, macOS, Linux, and BSD."
            " The cache is small and fast."
        )
        result = analyze_module.analyze_text(text)
        assert result["coordination_lengths"] == {"pairs": 1, "triads": 3, "longer": 1}

    def test_clause_coordination_not_counted(self, analyze_module):
        result = analyze_module.analyze_text("If it fails, retry and log.")
        assert result["coordination_lengths"]["triads"] == 0

    def test_no_finding_without_threshold(self, analyze_module):
        """Three is the shortest series, so triads dominate ordinary text too."""
        result = analyze_module.analyze_text(TRIAD_TEXT)
        assert not any("three" in i.lower() for i in _issues_of(result))

    def test_empty_input_has_coordination_key(self, analyze_module):
        result = analyze_module.analyze_text("")
        assert result["coordination_lengths"] == {"pairs": 0, "triads": 0, "longer": 0}

    def test_human_output_prints_coordinations(self, analyze_module):
        output = analyze_module._format_human(analyze_module.analyze_text(TRIAD_TEXT))
        assert "Coordinations:       0 pairs, 3 triads, 0 longer" in output


class TestNounStacks:
    """Three or more nouns in a row are counted, with no finding."""

    @pytest.mark.parametrize("text,phrase", [
        ("The students wore a community service honor cord.", "community service honor cord"),
        ("We built a worker for the context isolation demand.", "context isolation demand"),
    ])
    def test_stack_counted(self, analyze_module, text, phrase):
        result = analyze_module.analyze_text(text)
        assert result["noun_stacks"] == [phrase]
        assert result["noun_stack_count"] == 1
        assert _issues_of(result) == []

    @pytest.mark.parametrize("text", [
        "The error message was shown.",
        "Open the PostgreSQL connection string.",
        "We updated the health-model documentation.",
        "## Option",
        "Track tenant deployments.",
        "Call `TenantRegistry` service logs now.",
    ], ids=["two-nouns", "product-name", "hyphen", "heading-symbols", "verb-read-as-noun", "masked-code"])
    def test_controls_not_counted(self, analyze_module, text):
        assert analyze_module.analyze_text(text)["noun_stack_count"] == 0

    def test_empty_input_has_noun_stack_keys(self, analyze_module):
        result = analyze_module.analyze_text("")
        assert result["noun_stack_count"] == 0 and result["noun_stacks"] == []

    def test_human_output_prints_noun_stacks(self, analyze_module):
        result = analyze_module.analyze_text("The students wore a community service honor cord.")
        output = analyze_module._format_human(result)
        assert "Noun stacks:         1 (community service honor cord)" in output


class TestClausesWithoutThat:
    """Object relative clauses with a noun subject and no "that" are flagged."""

    @pytest.mark.parametrize("text,phrase,head", [
        ("The others check behaviour the old code never reached.",
         "behaviour the old code never reached", "behaviour"),
        ("This is the path Cashout took.",
         "path Cashout took", "path"),
    ])
    def test_flagged(self, analyze_module, text, phrase, head):
        issues = _issues_of(analyze_module.analyze_text(text))
        assert f'Clause without "that": "{phrase}": add "that" after "{head}"' in issues

    @pytest.mark.parametrize("text", [
        "The others check behaviour that the old code never reached.",
        "Please open the file you sent yesterday.",
        "I like the way it works.",
        "The service which the team built crashed.",
    ], ids=["with-that", "pronoun-subject", "adverbial-head", "which"])
    def test_controls_not_flagged(self, analyze_module, text):
        assert not any(i.startswith("Clause without") for i in _issues_of(analyze_module.analyze_text(text)))

    def test_inline_code_shown_in_phrase(self, analyze_module):
        issues = _issues_of(analyze_module.analyze_text("It fixes the bug the `retry_loop` helper caused."))
        assert 'Clause without "that": "bug the `retry_loop` helper caused": add "that" after "bug"' in issues


class TestHumanVerbs:
    """Human verbs on things are counted, with no finding."""

    @pytest.mark.parametrize("text,pair", [
        ("`is_file()` swallows that and returns False.", "`is_file()` ... swallows"),
        ("It eats working memory you need for understanding.", "It ... eats"),
    ])
    def test_counted(self, analyze_module, text, pair):
        result = analyze_module.analyze_text(text)
        assert result["human_verbs"] == [pair]
        assert not any(i.startswith("Human verb") for i in _issues_of(result))

    @pytest.mark.parametrize("text", [
        "The user wants a faster report.",
        "The service ignores that error and returns False.",
        "Give more space to things that deserve it.",
        "Tests should cover behavior that callers care about.",
    ], ids=["person", "plain-verb", "deserve", "caller"])
    def test_controls_not_counted(self, analyze_module, text):
        assert analyze_module.analyze_text(text)["human_verb_count"] == 0


class TestGlossaryEntries:
    """A bold term alone on its line is a glossary entry, not a bold label."""

    GLOSSARY = (
        "**Order**:\nA request from a customer to deliver goods.\n\n"
        "**Invoice**:\nA request for payment sent to a customer after delivery.\n"
    )

    def test_glossary_not_flagged(self, analyze_module):
        issues = _issues_of(analyze_module.analyze_text(self.GLOSSARY))
        assert not any(i.startswith("Bold label opener") for i in issues)

    def test_definition_list_still_flagged(self, analyze_module):
        text = "- **Continue**: stay put.\n- **Subagent**: send a task to its own window.\n"
        issues = _issues_of(analyze_module.analyze_text(text))
        assert sum(i.startswith("Bold label opener") for i in issues) == 2


class TestDecisiveness:
    """C11 — "decisive" importance-inflation frames, without flagging the
    ordinary military, sports and character senses of the adjective."""

    @pytest.mark.parametrize("sentence", [
        "The cache warm-up proved decisive for the launch.",
        "That review proves decisive in every incident retro.",
        "Latency was decisive in choosing the region.",
        "Automation played a decisive role in the migration.",
        "The decisive factor was the connection pool size.",
        "This marked a decisive shift in how the team ships.",
        "The outage gave the competitor a decisive advantage.",
        "Leaders must take decisive action on the backlog.",
        "The board needs to act decisively before renewal.",
        "Moving decisively, the team cut the release train.",
    ])
    def test_decisive_frames_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert any("Importance inflation" in i for i in _issues_of(result)), (
            f"not flagged: {sentence!r}"
        )

    @pytest.mark.parametrize("sentence", [
        "The Union won a decisive victory at Gettysburg.",
        "She is decisive under pressure and the team trusts her.",
        "The vote was decisive.",
        "He gave a decisive answer and hung up.",
        "Her decisive management style split the room.",
    ])
    def test_ordinary_decisive_not_flagged(self, analyze_module, sentence):
        result = analyze_module.analyze_text(sentence)
        assert not any("Importance inflation" in i for i in _issues_of(result)), (
            f"false positive on: {sentence!r}"
        )

    def test_decisive_counted_as_tier2(self, analyze_module):
        result = analyze_module.analyze_text(DECISIVE_TEXT)
        assert result["tier2_density"] > 0, (
            "decisive/decisively must count toward tier-2 density"
        )
        assert any("Tier-2" in i for i in _issues_of(result)), (
            "decisive clustered with its own frame must raise the tier-2 issue"
        )


class TestTier2CoOccurrence:
    """C6 — tier-2 words are too common to flag alone."""

    def test_tier2_alone_not_flagged(self, analyze_module):
        result = analyze_module.analyze_text(TIER2_ONLY_TEXT)
        assert result["tier2_density"] > 0, "metric must still count them"
        assert not any("Tier-2" in i for i in _issues_of(result)), (
            "tier-2 words alone must not raise an issue"
        )

    def test_tier2_with_other_signal_flagged(self, analyze_module):
        result = analyze_module.analyze_text(TIER2_WITH_SIGNAL_TEXT)
        assert any("Tier-2" in i for i in _issues_of(result)), (
            "tier-2 words must be flagged when clustered with another signal"
        )


class TestCommon10Density:
    """C7 — the Kobak common-10 set gets its own density metric."""

    def test_common10_density_reported(self, analyze_module):
        result = analyze_module.analyze_text(COMMON10_TEXT)
        assert result["kobak_common10_density"] > 0, result["kobak_common10_density"]

    def test_common10_absent_in_plain_text(self, analyze_module):
        result = analyze_module.analyze_text("The build broke at noon.")
        assert result["kobak_common10_density"] == 0


class TestEmDash:
    """C10 — house-style count, reported without an AI-like threshold."""

    def test_em_dash_counted(self, analyze_module):
        result = analyze_module.analyze_text(EM_DASH_TEXT)
        assert result["em_dash_count"] == 2

    def test_no_em_dash(self, analyze_module):
        result = analyze_module.analyze_text("The build broke at noon.")
        assert result["em_dash_count"] == 0

    @pytest.mark.parametrize("text,count", [
        ("The build broke – twice – before lunch.", 2),
        ("The build broke -- twice -- before lunch.", 2),
        ("The 2020–2024 builds ran with --json and `a -- b` flags.", 0),
    ])
    def test_spaced_dash_counted(self, analyze_module, text, count):
        """Issue #3 item 6: en dashes and -- standing in for em dashes."""
        assert analyze_module.analyze_text(text)["spaced_dash_count"] == count

    def test_curly_quotes_counted_without_finding(self, analyze_module):
        result = analyze_module.analyze_text("He said “it’s on track” at noon.")
        assert result["curly_quote_count"] == 3
        assert _issues_of(result) == []

    def test_human_output_prints_dash_and_quote_counts(self, analyze_module):
        text = "He said “yes” – twice."
        output = analyze_module._format_human(analyze_module.analyze_text(text))
        assert "Spaced dashes:       1 (house style: remove)" in output
        assert "Curly quotes:        2" in output


class TestSyntacticTemplates:
    """C8/C9 — POS n-gram templates (Shaib et al. arXiv:2407.00211)."""

    def test_templated_text_scores_higher_than_varied(self, analyze_module):
        templated = analyze_module.analyze_text(TEMPLATED_LONG_TEXT)
        varied = analyze_module.analyze_text(VARIED_LONG_TEXT)
        assert templated["syntactic_templates"] is not None
        assert varied["syntactic_templates"] is not None
        assert (
            templated["syntactic_templates"]["template_rate"]
            > varied["syntactic_templates"]["template_rate"]
        ), (
            f"templated={templated['syntactic_templates']['template_rate']} "
            f"varied={varied['syntactic_templates']['template_rate']}"
        )

    def test_no_duplicate_sentences_in_templated_fixture(self):
        """Guard: the fixture must not prove itself by verbatim repetition."""
        sentences = [s.strip() for s in TEMPLATED_LONG_TEXT.split(".") if s.strip()]
        assert len(sentences) == len(set(sentences)), "fixture repeats verbatim"

    def test_template_short_text_is_none(self, analyze_module):
        result = analyze_module.analyze_text(SINGLE_SENTENCE)
        assert result["syntactic_templates"] is None


class TestSpacySinglePass:
    """C13 — one spaCy invocation per analyzed input."""

    def test_spacy_single_pass(self, analyze_module, monkeypatch):
        calls = {"n": 0}
        core = analyze_module.slopcore
        real = core.load_model("en_core_web_sm")

        def counting(text):
            calls["n"] += 1
            return real(text)

        monkeypatch.setitem(core._models, "en_core_web_sm", counting)
        analyze_module.analyze_text(AI_TEXT)
        assert calls["n"] == 1, f"expected 1 spaCy call, got {calls['n']}"


# ---------------------------------------------------------------------------
# CLI integration tests
# ---------------------------------------------------------------------------

class TestBlockKinds:
    """Requirement lines get no findings; headings keep only word-choice issues."""

    PASSIVE_LONG = (
        "The guard must fail on a mutation, which was verified by the reviewer before "
        "the merge was completed by the team in the second week of the release cycle."
    )

    @pytest.mark.parametrize("text", [
        f"C1-5: {PASSIVE_LONG}",
        f"- **NC-30:** {PASSIVE_LONG}",
        f"[REQ-12] {PASSIVE_LONG}",
        "WHEN the queue is full the system shall reject new messages, which were "
        "submitted by the client, with status 429 after the configured timeout expired.",
    ], ids=["id-colon", "bold-id-list-item", "bracket-id", "ears-shall"])
    def test_requirement_lines_have_no_findings(self, analyze_module, text):
        assert analyze_module.analyze_text(text)["findings"] == []

    @pytest.mark.parametrize("text", [
        PASSIVE_LONG,
        f"COVID-19 data {PASSIVE_LONG}",
    ], ids=["plain-prose", "id-without-colon"])
    def test_prose_controls_keep_findings(self, analyze_module, text):
        assert analyze_module.analyze_text(text)["findings"]

    @pytest.mark.parametrize("heading,flagged", [
        ("## Configuration of the deployment was performed", False),
        ("## Leveraging a robust tapestry of insights", True),
    ], ids=["grammar-only", "ai-vocabulary"])
    def test_heading_keeps_only_word_choice_issues(self, analyze_module, heading, flagged):
        issues = _issues_of(analyze_module.analyze_text(heading))
        assert bool(issues) == flagged, issues
        assert not any(i.startswith(("Passive voice", "Nominalizations", "Long sentence")) for i in issues)


class TestContrastTail:
    """Any sentence-final ", not X" is reported as a question, once per sentence."""

    @pytest.mark.parametrize("sentence", [
        "Keep the gateway on HTTP, not gRPC.",
        "These were test setup defects, not missing user permissions.",
        "Grain calls stay inside the pod, and not on the network.",
    ])
    def test_contrast_tails_flagged(self, analyze_module, sentence):
        issues = _issues_of(analyze_module.analyze_text(sentence))
        assert any(i.startswith("Contrast tail") and "might assume" in i for i in issues), issues

    @pytest.mark.parametrize("sentence", [
        "It runs on the client, not the server, and caches the result.",
        "The build does not run on Fridays.",
        "Run the suite against the real API, not only the recorded fixtures.",
        "This is not just a refactor, but a rewrite.",
    ], ids=["mid-sentence", "plain-negation", "defensive-owns-it", "parallelism-owns-it"])
    def test_contrast_tail_controls(self, analyze_module, sentence):
        issues = _issues_of(analyze_module.analyze_text(sentence))
        assert not any(i.startswith("Contrast tail") for i in issues), issues


class TestBoldLabelOpeners:
    """Paragraphs that open with "**Label:**" read as a form."""

    @pytest.mark.parametrize("text,count", [
        ("**Root cause:** The tool passes values from the JSON.\n\n"
         "**Recommendation:** Keep the gateway on HTTP.", 2),
        ("- **Risk**: the cache goes stale.\n- **Mitigation**: refresh it hourly.", 2),
        ("**Note:** The job runs hourly.\n\nThe cache refreshes after each run.", 0),
        ("- **Consolidated alerts.** One alert per entity.\n- **Explicit dependencies.** "
         "Relationships describe what a service needs.", 0),
    ], ids=["paragraphs", "list-items", "single-label", "bold-without-colon"])
    def test_bold_label_openers(self, analyze_module, text, count):
        issues = _issues_of(analyze_module.analyze_text(text))
        assert sum(i.startswith("Bold label opener") for i in issues) == count, issues


class TestRepeatedSentences:
    """A sentence that restates an earlier one is reported on the later copy."""

    @pytest.mark.parametrize("text,repeat_of", [
        ("The cache keeps entries for sixty seconds after the last load. Restart the worker. "
         "The cache keeps entries for sixty seconds after the last load.", 1),
        ("Evidence package: `/tmp/run-42/report.md` with all logs attached. Lint passed. "
         "Fresh evidence package: `/tmp/run-42/report.md` with all logs attached.", 1),
    ], ids=["exact", "near"])
    def test_repeat_flagged(self, analyze_module, text, repeat_of):
        result = analyze_module.analyze_text(text)
        issues = _issues_of(result)
        assert f"Repeats sentence {repeat_of}: say it once" in issues, issues
        assert result["findings"][-1]["line"] == result["sentence_count"]

    @pytest.mark.parametrize("text", [
        "Run the tests. Run the tests.",
        "Artifacts: `sha256:aaa111` from build one. Artifacts: `sha256:bbb222` from build two.",
        "The cache keeps entries for sixty seconds. The queue keeps messages for seven days.",
    ], ids=["too-short", "different-code", "different-facts"])
    def test_repeat_controls(self, analyze_module, text):
        assert not any(i.startswith("Repeats sentence") for i in _issues_of(analyze_module.analyze_text(text)))


class TestCompactFindings:
    """--findings prints at most COMPACT_LIMIT rows and no metrics."""

    @pytest.mark.parametrize("text,expected_rows,last_row", [
        ("Plain text that is fine.", 1, "No findings."),
        (AI_TEXT * 2, 11, "... "),
    ], ids=["clean", "truncated"])
    def test_findings_output(self, text, expected_rows, last_row):
        proc = subprocess.run(
            [sys.executable, TOOL, "--findings"],
            input=text, capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0, f"stderr: {proc.stderr}"
        rows = proc.stdout.strip().splitlines()
        assert len(rows) == expected_rows
        assert rows[-1].startswith(last_row)
        assert "Burstiness" not in proc.stdout

    def test_findings_and_json_are_exclusive(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--findings", "--json"],
            input="Text.", capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 2


class TestCLI:
    """Test the CLI interface (stdin, file, JSON output)."""

    def test_stdin_json_output(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json"],
            input=AI_TEXT, capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0, f"stderr: {proc.stderr}"
        data = json.loads(proc.stdout)
        expected_keys = {"burstiness", "ttr", "ai_vocabulary_density",
                         "passive_voice_rate", "flesch_kincaid_grade",
                         "sentence_count", "word_count", "findings",
                         "hapax_ratio", "yules_k", "contraction_rate",
                         "signature_markers", "tier2_density",
                         "kobak_common10_density", "em_dash_count",
                         "syntactic_templates"}
        assert expected_keys.issubset(data.keys()), f"Missing keys: {expected_keys - data.keys()}"

    def test_file_input(self, tmp_path):
        f = tmp_path / "sample.txt"
        f.write_text(HUMAN_TEXT)
        proc = subprocess.run(
            [sys.executable, TOOL, "--file", str(f), "--json"],
            capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0, f"stderr: {proc.stderr}"
        data = json.loads(proc.stdout)
        assert data["word_count"] > 0

    def test_human_readable_output(self):
        proc = subprocess.run(
            [sys.executable, TOOL],
            input=HUMAN_TEXT, capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0, f"stderr: {proc.stderr}"
        assert "Burstiness" in proc.stdout or "burstiness" in proc.stdout

    def test_invalid_file(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--file", "/nonexistent/file.txt", "--json"],
            capture_output=True, text=True, timeout=30
        )
        assert proc.returncode != 0

    def test_empty_stdin(self):
        proc = subprocess.run(
            [sys.executable, TOOL, "--json"],
            input="", capture_output=True, text=True, timeout=30
        )
        assert proc.returncode == 0
        data = json.loads(proc.stdout)
        assert data["word_count"] == 0


class TestMissingDependencies:
    """C3-1 - a missing dependency stops the CLI with a banner and exit 3."""

    @pytest.mark.parametrize("module", ["spacy", "en_core_web_sm", "de_core_news_sm", "textstat", "lexicalrichness"])
    @pytest.mark.parametrize("mode", [["--json"], []], ids=["json", "human"])
    def test_banner_and_exit_3(self, tmp_path, module, mode):
        shim = tmp_path / module
        shim.mkdir()
        (shim / "__init__.py").write_text(f"raise ImportError('test shim: {module} removed')\n")
        env = dict(os.environ, PYTHONPATH=str(tmp_path))
        proc = subprocess.run(
            [sys.executable, TOOL, *mode],
            input=AI_TEXT, capture_output=True, text=True, encoding="utf-8", timeout=60, env=env,
        )
        assert proc.returncode == 3, f"stdout: {proc.stdout[:200]!r} stderr: {proc.stderr!r}"
        assert proc.stdout == ""
        assert module in proc.stderr
        assert "test shim" in proc.stderr
        assert "brew install uv" in proc.stderr
        assert "pip install -r tools/requirements.txt" in proc.stderr
        assert len(proc.stderr.strip().splitlines()) >= 4

    def test_model_that_fails_to_load(self, tmp_path):
        """A model that imports but cannot load also stops with the banner."""
        shim = tmp_path / "en_core_web_sm"
        shim.mkdir()
        (shim / "__init__.py").write_text(
            "def load(**overrides):\n    raise OSError('test shim: model files broken')\n"
        )
        env = dict(os.environ, PYTHONPATH=str(tmp_path))
        proc = subprocess.run(
            [sys.executable, TOOL, "--json"],
            input=AI_TEXT, capture_output=True, text=True, encoding="utf-8", timeout=60, env=env,
        )
        assert proc.returncode == 3, f"stdout: {proc.stdout[:200]!r} stderr: {proc.stderr[-400:]!r}"
        assert proc.stdout == ""
        assert "test shim: model files broken" in proc.stderr


# ---------------------------------------------------------------------------
# Wrapper integration tests (tools/slopometer)
# ---------------------------------------------------------------------------

import os
import shutil

WRAPPER = str(Path(__file__).parent / "slopometer")


def _wrapper_cmd() -> list[str]:
    """Return the command that runs the wrapper on this platform.

    Windows cannot execute a shebang script, so Git Bash runs it there, as it
    does when Claude Code calls the slopometer. System32's bash.exe starts WSL
    with its own PATH, so it does not count.
    """
    if os.name != "nt":
        return [WRAPPER]
    bash = shutil.which("bash")
    if bash is None or "system32" in bash.lower():
        pytest.skip("Git Bash not found on PATH")
    return [bash, WRAPPER]


def _base_env() -> dict:
    """Return the environment a minimal wrapper run starts from.

    Windows programs such as uv need the system variables (SYSTEMROOT,
    LOCALAPPDATA), so Windows keeps the whole environment.
    """
    if os.name == "nt":
        return dict(os.environ)
    return {"HOME": os.environ.get("HOME", "/tmp"),
            "TMPDIR": os.environ.get("TMPDIR", "/tmp")}


# Programs the wrapper runs besides its runner: bash for the shebang, dirname,
# and python3 for the fallback.
WRAPPER_TOOLS = ("bash", "dirname", "python3")


def _path_without(binary: str, shim_dir: Path) -> str:
    """Return a PATH on which `binary` is not found.

    Directories holding `binary` are dropped. When uv lives in /usr/bin, as
    with the Arch package, that would drop bash and python3 with it, so the
    wrapper's tools are linked into shim_dir first and shim_dir leads the PATH.
    """
    for tool in WRAPPER_TOOLS:
        found = shutil.which(tool)
        if found:
            (shim_dir / tool).symlink_to(found)
    keep = [str(shim_dir)]
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        candidate = os.path.join(entry, binary)
        if not (os.path.isfile(candidate) and os.access(candidate, os.X_OK)):
            keep.append(entry)
    return os.pathsep.join(keep)


def _python3_has_deps(env: dict) -> bool:
    probe = "import spacy, textstat, lexicalrichness; spacy.load('en_core_web_sm')"
    return subprocess.run(
        ["python3", "-c", probe], env=env, capture_output=True, timeout=120,
    ).returncode == 0


@pytest.mark.parametrize(
    "scenario,expected_runner,skip_if_missing",
    [
        ("uv", "runner=uv", "uv"),
        ("python3-fallback", "runner=python3", "python3"),
    ],
)
class TestWrapper:
    """slopometer wrapper: prefers uv, falls back to python3."""

    def test_emits_valid_json(self, scenario, expected_runner, skip_if_missing, tmp_path):
        if shutil.which(skip_if_missing) is None:
            pytest.skip(f"{skip_if_missing} not available")
        if scenario == "python3-fallback" and os.name == "nt":
            pytest.skip("hiding uv needs symlinks, which need admin rights on Windows")

        cmd = _wrapper_cmd()
        env = _base_env()
        if scenario == "uv":
            env["PATH"] = os.environ["PATH"]
        else:
            env["PATH"] = _path_without("uv", tmp_path)

        proc = subprocess.run(
            [*cmd, "--json"],
            input=AI_TEXT, capture_output=True, text=True,
            timeout=300, env=env,
        )
        assert expected_runner in proc.stderr, f"stderr was: {proc.stderr!r}"
        # C3-3: the python3 path has no degraded mode. This machine's
        # Homebrew python3 lacks spaCy, so the banner branch is the one it hits.
        if scenario == "python3-fallback":
            assert "required" in proc.stderr, f"stderr was: {proc.stderr!r}"
            if not _python3_has_deps(env):
                assert proc.returncode == 3, f"stderr: {proc.stderr}"
                assert proc.stdout == ""
                assert "REQUIRED DEPENDENCIES MISSING" in proc.stderr
                return
        assert proc.returncode == 0, f"stderr: {proc.stderr}"
        data = json.loads(proc.stdout)
        assert "burstiness" in data
        assert "findings" in data
        assert data["word_count"] > 0
        # C11 names tools/slopometer as the boundary, so the new keys must be
        # asserted here and not only through analyze.py directly.
        new_keys = {"signature_markers", "tier2_density", "kobak_common10_density",
                    "em_dash_count", "syntactic_templates"}
        assert new_keys.issubset(data.keys()), f"missing: {new_keys - data.keys()}"


def test_wrapper_emits_clarity_and_visual_keys():
    if shutil.which("uv") is None and shutil.which("python3") is None:
        pytest.skip("no wrapper runner available")

    proc = subprocess.run(
        [*_wrapper_cmd(), "--json"],
        input=AI_TEXT, capture_output=True, text=True, timeout=300,
    )
    assert proc.returncode == 0, f"stderr: {proc.stderr}"
    data = json.loads(proc.stdout)
    new_keys = {
        "long_sentence_count", "plain_swap_count", "nominalization_density",
        "mean_dependency_distance", "smog_index", "dale_chall_score",
        "difficult_word_rate", "visual_findings", "bold_density",
    }
    assert new_keys.issubset(data.keys()), f"missing: {new_keys - data.keys()}"


def test_wrapper_no_runners_exits_nonzero(tmp_path):
    """If neither uv nor python3 is on PATH, wrapper exits with hint."""
    # /bin and /usr/bin are needed so `env bash` works, but must not contain
    # python3 or uv. macOS /usr/bin ships python3, so skip if we can't isolate.
    minimal = os.pathsep.join(
        p for p in ["/bin", "/usr/bin"]
        if not (os.path.isfile(os.path.join(p, "python3"))
                or os.path.isfile(os.path.join(p, "uv")))
    )
    if not minimal or shutil.which("bash", path=minimal) is None:
        pytest.skip("cannot construct a PATH with bash but without python3/uv")
    env = {"PATH": minimal, "HOME": os.environ.get("HOME", "/tmp")}
    proc = subprocess.run(
        [WRAPPER, "--json"],
        input="hi", capture_output=True, text=True, timeout=30, env=env,
    )
    assert proc.returncode != 0
    assert "uv" in proc.stderr.lower() or "python" in proc.stderr.lower()



class TestRequirementsMatchScript:
    """tools/requirements.txt lists exactly the PEP 723 dependencies of analyze.py."""

    def test_same_dependencies(self):
        header = (REPO / "tools" / "analyze.py").read_text(encoding="utf-8").split("# ///")[1]
        script_deps = re.findall(r'^#\s+"([^"]+)",?\s*$', header, flags=re.M)
        lines = (REPO / "tools" / "requirements.txt").read_text(encoding="utf-8").splitlines()
        requirements = [line.strip() for line in lines if line.strip() and not line.startswith("#")]
        assert script_deps and requirements == script_deps


class TestPluginManifests:
    """The root plugin.json (Hermes), .claude-plugin/plugin.json and the marketplace describe the same plugin."""

    @staticmethod
    def _load(*parts):
        return json.loads(REPO.joinpath(*parts).read_text(encoding="utf-8"))

    def test_manifests_agree(self):
        root = self._load("plugin.json")
        root.pop("$schema", None)
        assert root == self._load(".claude-plugin", "plugin.json")

    def test_marketplace_description_matches(self):
        market = self._load(".claude-plugin", "marketplace.json")
        assert market["description"] == self._load(".claude-plugin", "plugin.json")["description"]


NUMBER_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten",
                "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen",
                "nineteen", "twenty"]
BLIND_COMPARISON_EVALS = {"review-ticket-keep-wording"}


def _read(*parts):
    return REPO.joinpath(*parts).read_text(encoding="utf-8")


class TestEvalDocs:
    """The eval counts and default models in the READMEs match evals.json and copilot_eval.py."""

    @staticmethod
    def _counts():
        evals = json.loads(_read("evals", "evals.json"))["evals"]
        german = sum(1 for ev in evals if ev["name"].startswith("de-"))
        assert german < len(NUMBER_WORDS), "extend NUMBER_WORDS"
        corrections = sum(1 for ev in evals if ev["name"] not in BLIND_COMPARISON_EVALS)
        return len(evals), corrections, german

    def test_readme_counts(self):
        total, corrections, german = self._counts()
        readme = _read("README.md")
        assert f"on {total} writing tasks" in readme
        assert f"{corrections} tasks come from real corrections" in readme
        assert f"{NUMBER_WORDS[german].capitalize()} of them are German" in readme

    def test_evals_readme_german_count(self):
        german = self._counts()[2]
        assert f"The {NUMBER_WORDS[german]} cases whose names start with `de-`" in _read("evals", "README.md")

    def test_evals_readme_default_models(self):
        source = _read("evals", "copilot_eval.py")
        model = re.search(r'"--model", default="([^"]+)"', source)
        judge = re.search(r'"--judge-model", default="([^"]+)"', source)
        assert model and judge, "copilot_eval.py no longer sets the defaults on one line"
        evals_readme = _read("evals", "README.md")
        assert f"(default `{model.group(1)}`)" in evals_readme
        assert f"grader (default `{judge.group(1)}`)" in evals_readme
