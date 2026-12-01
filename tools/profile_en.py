"""English language profile for the stop-slop analyzer.

Holds the English word lists, patterns, checks, thresholds and finding
messages. PROFILE at the end is what slopcore and the CLI use.
"""

from __future__ import annotations

import re

try:
    import textstat
except Exception:  # the entry script reports missing dependencies
    textstat = None

from slopcore import (
    ASCII_WORD_RE,
    CHAT_ARTIFACT_RE,
    CITATION_RE,
    CLAUSE_BREAKS,
    INLINE_CODE_RE,
    MARKDOWN_PREFIX_RE,
    Profile,
    VisualChecks,
    excerpt,
    is_placeholder,
    match_labels,
    shown_token,
    stopword_share,
    word_tokenize,
    word_tokens,
)

# The EARS template: "the <system> shall ..." marks a requirement line.
REQUIREMENT_RE = re.compile(r"\bshall\b", re.IGNORECASE)
# Messages of the document-wide checks in slopcore.
BOLD_LABEL_MESSAGE = 'Bold label opener: "{label}": write the sentence without the field name'
REPEAT_MESSAGE = "Repeats sentence {sentence}: say it once"
# The visual findings of slopcore. Three sequence words in a paragraph read as steps.
VISUALS = VisualChecks(
    emoji="Emoji as decoration",
    subgraph_depth="Mermaid subgraph nesting exceeds depth {depth}",
    label_words="Mermaid label has more than {words} words",
    large_diagram="Mermaid diagram has {count} nodes",
    split_diagram="Split Mermaid diagram ({count} nodes)",
    sequence_marker_re=re.compile(
        r"(?:^|[.;:,]\s+)(?:first|second|third|then|next|after that|finally)\b",
        re.IGNORECASE,
    ),
    steps="Steps in prose: use a numbered list",
)


# --- AI vocabulary list (Kobak et al. 2025, arXiv:2406.07016) ---

# --- AI vocabulary tiers ---
# Tier 1 (high-signal): words with frequency ratio ≥5× in AI text.
# These are strong standalone signals. Source: Kobak et al. 2025.
AI_TIER1_VERBS = {
    "delve", "underscore", "showcase", "elucidate", "navigate",
    "foster", "leverage", "harness", "illuminate", "spearhead",
    "bolster", "streamline", "encompass", "revolutionize", "embark",
}

AI_TIER1_ADJECTIVES = {
    "multifaceted", "pivotal", "nuanced", "holistic", "transformative",
    "groundbreaking", "cutting-edge", "invaluable",
    "meticulous", "intricate",
}

AI_TIER1_NOUNS = {
    "tapestry", "landscape", "paradigm", "synergy", "ecosystem",
    "realm", "cornerstone", "testament", "beacon", "catalyst",
    "underpinning", "interplay",
}

# Tier 2 (medium-signal): common words that spike in AI text but also appear
# in normal technical writing. Only flagged when co-occurring with other signals.
# Source: Kobak et al. 2025 "common 10" set (Δcommon=0.134) + corroborated words.
# Extended with the broad list from Wikipedia:Signs_of_AI_writing. Those words
# ("robust", "key", "valuable") are frequent in legitimate technical prose, so
# they stay in tier 2 rather than tier 1.
AI_TIER2_WORDS = {
    "comprehensive", "crucial", "enhancing", "exhibited", "insights",
    "commendable", "notable", "paramount",
    "robust", "valuable", "vibrant", "enduring", "garner", "boast",
    "align", "emphasize", "enhance", "highlight", "key", "profound",
    "renowned", "exemplify", "seamless",
    "decisive", "decisively", "decisiveness",
    # Practitioner-reported, with no published frequency ratio (explainx.ai
    # 2026, signs 2 and 10). Each has a literal use ("unlock the mutex",
    # "customer journey"), so they stay in tier 2.
    "unlock", "elevate", "journey", "game-changer",
}

AI_TRANSITIONS = {
    "furthermore", "moreover", "notably", "consequently",
    "additionally",
}

# Kobak "common 10" — words whose aggregate frequency strongly predicts LLM use.
# Not flagged individually (too common), but their density is tracked separately.
KOBAK_COMMON_10 = {
    "across", "additionally", "comprehensive", "crucial", "enhancing",
    "exhibited", "insights", "notably", "particularly", "within",
}

AI_PHRASES = [
    "it is worth noting", "it is important to note", "in the context of",
    "plays a crucial role", "sheds light on", "paves the way",
    "remains a significant challenge", "has garnered significant attention",
    "offers a promising avenue", "it is imperative to",
    "a comprehensive understanding", "in light of the above",
    "warrants further investigation", "a growing body of",
    "in conclusion", "this underscores", "this study aims to",
    "the findings suggest", "this highlights the",
    "it is essential to", "it is crucial to",
    "a wide range of", "a broad range of",
    "plays a vital role", "plays a significant role",
    "plays a key role", "plays a pivotal role",
]

# High-signal words used for primary AI vocab density (backward-compatible)
ALL_AI_WORDS = AI_TIER1_VERBS | AI_TIER1_ADJECTIVES | AI_TIER1_NOUNS | AI_TRANSITIONS

# references/phrases.md: more than two words from the AI vocabulary lists in
# one paragraph calls for a rewrite. Tier-2 words count toward the cluster.
CLUSTER_WORDS = ALL_AI_WORDS | AI_TIER2_WORDS
BUZZWORD_CLUSTER_SIZE = 3

# One compiled alternation instead of one scan per phrase. Longest-first so an
# overlapping pair resolves to the more specific phrase.
AI_PHRASE_RE = re.compile(
    "|".join(re.escape(p) for p in sorted(AI_PHRASES, key=len, reverse=True))
)

# Sentence starters typical of AI text (Przystalski et al. 2025; multi_detector.py)
AI_SENTENCE_STARTERS = [
    "furthermore,", "moreover,", "additionally,", "consequently,",
    "in conclusion,", "it is worth noting", "it is important to note",
    "in today's", "in the modern", "in an era",
    "this highlights", "this underscores", "this showcases",
    "notably,", "specifically,", "crucially,", "importantly,",
]

# Filler phrases from the "Also cut these filler phrases" list in
# references/phrases.md. "It's worth noting" and "In today's [X]" are on that
# list too, but AI_PHRASES and AI_SENTENCE_STARTERS already flag them, so one
# phrase yields one issue. "At its core" and "at the end of the day" also have
# a literal sense ("the backup runs at the end of the day"), so only the
# comma-set discourse use counts, as with "to be clear," further down.
FILLER_PHRASE_RES = {
    "at its core": re.compile(r"\bat its core\s*,", re.IGNORECASE),
    "at the end of the day": re.compile(r"\bat the end of the day\s*,", re.IGNORECASE),
    "when it comes to": re.compile(
        r"\bwhen it comes to\b"
        r"(?!\s+(?:(?:a|an)\s+(?:stop|halt|standstill|rest|end|close)|life)\b)",
        re.IGNORECASE,
    ),
    "in a world where": re.compile(r"\bin a world where\b", re.IGNORECASE),
    "the reality is": re.compile(r"\bthe reality is\b", re.IGNORECASE),
}

# --- Model-era signature markers ---
# Rare but highly diagnostic tics. Measured at 19.5 hits per 100k words on
# Opus 5 (~0.2/1000), far below the >10/1000 AI-vocabulary density flag, so
# these are counted by occurrence instead of density.
# Sources: github.com/anthropics/claude-code/issues/53454,
# reddit.com/r/ClaudeAI/comments/1tob6q5, jola.dev "how to stop Claude from
# saying load-bearing".
_APO = "[\u2019']"

SIGNATURE_MARKERS = {
    "load-bearing": r"\bload[-\s]bearing\b",
    "honest take": rf"\bhonest\s+(?:take|truth)\b",
    "not nothing": r"\bnot nothing\b",
    "sit with that": r"\bsit with (?:that|it|this)\b",
    "doing a lot of work": r"\bdoing a lot of (?:the )?work\b",
    # Only the abstract/metaphorical use. A bare `seam` match fires on coal
    # seams, weld seams, sewing seams and seam carving, which are ordinary
    # domain nouns, so the collocation is required.
    "seam": r"\b(?:load[-\s]bearing|structural|conceptual|architectural)\s+seams?\b"
            r"|\bseams?\s+(?:of|in)\s+the\s+(?:argument|design|abstraction|reasoning)\b",
}

SIGNATURE_MARKER_RES = {
    label: re.compile(pattern, re.IGNORECASE)
    for label, pattern in SIGNATURE_MARKERS.items()
}

# Negation-then-correction frames. Restricted to copular constructions so
# ordinary negation ("I did not fix it") is not swept up.
# Corroborated by Wikipedia:Signs_of_AI_writing ("parallel constructions
# involving not, but, or however") and Hollis Robbins ("it's not just X, but Y").
NEGATIVE_PARALLELISM_RES = [
    re.compile(rf"\bnot just\b[^.!?]*?\b(?:but|it{_APO}?s)\b", re.IGNORECASE),
    re.compile(r"\bnot only\b[^.!?]*?\bbut\b", re.IGNORECASE),
    re.compile(
        rf"\b(?:is|was|are|were|it{_APO}s|that{_APO}s|there{_APO}s)\s+not\b"
        rf"[^.!?]*?,\s*(?:it|that|they|there){_APO}?s\b",
        re.IGNORECASE,
    ),
    re.compile(
        rf"\b(?:is|are|was|were|does|did|do)n{_APO}t\b"
        rf"[^.!?]*?,\s*(?:it|that|they){_APO}?s\b",
        re.IGNORECASE,
    ),
    re.compile(rf"\bthat{_APO}?s not nothing\b", re.IGNORECASE),
    # "but" must introduce an alternative predicate, not a new clause.
    # Excluding a following subject pronoun keeps concessive uses out:
    # "The build is not reproducible but we ship it anyway."
    re.compile(
        r"\b(?:is|was|are|were)\s+not\s+(?:a|an|the)?\s*[^.!?,]*?\bbut\s+"
        r"(?!we\b|i\b|they\b|he\b|she\b|you\b|it\b|that\b|this\b|there\b)",
        re.IGNORECASE,
    ),
]

# Defensive negation tails: a finished clause followed by a denial of a weaker
# claim the reader never made ("asserts elapsed time, not merely that an error
# came back"). Distinct from NEGATIVE_PARALLELISM_RES, which needs a "but"/"it's"
# alternative to complete the frame; here the denial stands alone. Sentences
# already claimed by negative parallelism are skipped in _generate_findings, so
# a "not X, but Y" frame is reported once. Doing that in control flow rather
# than a regex lookahead keeps the match independent of embedded periods, which
# the sentence splitter leaves inside a sentence ("not merely a v3.5 warning").
DEFENSIVE_NEGATION_RES = [
    re.compile(
        r",\s*(?:and\s+)?not\s+(?:merely|just|only|simply)\b",
        re.IGNORECASE,
    ),
    # The optional article owns its trailing whitespace. Writing it as
    # `(?:a|an|the)?\s*` after `not\s+` lets two quantifiers match the same
    # spaces, which backtracks quadratically on a long whitespace run
    # (8.2s on 20k spaces, measured).
    re.compile(
        r",\s*not\s+(?:(?:an?|the)\s+)?"
        r"(?:decorative|optional|cosmetic|throwaway|nicety|smoke test)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r",\s*not\s+(?:(?:an?|the)\s+)?"
        r"(?:complete|full|whole|final|entire|only)\b",
        re.IGNORECASE,
    ),
]

# Validation openers. Sycophancy is a documented RLHF artifact: preference
# models favour responses matching the user's view (arXiv:2310.13548).
SYCOPHANCY_RES = [
    re.compile(
        rf"^you(?:{_APO}re|\s+are)\s+"
        r"(?:absolutely|completely|totally|so|entirely)\s+right",
        re.IGNORECASE,
    ),
    # Restricted to speech-act verbs. A bare `right to \w+` also matches
    # "You're right to left of the divider".
    re.compile(
        rf"^you(?:{_APO}re|\s+are)\s+right\s+to\s+"
        r"(?:call|point|push|question|flag|raise|challenge|note|highlight)\b",
        re.IGNORECASE,
    ),
    re.compile(r"^(?:great|excellent|good|fair|sharp)\s+(?:question|point|catch)",
               re.IGNORECASE),
    re.compile(
        rf"^(?:that|this){_APO}?s\s+(?:a\s+)?(?:sharp|great|excellent|really good)\s+"
        r"(?:insight|point|question|catch|observation)",
        re.IGNORECASE,
    ),
]

# Metadiscourse preamble before the actual content. Hyland's (2005) frame
# markers and code glosses; LLM text is skewed toward interactive metadiscourse
# (Jiang & Hyland, ESP 2025).
THROAT_CLEARING_RES = [
    re.compile(r"\blet me be (?:honest|clear|direct|blunt)\b", re.IGNORECASE),
    re.compile(r"\bi need to be (?:\w+\s+)?honest\b", re.IGNORECASE),
    # The discourse-marker use is punctuated. Without the trailing comma or
    # colon this also matches "clear-headed", "to be fair to him", and
    # "designed to be fair", which are ordinary prose.
    re.compile(r"\bto be (?:clear|honest|fair|blunt)\s*[,:]", re.IGNORECASE),
    re.compile(rf"\bhere{_APO}s the thing\b", re.IGNORECASE),
    re.compile(rf"\blet{_APO}s unpack\b", re.IGNORECASE),
    re.compile(rf"\bi{_APO}ll be honest\b", re.IGNORECASE),
    re.compile(r"\bi will give it to you straight\b", re.IGNORECASE),
]

# Importance-inflation frames built on "decisive"/"decisively", where an
# ordinary fact is upgraded into a turning point. Matched as collocations
# because the bare adjective is ordinary in military, sports and election
# prose ("a decisive victory"). See references/phrases.md for the frame list,
# the rewrites and the sources.
DECISIVENESS_RES = [
    re.compile(r"\b(?:prove[sd]?|proven|proving)\s+(?:to be\s+)?decisive\b",
               re.IGNORECASE),
    re.compile(r"\b(?:is|are|was|were)\s+decisive\s+in\b", re.IGNORECASE),
    re.compile(r"\bplay(?:s|ed|ing)?\s+(?:a|the)\s+decisive\s+role\b",
               re.IGNORECASE),
    re.compile(
        r"\b(?:a|the|this|that|its)\s+decisive\s+"
        r"(?:factor|moment|shift|step|turning\s+point|advantage|edge|break)\b",
        re.IGNORECASE,
    ),
    re.compile(r"\bdecisive\s+action\b", re.IGNORECASE),
    re.compile(
        r"\b(?:acts?|acted|acting|moves?|moved|moving|responds?|responded|"
        r"responding|intervenes?|intervened|intervening|leads?|led|leading)"
        r"\s+decisively\b",
        re.IGNORECASE,
    ),
]

# Claims credited to an unnamed authority. Wikipedia's Manual of Style lists
# these as unsupported attributions ("research has shown", "many scholars
# state", "it is widely thought"), and its Signs of AI writing page names the
# same move in LLM text ("Experts argue", "Industry reports"). Matched on the
# _phrase_form of a sentence, so "it's widely believed" counts.
UNSOURCED_ATTRIBUTION_RES = [
    re.compile(
        r"\b(?:(?:many|most|some|several|numerous|multiple|recent|independent)\s+)?"
        r"(?:studies|research|surveys|experts|scientists|researchers|scholars|"
        r"analysts|observers|critics|evidence|industry\s+reports)\s+"
        r"(?:show|shows|showed|have\s+shown|has\s+shown|suggest|suggests|"
        r"indicate|indicates|find|finds|found|have\s+found|confirm|confirms|"
        r"prove|proves|demonstrate|demonstrates|agree|agrees|argue|argues|say|"
        r"says|believe|believes|claim|claims|warn|warns|note|notes|noted|point\s+to|points\s+to)\b"
    ),
    re.compile(
        r"\b(?:many|most|some)\s+(?:people|developers|engineers|users|teams|"
        r"companies|organizations)\s+(?:say|believe|think|feel|agree|claim)\b"
    ),
    re.compile(
        r"\bit\s+is\s+(?:widely|generally|commonly|often|broadly|largely)\s+"
        r"(?:believed|accepted|known|thought|agreed|said|recognized|recognised|"
        r"acknowledged|reported|regarded|considered)\b"
    ),
    re.compile(
        r"\b(?:is|are|was|were)\s+widely\s+(?:regarded|considered|seen|viewed|"
        r"recognized|recognised)\s+as\b"
    ),
    re.compile(
        r"\baccording\s+to\s+(?:(?:many|most|some|several|recent)\s+)?"
        r"(?:experts|studies|research|researchers|scientists|analysts|sources)\b"
    ),
]

# A determiner, number or possessive right before the match names whose
# research it is: "our research shows", "the two studies found", "Google's
# researchers found". Checked against the text before the match.
OWNED_ATTRIBUTION_RE = re.compile(
    r"(?:\b(?:the|our|this|these|those|their|his|her|its|my|your|both|two|"
    r"three|four|five|\d+)|\w+'s)\s+(?:[\w-]+\s+)?$"
)

# A trend told with an intensifier instead of a number ("has significantly
# increased"), or a time frame with no dates ("in recent years"). Any digit
# in the sentence exempts it.
_TREND_ADVERB = (
    r"(?:significantly|dramatically|substantially|considerably|drastically|"
    r"sharply|rapidly|greatly|exponentially|massively)"
)
_TREND_VERB = (
    r"(?:increase[sd]?|increasing|decrease[sd]?|decreasing|gr[eo]w(?:s|n|ing)?|"
    r"r[io]se[ns]?|rising|decline[sd]?|declining|f[ae]ll(?:s|en|ing)?|"
    r"improve[sd]?|improving|drop(?:s|ped|ping)?|surge[sd]?|surging|"
    r"reduce[sd]?|reducing|accelerate[sd]?|accelerating|expand(?:s|ed|ing)?)"
)
UNQUANTIFIED_TREND_RES = [
    re.compile(rf"\b{_TREND_ADVERB}\s+{_TREND_VERB}\b"),
    re.compile(rf"\b{_TREND_VERB}\s+{_TREND_ADVERB}\b"),
    re.compile(
        r"\b(?:in\s+recent\s+(?:years|months|decades)|over\s+the\s+(?:past|last)\s+"
        r"(?:few|several|couple\s+of)\s+(?:years|months|decades))\b"
    ),
]

# Frames that restate instead of adding: a closing recap opener ("In
# summary,") and an opening preview that promises factors without naming
# them ("there are several key factors to consider"). "In conclusion," stays
# with AI_SENTENCE_STARTERS so one phrase yields one issue. "Overall," and
# "Ultimately," also mark an aggregate or a last step ("Overall, latency fell
# 30%"), so they are left out. Both match a _phrase_form.
RECAP_OPENER_RE = re.compile(
    r"^(?:in\s+summary|to\s+summari[sz]e|to\s+sum\s+up|in\s+short|all\s+in\s+all|"
    r"in\s+a\s+nutshell|in\s+essence|to\s+recap|summing\s+up)\s*[,:]"
)
PREVIEW_FRAME_RE = re.compile(
    r"\bthere\s+are\s+(?:several|many|a\s+few|a\s+number\s+of|various|numerous|"
    r"multiple|some)\s+(?:(?:key|important|crucial|main|major|critical)\s+)?"
    r"(?:factors|things|considerations|aspects|points|elements|reasons|ways|"
    r"issues|challenges)\s+(?:to\s+(?:consider|keep\s+in\s+mind|be\s+aware\s+of|"
    r"bear\s+in\s+mind|think\s+about|note)|worth\s+(?:considering|noting|"
    r"mentioning)|at\s+play|that\s+come\s+into\s+play)\b"
)

# Hedge words from "Hedge words to watch" in references/structures.md. Two in
# one sentence are a hedge stack. A test keeps the two lists in sync. Matched
# on a _phrase_form, so "it's likely that" counts.
HEDGE_WORD_RE = re.compile(
    r"\b(?:may|might|could|possibly|potentially|perhaps|arguably|typically|"
    r"often|generally|tends?\s+to|in\s+some\s+cases|it\s+is\s+possible\s+that|"
    r"it\s+is\s+likely\s+that|to\s+some\s+extent|more\s+or\s+less)\b"
)

# Paragraph hedges qualify a stretch of text instead of one claim. One is
# fine. Two or more in a paragraph hedge its start, middle and end.
# Wikipedia's Signs of AI writing names "important to note" as an LLM
# disclaimer, and its Manual of Style lists "it should be noted" and "of
# course" as editorializing. "That said" needs its comma, so a relative clause
# ("anyone that said otherwise") stays out, and "change of course" and
# "matter of course" are literal. Matched on a _phrase_form.
PARAGRAPH_HEDGE_RE = re.compile(
    r"\b(?:it\s+is\s+(?:important|crucial|essential)\s+to\s+(?:note|remember|"
    r"keep\s+in\s+mind|mention|recognize|acknowledge)"
    r"|it\s+is\s+worth\s+(?:noting|remembering|mentioning|pointing\s+out)"
    r"|it\s+should\s+be\s+noted"
    r"|that\s+said(?=\s*,)|having\s+said\s+that|that\s+being\s+said|with\s+that\s+said"
    r"|(?<!change\s)(?<!matter\s)of\s+course"
    r"|(?:is|isn't|is\s+not)\s+(?:the\s+)?(?:whole|full|complete|entire)\s+"
    r"(?:picture|story))\b"
)

# A dramatic verb where a plain one says the same: "unveiled" for "showed",
# "drew 100 votes" for "got 100 votes". Paul Graham reported the pattern, and
# explainx.ai (2026) collects his examples. No frequency study exists, so
# these are prompts to check. "Serves as", "stands as" and "functions as"
# for "is" come from Wikipedia's Signs of AI writing (avoidance of basic
# copulatives). "Forge",
# "deliver" and "draw" have ordinary senses, so they match only in the frames
# below. Words already in the AI vocabulary lists ("showcase", "garner",
# "boast", "spearhead", "elevate") stay there. Matched on a _phrase_form.
INFLATED_VERB_RES = [
    (re.compile(r"\bunveil(?:s|ed|ing)?\b"), '"showed", "released" or "announced"'),
    (
        re.compile(
            r"\bforg(?:e|es|ed|ing)\s+(?:(?:a|an|the|new|strong|strategic|close|"
            r"lasting|deep)\s+)*(?:partnerships?|alliances?|deals?|relationships?|"
            r"ties|bonds?|connections?|path)\b"
        ),
        '"made", "signed" or "built"',
    ),
    (
        re.compile(
            r"\bdeliver(?:s|ed|ing)?\s+(?:(?:a|an|the|his|her|their|our|its)\s+)?"
            r"(?:[\w-]+\s+)?(?:keynotes?|talks?|speech(?:es)?|presentations?|lectures?)\b"
        ),
        '"gave"',
    ),
    (
        re.compile(
            r"\bdr(?:ew|aws?|awing|awn)\s+(?:(?:over|more\s+than|nearly|almost|about|"
            r"around|roughly|some)\s+)?[\d,.]+k?\s+(?:votes|upvotes|visitors|views|"
            r"attendees|sign-?ups|users|comments|responses|downloads|stars)\b"
        ),
        '"got"',
    ),
    (
        re.compile(
            r"\b(?:serves|served|serving|stands|stood|functions|functioned|"
            r"functioning)\s+as\s+(?:a|an|the)\b"
        ),
        '"is"',
    ),
    (re.compile(r"\bskyrocket(?:s|ed|ing)?\b"), '"rose" with the number'),
    (re.compile(r"\bunleash(?:es|ed|ing)?\b"), '"released" or "used"'),
    (re.compile(r"\bsupercharg(?:e|es|ed|ing)\b"), '"speeds up" with the number'),
]

# Claims that a topic shaped a discussion, debate or reflection, with no
# participant named. Wikipedia's Signs of AI writing lists them under
# WP:ITSHAPESDISCUSSIONS. A citation in the sentence exempts it. Matched on a
# _phrase_form.
_DISCUSSION = r"(?:conversations?|discussions?|debates?|discourse|dialogue|reflection)"
DISCUSSION_CLAIM_RES = [
    re.compile(
        r"\bshap(?:e|es|ed|ing)\s+(?:the\s+)?(?:\w+\s+)?" + _DISCUSSION
        + r"\s+(?:about|around|on|over|of)\b"
    ),
    re.compile(
        r"\b(?:generat|spark|prompt|fuel|ignit|stimulat|provok)(?:e|es|ed|ing|s)?\s+"
        r"(?:(?:a|an|the|much|considerable|significant|broader|wider|ongoing|public|"
        r"further|renewed|lively|intense)\s+)*" + _DISCUSSION + r"\b"
    ),
    re.compile(
        r"\brais(?:e|es|ed|ing)\s+(?:\w+\s+)?(?:philosophical|broader|wider|ethical|"
        r"profound|existential|fundamental|deeper)\s+questions\b"
    ),
    re.compile(
        r"\bcontribut(?:e|es|ed|ing)\s+to\s+(?:the\s+)?(?:wider|broader|ongoing|larger|"
        r"public)\s+" + _DISCUSSION + r"\b"
    ),
    re.compile(
        r"\bremain(?:s|ed|ing)?\s+(?:a\s+)?part\s+of\s+(?:the\s+)?(?:\w+\s+)?"
        + _DISCUSSION + r"\b"
    ),
]

# "Forms part of the wider ..." ties a fact to a larger whole without saying
# how. Wikipedia's Signs of AI writing lists it under superficial analyses.
WIDER_WHOLE_RE = re.compile(r"\bforms?\s+part\s+of\s+(?:the|a)\s+(?:wider|broader|larger)\b")

# Chat leftovers in a deliverable. Sign-offs offer more help or hope the text
# helped. Wikipedia's Signs of AI writing lists them under collaborative
# communication. Only the last paragraph counts, because "Let me know if you
# need the logs" can be an ordinary request mid-email. Matched on a
# _phrase_form.
SIGN_OFF_RE = re.compile(
    r"\b(?:i\s+hope\s+(?:this|that|it)\s+helps|hope\s+(?:this|that)\s+helps|"
    r"let\s+me\s+know\s+if\s+you\s+(?:have|need|want|would\s+like|'d\s+like)|"
    r"feel\s+free\s+to\s+(?:ask|reach\s+out|let\s+me\s+know)|"
    r"would\s+you\s+like\s+me\s+to|do\s+you\s+want\s+me\s+to|"
    r"if\s+you\s+have\s+any\s+(?:other\s+|further\s+|more\s+)?questions|"
    r"is\s+there\s+anything\s+else|happy\s+to\s+help)\b"
)

# Knowledge-cutoff and source disclaimers. Wikipedia's Signs of AI writing
# lists "based on available information" and "While specific details are
# limited" among hedging disclaimers. Matched anywhere on a _phrase_form.
CUTOFF_DISCLAIMER_RE = re.compile(
    r"\b(?:as\s+of\s+my\s+(?:last\s+)?(?:knowledge\s+)?(?:update|cutoff|cut-off|training)|"
    r"my\s+(?:knowledge\s+cutoff|knowledge\s+cut-off|training\s+data)|"
    r"based\s+on\s+(?:the\s+)?(?:available|my)\s+(?:information|knowledge|data)|"
    r"i\s+(?:do\s+not|don't|cannot|can't)\s+(?:have\s+)?(?:access\s+to\s+)?"
    r"(?:real-time|current|up-to-date|live)\s+(?:information|data)|"
    r"as\s+an\s+ai\s+(?:language\s+)?(?:model|assistant)|as\s+an\s+ai(?=\s*,)|"
    r"while\s+specific\s+details\s+are\s+(?:limited|scarce))\b"
)

# Notability told through media coverage or an online presence instead of
# what happened. Wikipedia's Signs of AI writing lists both under undue
# emphasis on notability, and online presence as its own tell since
# November 2026. Matched on a _phrase_form.
_COVERAGE_ADJ = (
    r"(?:(?:significant|widespread|extensive|considerable|wide|broad|national|"
    r"international|regional|independent|media|mainstream|positive|critical)\s+)*"
)
MEDIA_COVERAGE_RES = [
    re.compile(
        r"\b(?:has|have|had)\s+been\s+(?:featured|covered|profiled|highlighted|reported)\s+"
        r"(?:in|by)\s+(?:(?:various|numerous|several|multiple|many|major|leading|national|"
        r"international|regional|prominent|mainstream|independent)\s+)+"
        r"(?:media|outlets|publications|news\s+outlets|press|newspapers)\b"
    ),
    re.compile(
        r"\b(?:received|receives|garnered|garners|attracted|attracts|drew|gained)\s+"
        + _COVERAGE_ADJ + r"(?:media\s+)?(?:coverage|attention|press)\b"
    ),
    re.compile(r"\b(?:independent|regional|national|international)\s+media\s+coverage\b"),
    re.compile(r"\bfeatured\s+in\s+(?:outlets|publications|media|newspapers)\s+such\s+as\b"),
]
ONLINE_PRESENCE_RE = re.compile(
    r"\b(?:(?:an?\s+)?(?:active|strong|robust|significant|growing|vibrant|large|"
    r"notable|prominent)\s+(?:online|digital|social\s+media|web)\s+presence|"
    r"social\s+media\s+presence)\b"
)

LONG_SENTENCE_WORDS = 25
SUBJECT_VERB_GAP = 10
# English prose is about half function words ("the", "of", "and"), measured
# with spaCy's English stop list: a median of 0.51 over 88 English markdown
# files, 0.13 for the lowest, a table-heavy reference page. German prose
# scores 0.03 to 0.04. Below the floor the text is reported as not English.
# Short texts vary too much to tell.
ENGLISH_STOPWORD_FLOOR = 0.10
ENGLISH_CHECK_MIN_WORDS = 30
NOMINALIZATION_SUFFIXES = (
    "tion", "sion", "ment", "ance", "ence", "ity", "ness",
)
# Suffix matches that are ordinary nouns, not hidden verbs.
NOMINALIZATION_EXCLUDE = {"sentence", "section", "reference", "evidence"}

# Every entry appears in at least one fetched list, marked per line:
# PL  = plainlanguage.gov "Simple Words and Phrases", archived 2016-12-23:
#       https://web.archive.org/web/20161223073724/http://www.plainlanguage.gov/howto/wordsuggestions/simplewords.cfm
# PEC = Plain English Campaign "The A to Z of alternative words" (2001), archived 2020-01-09:
#       https://web.archive.org/web/20200109034429/http://www.plainenglish.co.uk/files/alternative.pdf
# Words already in ALL_AI_WORDS stay out, so one word yields one issue.
PLAIN_SWAPS = {
    "utilize": "use",  # PL; PEC "utilise"
    "utilization": "use",  # PL; PEC "utilisation"
    "in order to": "to",  # PL
    "due to the fact that": "because",  # PL "due to, since"; PEC "due to the fact of": because
    "prior to": "before",  # PL, PEC
    "subsequent to": "after",  # PEC
    "provide": "give",  # PL, PEC
    "purchase": "buy",  # PL, PEC
    "obtain": "get",  # PEC
    "commence": "start",  # PL, PEC
    "terminate": "end",  # PL, PEC
    "assist": "help",  # PL; PEC "assistance"
    "attempt": "try",  # PL, PEC
    "approximately": "about",  # PEC
    "sufficient": "enough",  # PL, PEC
    "numerous": "many",  # PL, PEC
    "initial": "first",  # PL
    "additional": "more",  # PL, PEC
    "modify": "change",  # PL; PEC "modification"
    "demonstrate": "show",  # PL, PEC
    "indicate": "show",  # PL, PEC
    "regarding": "about",  # PL, PEC
    "concerning": "about",  # PL, PEC
    "therefore": "so",  # PL
    "nevertheless": "but",  # PEC
    "however": "but",  # PL
    "facilitate": "help",  # PL, PEC
    "implement": "do",  # PEC "carry out, do"; PL "carry out, start"
    "objective": "goal",  # PL, PEC
    "requirement": "need",  # PL; PEC "requirements"
    "immediately": "now",  # PEC "at once, now"; PL "at once"
    "currently": "now",  # PL, PEC
    "frequently": "often",  # PL, PEC
    "persons": "people",  # PEC
    "reside": "live",  # PL, PEC
    "retain": "keep",  # PL, PEC
    "perform": "do",  # PL, PEC
    "establish": "set up",  # PL, PEC
    "finalize": "finish",  # PL; PEC "finalise"
    "equivalent": "equal",  # PEC
}
PLAIN_SINGLE_WORDS = {word for word in PLAIN_SWAPS if " " not in word}
# Swaps with a common sense the suggestion misreads: "implement an
# interface" is not "do an interface", "however you configure it" is not
# "but". Like tier-2 words, these are reported only next to another issue in
# the same sentence. "Provide" stays flagged alone: the real before/after
# pair 2 in the tests relies on it.
PLAIN_SWAPS_IN_CLUSTERS = {"implement", "however", "currently"}
PLAIN_PHRASE_RES = {
    phrase: re.compile(rf"\b{re.escape(phrase)}\b", re.IGNORECASE)
    for phrase in PLAIN_SWAPS if " " in phrase
}
# A heading is a label, not a sentence: only word-choice issues apply to it.
HEADING_ISSUE_PREFIXES = (
    "AI-overused words", "AI-typical phrase", "Signature LLM marker",
    "Throat-clearing", "Importance inflation",
)
# A sentence that ends in ", not X" after the claim is complete. Reported as a
# question: the alternative stays when the reader might assume it.
CONTRAST_TAIL_RE = re.compile(r",\s*(?:and\s+)?not\s+[^,;:.!?]{1,60}[.!?]?\s*$", re.IGNORECASE)


def _paragraph_hedge_issues(phrase_forms: list[str], paragraph_ids: list[int]) -> dict[int, str]:
    """Report each paragraph with two or more paragraph hedges once.

    The issue goes to the sentence holding the second hedge and lists every
    hedge in the paragraph.
    """
    by_paragraph: dict[int, list[tuple[int, str]]] = {}
    for idx, form in enumerate(phrase_forms):
        for hit in PARAGRAPH_HEDGE_RE.findall(form):
            by_paragraph.setdefault(paragraph_ids[idx], []).append((idx, " ".join(hit.split())))
    issues = {}
    for hits in by_paragraph.values():
        if len(hits) >= 2:
            names = ", ".join(f'"{hit}"' for _, hit in hits)
            issues[hits[1][0]] = f"Paragraph hedge stack: {names}: keep one at most"
    return issues


def _lexicon_entry(word: str, spacy_lemmas: dict, lexicon: set[str]) -> str | None:
    """The lexicon entry a word matches, by the same rules as _lexicon_hit."""
    for candidate in (word, spacy_lemmas.get(word), _lemmatize_fallback(word, lexicon)):
        if candidate in lexicon:
            return candidate
    return None


def _buzzword_cluster_issues(
    sentence_words: list[list[str]], spacy_lemmas: dict, paragraph_ids: list[int],
) -> dict[int, str]:
    """Report each paragraph with BUZZWORD_CLUSTER_SIZE different AI-list words once.

    The issue goes to the sentence holding the word that completes the
    cluster. Distinct entries count, so "the key ... each key" is one word.
    """
    found: dict[int, list[str]] = {}
    issues = {}
    for idx, words in enumerate(sentence_words):
        entries = found.setdefault(paragraph_ids[idx], [])
        already_reported = len(entries) >= BUZZWORD_CLUSTER_SIZE
        for word in words:
            entry = _lexicon_entry(word, spacy_lemmas, CLUSTER_WORDS)
            if entry and entry not in entries:
                entries.append(entry)
        if not already_reported and len(entries) >= BUZZWORD_CLUSTER_SIZE:
            issues[idx] = (
                f"Buzzword cluster: {', '.join(entries)}: "
                f"rewrite the paragraph in plain words"
            )
    return issues


def _lemmatize_fallback(word: str, lexicon: set[str]) -> str:
    """Suffix-strip a word to a lexicon entry; backs up spaCy lemmas."""
    if word.endswith("ing") and len(word) > 5:
        base = word[:-3]
        if base + "e" in lexicon:
            return base + "e"
        if base in lexicon:
            return base
    if word.endswith("es") and len(word) > 4:
        if word[:-2] in lexicon:
            return word[:-2]
        if word[:-1] in lexicon:
            return word[:-1]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        if word[:-1] in lexicon:
            return word[:-1]
    if word.endswith("ed") and len(word) > 4:
        if word[:-2] in lexicon:
            return word[:-2]
        if word[:-1] in lexicon:
            return word[:-1]
        if word[:-2] + "e" in lexicon:
            return word[:-2] + "e"
    return word


def _plain_base(word: str, lemma: str) -> str | None:
    if lemma in PLAIN_SINGLE_WORDS:
        return lemma
    base = _lemmatize_fallback(word, PLAIN_SINGLE_WORDS)
    return base if base in PLAIN_SINGLE_WORDS else None


def _plain_swap_hits(sent: str, tokens: list) -> list[tuple[str, str, str]]:
    """(text as written, plain swap, PLAIN_SWAPS key) for each hit."""
    hits = []
    occupied = []
    for phrase, pattern in PLAIN_PHRASE_RES.items():
        for match in pattern.finditer(sent):
            hits.append((match.group(0), PLAIN_SWAPS[phrase], phrase))
            occupied.append(match.span())

    token_items = [
        (tok.text, tok.lower_, tok.lemma_.lower(), tok.idx, tok.idx + len(tok.text))
        for tok in tokens
        if not tok.is_punct and not tok.is_space
    ]
    sent_start = min((tok.idx for tok in tokens), default=0)

    for surface, lower, lemma, start, end in token_items:
        local = (start - sent_start, end - sent_start)
        if any(local[0] >= span[0] and local[1] <= span[1] for span in occupied):
            continue
        base = _plain_base(lower, lemma)
        if base:
            hits.append((surface, PLAIN_SWAPS[base], base))
    return hits


def _is_nominalization(token) -> bool:
    word = token.text.lower().strip("'")
    if token.pos_ != "NOUN" or token.lemma_.lower() in NOMINALIZATION_EXCLUDE:
        return False
    return any(
        word.endswith(suffix) or word.endswith(suffix + "s")
        for suffix in NOMINALIZATION_SUFFIXES
    )


def _compute_nominalization_density(sentence_tokens: list[list], word_count: int) -> float:
    if word_count == 0:
        return 0.0
    count = sum(1 for tokens in sentence_tokens for tok in tokens if _is_nominalization(tok))
    return round(count / word_count * 1000, 2)


def _subject_verb_gaps(tokens: list) -> list[tuple[str, str, int]]:
    """(subject, verb, distance) for subjects SUBJECT_VERB_GAP or more words from their verb.

    Distance counts words as in "10 words apart", like readcheck: only tokens
    with a letter or digit, so masked code, spaces and markdown symbols add nothing.
    """
    clean = word_tokens(tokens)
    positions = {tok.i: idx for idx, tok in enumerate(clean)}
    gaps = []
    for tok in clean:
        if tok.dep_ not in ("nsubj", "nsubjpass"):
            continue
        head = tok.head
        if head.i not in positions or head.pos_ not in ("VERB", "AUX"):
            continue
        distance = abs(positions[head.i] - positions[tok.i])
        if distance < SUBJECT_VERB_GAP:
            continue
        low, high = sorted((tok.i, head.i))
        if any(t.text in CLAUSE_BREAKS for t in tokens if low < t.i < high):
            continue
        gaps.append((shown_token(tok), shown_token(head), distance))
    return gaps


def _language_check(words: list[str]) -> tuple[float, str | None]:
    """Share of English stop words, and a warning when the text is not English.

    Every word list and detector here is English, so other languages would
    otherwise come back with no findings and look clean.
    """
    from spacy.lang.en.stop_words import STOP_WORDS

    if not words:
        return 0.0, None
    share = stopword_share(words, STOP_WORDS)
    if len(words) >= ENGLISH_CHECK_MIN_WORDS and share < ENGLISH_STOPWORD_FLOOR:
        return share, (
            f"The text does not look like English ({share:.0%} English function "
            f"words). The analyzer checks English and German only (--lang de for German), "
            f"so no findings here does not mean the text is clean."
        )
    return share, None


def _coordination_lengths(tokens: list) -> list[int]:
    """Item counts of the coordinations in one sentence, two items or more.

    A coordination is a head token plus its chain of `conj` children, the way
    spaCy parses "fast, reliable, and secure". A head with a subordinator ("If
    it fails, retry and log") joins clauses, not list items, so it is skipped.
    """
    in_sentence = {tok.i for tok in tokens}
    lengths = []
    for tok in tokens:
        if tok.dep_ == "conj" or any(child.dep_ == "mark" for child in tok.children):
            continue
        count, frontier = 1, [tok]
        while frontier:
            for child in frontier.pop().children:
                if child.dep_ == "conj" and child.i in in_sentence:
                    count += 1
                    frontier.append(child)
        if count >= 2:
            lengths.append(count)
    return lengths


NOUN_STACK_NOUNS = 3


def _stack_word(tok) -> bool:
    return tok.pos_ in ("NOUN", "PROPN") and any(ch.isalpha() for ch in tok.text) and not is_placeholder(tok)


def _common_noun(tok) -> bool:
    """A noun that counts toward a stack. A capital after the first letter marks
    a product name ("PostgreSQL", "OpenAPI"), which the small model often tags
    NOUN. Acronyms in capitals ("API", "URL") still count."""
    rest = tok.text[1:]
    return tok.pos_ == "NOUN" and (rest == rest.lower() or tok.text.isupper())


def _noun_stacks(tokens: list) -> list[str]:
    """Phrases of three or more common nouns that modify one head noun.

    Ported from abossard/stop-slop's readcheck (MIT), after Clark, Martin &
    Mahowald 2026. Proper nouns stay in the phrase but don't count, so a product
    name before a noun is not a stack, and two nouns joined by a hyphen count
    as one. Filters drop the parser's usual mistakes. Only words with a letter
    count, so "## Option" is no stack. The nouns must stand next to each other,
    so a masked code span can't join them. The head must not be the root of the
    sentence, and the sentence must keep a verb outside the phrase. Otherwise the
    parser most likely read a verb as a noun, as in "Track tenant deployments"
    or "the dev server defeats". Headings and labels drop out for the same reason.
    """
    in_sentence = {tok.i for tok in tokens}
    stacks = []
    for tok in tokens:
        if not _stack_word(tok) or tok.dep_ == "compound":
            continue
        chain, frontier = [tok], [tok]
        while frontier:
            for child in frontier.pop().children:
                if child.dep_ == "compound" and _stack_word(child) and child.i in in_sentence:
                    chain.append(child)
                    frontier.append(child)
        members = {member.i for member in chain}
        doc = tok.doc
        if any(i not in members and doc[i].text != "-" for i in range(min(members), max(members) + 1)):
            continue
        hyphen_joins = sum(1 for i in members if i + 2 in members and doc[i + 1].text == "-")
        if sum(_common_noun(member) for member in chain) - hyphen_joins < NOUN_STACK_NOUNS:
            continue
        if tok.dep_ == "ROOT" or not any(t.pos_ in ("VERB", "AUX") and t.i not in members for t in tokens):
            continue
        stacks.append(doc[min(members):max(members) + 1].text)
    return stacks


# Verbs that need a person or an animal as subject (Clark, Martin & Mahowald
# 2026, construction 2). readcheck's list, extended. Left out are verbs that
# engineers use literally of software (ignore, expect, refuse, know, see,
# decide, learn, kill, sleep, die, live, hide, argue) and "deserve", which
# takes things in ordinary English ("a concept that deserves its own type").
HUMAN_VERBS = {
    "eat", "swallow", "bite", "chew", "digest", "choke", "devour", "gobble", "starve",
    "think", "believe", "understand", "misunderstand", "remember", "forget", "realize",
    "wonder", "doubt", "trust", "imagine", "suspect", "assume",
    "hope", "wish", "want", "prefer", "love", "hate", "fear", "worry", "care", "enjoy",
    "dislike", "regret", "panic", "dread",
    "promise", "admit", "confess", "pretend", "apologize", "forgive", "insist",
    "complain", "beg", "scream", "shout", "cry", "whisper", "lie", "cheat", "steal",
    "fight", "sneak", "lurk", "haunt", "breathe",
}
THING_PRONOUNS = {"it", "this", "that", "these", "those", "which"}
# Nouns for people, and for agents and clients that act for people.
PERSON_NOUNS = {
    "user", "person", "people", "team", "developer", "engineer", "reader", "writer",
    "author", "maintainer", "reviewer", "customer", "admin", "administrator", "operator",
    "owner", "member", "student", "teacher", "colleague", "human", "man", "woman",
    "child", "kid", "everyone", "anyone", "someone", "nobody", "folk", "guy",
    "agent", "subagent", "assistant", "client", "manager", "lead", "partner", "staff",
    "employee", "caregiver", "resident", "patient", "doctor", "nurse", "tester", "contributor",
    "caller",
}


def _human_verbs_on_things(tokens: list) -> list[tuple[str, str]]:
    """(subject, verb) where a thing is the subject of a verb that needs a person.

    Ported from abossard/stop-slop's readcheck (MIT) with longer lists:
    "`is_file()` swallows that", "the docstring promises". A pronoun counts as
    a thing only when it is it, this, that, these, those or which.
    """
    found = []
    for tok in tokens:
        verb = tok.head
        if tok.dep_ != "nsubj" or verb.pos_ != "VERB" or tok.i > verb.i or verb.lemma_.lower() not in HUMAN_VERBS:
            continue
        lower = tok.lower_
        thing = (
            lower in THING_PRONOUNS
            or is_placeholder(tok)
            or (tok.pos_ == "NOUN" and tok.lemma_.lower() not in PERSON_NOUNS)
        )
        if thing:
            found.append((shown_token(tok), verb.text))
    return found


RELATIVIZER_TAGS = {"WDT", "WP"}
FINITE_TAGS = {"VBD", "VBP", "VBZ", "MD"}
# "the way it works" and "the day we met" drop "that" without an object gap.
ADVERBIAL_HEADS = {"way", "time", "reason", "moment", "day", "place", "year", "minute", "second", "point"}


def _clauses_without_that(tokens: list) -> list[tuple[str, str]]:
    """(head noun, phrase) for object relative clauses with a noun subject and no "that".

    Ported from abossard/stop-slop's readcheck (MIT), after Clark, Martin &
    Mahowald 2026: frontier models drop the optional "that" more often than
    paraphrases of their own text, and object relatives are harder to read
    than subject relatives. With a pronoun subject the short form is frequent
    and easy ("the file you sent"), so only a noun subject counts:
    "behaviour the old code never reached".
    """
    in_sentence = {tok.i for tok in tokens}
    found = []
    for verb in tokens:
        head = verb.head
        if verb.dep_ != "relcl" or verb.pos_ not in ("VERB", "AUX") or head.i > verb.i or head.i not in in_sentence:
            continue
        clause = [tok for tok in verb.subtree if head.i < tok.i < verb.i]
        subject = next((c for c in verb.children if c.dep_ == "nsubj" and head.i < c.i < verb.i), None)
        if subject is None or subject.pos_ == "PRON" or any(tok.tag_ in ("WP$", "WRB") for tok in clause):
            continue
        if any(tok.tag_ in RELATIVIZER_TAGS or (tok.lower_ == "that" and tok.dep_ != "det") for tok in clause):
            continue
        finite = verb.tag_ in FINITE_TAGS or any(c.dep_ == "aux" for c in verb.children)
        if not finite or subject.left_edge.i != head.i + 1 or head.lemma_.lower() in ADVERBIAL_HEADS:
            continue
        doc = verb.doc
        phrase = " ".join(shown_token(t) for t in doc[head.i:verb.i + 1] if not t.is_space)
        found.append((shown_token(head), phrase))
    return found


def _trailing_ing_clause(tokens: list) -> str | None:
    """Return the start of a comma-led -ing clause that runs to the sentence end."""
    words = [t for t in tokens if not t.is_punct and not t.is_space]
    for idx, tok in enumerate(tokens):
        if tok.text != ",":
            continue
        following = [t for t in tokens[idx + 1:] if not t.is_punct and not t.is_space]
        if not following:
            continue
        head = following[0]
        if head.tag_ != "VBG" or head.dep_ != "advcl" or head.right_edge.i < words[-1].i:
            continue
        take = 3 if len(following) >= 3 and following[1].lower_ in {"a", "an", "the"} else 2
        return " ".join(t.text for t in following[:take])
    return None


def _compute_textstat_metrics(text: str, sentence_tokens: list[list]) -> dict:
    if not text.strip():
        return {"smog_index": 0, "dale_chall_score": 0, "difficult_word_rate": 0}

    scored = [
        tok for tokens in sentence_tokens for tok in tokens
        if not tok.is_punct and not tok.is_space and tok.is_alpha and tok.pos_ != "PROPN"
        and not is_placeholder(tok)
    ]
    difficult = sum(1 for tok in scored if textstat.is_difficult_word(tok.text))
    denominator = len(scored)

    return {
        "smog_index": round(textstat.smog_index(text), 2),
        "dale_chall_score": round(textstat.dale_chall_readability_score(text), 2),
        "difficult_word_rate": round(difficult / denominator, 4) if denominator else 0,
    }


def _lexicon_hit(word: str, spacy_lemmas: dict, lexicon: set[str]) -> bool:
    """True if the word belongs to the lexicon by surface form, spaCy lemma,
    or suffix fallback.

    spaCy mis-tags inflections in some contexts: in "The comprehensive review
    delves into crucial insights.", it reads "delves" as a noun and lemmatizes
    it to "delf", which silently drops a tier-1 word. A lexicon miss therefore
    retries with suffix stripping instead of trusting the tagger alone.
    """
    if word in lexicon:
        return True
    if spacy_lemmas.get(word) in lexicon:
        return True
    return _lemmatize_fallback(word, lexicon) in lexicon


def _compute_ai_vocab_density(words: list[str], spacy_lemmas: dict) -> float:
    """Count AI vocabulary words per 1000 words. Lemmatizes to catch inflections."""
    if not words:
        return 0.0
    hits = sum(1 for w in words if _lexicon_hit(w, spacy_lemmas, ALL_AI_WORDS))
    hits += len(AI_PHRASE_RE.findall(" ".join(words)))
    return round(hits / len(words) * 1000, 2)


def _compute_contraction_rate(text: str, sentences: list[str]) -> float:
    """Contractions per sentence. AI uses fewer contractions (Opara 2024).
    Measures formality; not a standalone AI marker."""
    if not sentences:
        return 0.0
    contraction_re = re.compile(
        r"\b\w+(?:'(?:t|s|re|ve|ll|d|m))\b", re.IGNORECASE
    )
    count = len(contraction_re.findall(text))
    return round(count / len(sentences), 4)


def _detect_signature_markers(text: str) -> dict[str, int]:
    """Count model-era signature markers by occurrence.

    Density is the wrong instrument here: 'load-bearing' is reported at
    19.5 hits per 100k words on Opus 5, roughly 0.2 per 1000 words, so it
    would never cross the AI-vocabulary density threshold.
    """
    counts = {}
    for label, pattern in SIGNATURE_MARKER_RES.items():
        hits = len(pattern.findall(text))
        if hits:
            counts[label] = hits
    return counts


def _compute_lexicon_density(
    words: list[str], lexicon: set[str], spacy_lemmas: dict
) -> float:
    """Words from a lexicon per 1000 words, lemmatized to catch inflections."""
    if not words:
        return 0.0
    hits = sum(1 for w in words if _lexicon_hit(w, spacy_lemmas, lexicon))
    return round(hits / len(words) * 1000, 2)


def _phrase_form(sent_lower: str) -> str:
    """Spell "it's" as "it is" with a straight apostrophe.

    AI_PHRASES and AI_SENTENCE_STARTERS are written uncontracted with straight
    apostrophes, so "It's worth noting" and "In today’s" would otherwise slip.
    """
    return re.sub(r"\bit's\b", "it is", sent_lower.replace("’", "'"))


def _vague_claim_issues(phrase_form: str, written: str) -> list[str]:
    """Flag claims with no named source and trends with no number.

    phrase_form is the sentence from _phrase_form. written is the sentence as
    written, which still holds the link targets and digits the exemptions need.
    """
    issues = []
    if not CITATION_RE.search(written):
        for pattern in UNSOURCED_ATTRIBUTION_RES:
            found = pattern.search(phrase_form)
            if found and not OWNED_ATTRIBUTION_RE.search(phrase_form[:found.start()]):
                hit = " ".join(found.group(0).split())
                issues.append(
                    f'Unsourced attribution: "{hit}": name the source or cut the claim'
                )
                break
    if not re.search(r"\d", written):
        for pattern in UNQUANTIFIED_TREND_RES:
            found = pattern.search(phrase_form)
            if found:
                hit = " ".join(found.group(0).split())
                issues.append(
                    f'Unquantified trend: "{hit}": give the number and the period'
                )
                break
    return issues


def _compute_passive_voice_rate(sentences: list[str], passive_data: list[bool]) -> float:
    """Fraction of sentences with passive voice."""
    if not sentences:
        return 0.0
    return round(sum(passive_data) / len(sentences), 4)


def _compute_readability(text: str) -> float:
    """Flesch-Kincaid grade level."""
    if text.strip():
        return round(textstat.flesch_kincaid_grade(text), 2)
    return 0.0


def _generate_findings(
    sentences: list[str], shown: list[str], spacy_lemmas: dict,
    passive_data: list[bool], sentence_tokens: list[list],
    paragraph_ids: list[int] | None = None,
    sentence_lengths: list[int] | None = None,
) -> list[dict]:
    """Per-sentence findings with sentence indices and issues.

    paragraph_ids numbers each sentence's paragraph. Without it, the whole
    text counts as one paragraph. sentence_lengths gives each sentence's
    word count with quoted text kept. Without it, lengths come from sentences.
    """
    findings = []
    if paragraph_ids is None:
        paragraph_ids = [0] * len(sentences)
    phrase_forms = [_phrase_form(sent.lower()) for sent in sentences]
    paragraph_hedges = _paragraph_hedge_issues(phrase_forms, paragraph_ids)
    buzzword_clusters = _buzzword_cluster_issues(
        [word_tokenize(sent) for sent in sentences], spacy_lemmas, paragraph_ids
    )
    last_paragraph = paragraph_ids[-1] if paragraph_ids else 0

    for idx, sent in enumerate(sentences):
        issues = []
        sent_words = word_tokenize(sent)
        tokens = sentence_tokens[idx]

        length = sentence_lengths[idx] if sentence_lengths else len(sent_words)
        if length > LONG_SENTENCE_WORDS:
            issues.append(f"Long sentence ({length} words)")

        for head, phrase in _clauses_without_that(tokens):
            issues.append(f'Clause without "that": "{phrase}": add "that" after "{head}"')

        deferred_plain = []
        for found, plain, key in _plain_swap_hits(sent, tokens):
            issue = f'Plain word: "{found}" -> "{plain}"'
            (deferred_plain if key in PLAIN_SWAPS_IN_CLUSTERS else issues).append(issue)

        nominalizations = [tok.text.lower() for tok in tokens if _is_nominalization(tok)]
        verb_count = sum(1 for tok in tokens if tok.pos_ in ("VERB", "AUX"))
        if len(nominalizations) >= 2 and len(nominalizations) > verb_count:
            issues.append(f"Nominalizations: {', '.join(nominalizations)}")

        # Check AI vocabulary (lemmatized to catch inflections)
        ai_words_found = [w for w in sent_words if _lexicon_hit(w, spacy_lemmas, ALL_AI_WORDS)]
        if ai_words_found:
            issues.append(
                f"AI-overused words: {', '.join(ai_words_found)} "
                f"(Kobak et al. frequency ratios)"
            )

        # Check AI phrases
        sent_lower = sent.lower()
        phrase_form = phrase_forms[idx]
        matched_phrases = set(AI_PHRASE_RE.findall(phrase_form))
        for phrase in AI_PHRASES:
            if phrase in matched_phrases:
                issues.append(f"AI-typical phrase: \"{phrase}\"")

        for phrase, pattern in FILLER_PHRASE_RES.items():
            if pattern.search(sent):
                issues.append(f'Filler phrase: "{phrase}": cut it and state the point')

        # Check passive voice
        if passive_data[idx] and not any(tok.dep_ == "agent" for tok in tokens):
            issues.append("Passive voice with no actor: name who does it")

        clause = _trailing_ing_clause(tokens)
        if clause:
            issues.append(f'Trailing -ing clause: "{clause}"')

        for subject, verb, gap in _subject_verb_gaps(tokens)[:1]:
            issues.append(
                f'Subject far from verb: "{subject}" ... "{verb}" ({gap} words apart)'
            )

        # Check hedge stacking (≥2 hedges in one sentence)
        hedge_words = [" ".join(hit.split()) for hit in HEDGE_WORD_RE.findall(phrase_form)]
        if len(hedge_words) >= 2:
            issues.append(
                f"Hedge stacking: {len(hedge_words)} hedges "
                f"({', '.join(hedge_words)})"
            )

        if idx in paragraph_hedges:
            issues.append(paragraph_hedges[idx])

        # Check AI-typical sentence starters (Przystalski et al. 2025)
        sent_stripped = sent_lower.lstrip()
        phrase_start = phrase_form.lstrip()
        for starter in AI_SENTENCE_STARTERS:
            if phrase_start.startswith(starter):
                issues.append(
                    f"AI-typical starter: \"{starter.rstrip(',')}\""
                )
                break

        # Model-era signature markers (occurrence-based, not density-based)
        for label, pattern in SIGNATURE_MARKER_RES.items():
            if pattern.search(sent):
                issues.append(
                    f"Signature LLM marker: \"{label}\" "
                    f"(claude-code#53454 frequency data)"
                )

        # Negation-then-correction frames
        negation_reported = False
        for hit in match_labels(sent, NEGATIVE_PARALLELISM_RES):
            issues.append(f"Negative parallelism: \"{hit}\": state the positive claim")
            negation_reported = True
            break

        # Defensive negation tails, skipped when the sentence is already
        # reported above so one negation frame yields one issue.
        if not negation_reported:
            for hit in match_labels(sent, DEFENSIVE_NEGATION_RES):
                issues.append(
                    f"Defensive negation: \"{hit}\": cut the tail, the claim already stands"
                )
                negation_reported = True
                break

        # Any other ", not X" ending. Many are needed scope limits, so the
        # issue asks instead of telling the writer to cut.
        if not negation_reported:
            tail = CONTRAST_TAIL_RE.search(sent)
            if tail:
                issues.append(
                    f"Contrast tail: \"{tail.group(0).strip(' ,.!?')}\": keep it only if the reader "
                    f"might assume the alternative"
                )

        # Validation openers (RLHF sycophancy artifact, arXiv:2310.13548).
        # Markdown decoration is stripped so list items and bold text still
        # hit the sentence-start anchors.
        sent_anchor = MARKDOWN_PREFIX_RE.sub("", sent_stripped)
        for hit in match_labels(sent_anchor, SYCOPHANCY_RES):
            issues.append(f"Sycophantic opener: \"{hit}\": cut it and answer")
            break

        # Metadiscourse preamble (Hyland frame markers)
        for hit in match_labels(sent, THROAT_CLEARING_RES):
            issues.append(f"Throat-clearing: \"{hit}\": state the point directly")
            break

        # Importance inflation via "decisive" (Wikipedia:Signs_of_AI_writing)
        for hit in match_labels(sent, DECISIVENESS_RES):
            issues.append(
                f"Importance inflation: \"{hit}\": name what actually changed"
            )
            break

        # Claims with no named source, trends with no number
        issues.extend(_vague_claim_issues(phrase_form, shown[idx]))

        # Recap openers and preview frames restate instead of adding
        found = RECAP_OPENER_RE.match(MARKDOWN_PREFIX_RE.sub("", phrase_start))
        if found:
            hit = found.group(0).rstrip(",:").strip()
            issues.append(f'Recap opener: "{hit}": end on the last new fact instead')
        found = PREVIEW_FRAME_RE.search(phrase_form)
        if found:
            hit = " ".join(found.group(0).split())
            issues.append(f'Preview frame: "{hit}": start with the first item')

        # A topic said to shape discussions that nobody is named in
        if not CITATION_RE.search(shown[idx]):
            for pattern in DISCUSSION_CLAIM_RES:
                found = pattern.search(phrase_form)
                if found:
                    hit = " ".join(found.group(0).split())
                    issues.append(f'Discussion claim: "{hit}": say who discussed what, or cut it')
                    break
        found = WIDER_WHOLE_RE.search(phrase_form)
        if found:
            hit = " ".join(found.group(0).split())
            issues.append(f'Wider-whole claim: "{hit}": say how it connects, or cut it')

        # A dramatic verb where a plain one says the same
        for pattern, plain in INFLATED_VERB_RES:
            found = pattern.search(phrase_form)
            if found:
                hit = " ".join(found.group(0).split())
                issues.append(f'Inflated verb: "{hit}": use {plain}')
                break

        # Chat leftovers: sign-offs in the last paragraph, cutoff disclaimers anywhere
        if paragraph_ids[idx] == last_paragraph:
            found = SIGN_OFF_RE.search(phrase_form)
            if found:
                hit = " ".join(found.group(0).split())
                issues.append(f'Chatbot sign-off: "{hit}": cut it')
        found = CUTOFF_DISCLAIMER_RE.search(phrase_form)
        if found:
            hit = " ".join(found.group(0).split())
            issues.append(f'Cutoff disclaimer: "{hit}": check the source or cut it')
        found = CHAT_ARTIFACT_RE.search(INLINE_CODE_RE.sub(" ", shown[idx]))
        if found:
            issues.append(f'Chatbot artifact: "{found.group(0)}": remove it')

        # Notability told through coverage or an online presence
        for pattern in MEDIA_COVERAGE_RES:
            found = pattern.search(phrase_form)
            if found:
                hit = " ".join(found.group(0).split())
                issues.append(f'Media-coverage claim: "{hit}": say what happened, and cite the coverage')
                break
        found = ONLINE_PRESENCE_RE.search(phrase_form)
        if found:
            hit = " ".join(found.group(0).split())
            issues.append(f'Online-presence claim: "{hit}": cut it, or link the account')

        # Plain swaps with a common technical sense, only next to another issue
        if issues:
            issues.extend(deferred_plain)

        # Tier-2 words are too common to flag alone; only when clustered
        # with another signal in the same sentence.
        if issues:
            tier2_found = [
                w for w in sent_words
                if _lexicon_hit(w, spacy_lemmas, AI_TIER2_WORDS)
            ]
            if tier2_found:
                issues.append(
                    f"Tier-2 AI words clustered with other signals: "
                    f"{', '.join(sorted(set(tier2_found)))}"
                )

        # Three different AI-list words in one paragraph. Checked after the
        # tier-2 note, so a cluster alone does not add that note too.
        if idx in buzzword_clusters:
            issues.append(buzzword_clusters[idx])

        if issues:
            findings.append({"line": idx + 1, "sentence": excerpt(shown[idx]), "issues": issues})

    return findings


def _passive_data(doc) -> list[bool]:
    """Whether each sentence has a passive. Its head verb must sit in the same
    sentence, because masked code can otherwise hand one sentence's subject
    to the next verb."""
    return [
        any(t.dep_ in ("nsubjpass", "auxpass") and tokens[0].i <= t.head.i <= tokens[-1].i for t in tokens)
        for tokens in doc.sentence_tokens
    ]


def empty_metrics() -> dict:
    """The English metrics of an empty text."""
    return {
        "ai_vocabulary_density": 0,
        "passive_voice_rate": 0,
        "flesch_kincaid_grade": 0,
        "contraction_rate": 0,
        "signature_markers": {},
        "tier2_density": 0,
        "kobak_common10_density": 0,
        "long_sentence_count": 0,
        "plain_swap_count": 0,
        "nominalization_density": 0,
        "smog_index": 0,
        "dale_chall_score": 0,
        "difficult_word_rate": 0,
        "coordination_lengths": {"pairs": 0, "triads": 0, "longer": 0},
        "noun_stack_count": 0,
        "noun_stacks": [],
        "human_verb_count": 0,
        "human_verbs": [],
        "english_stopword_share": 0,
        "language_warning": None,
    }


def findings(doc) -> list[dict]:
    """Per-sentence findings, before slopcore applies block kinds and document issues."""
    return _generate_findings(
        doc.sentences, doc.shown, doc.spacy_lemmas, _passive_data(doc), doc.sentence_tokens,
        doc.paragraph_ids, doc.sentence_lengths,
    )


def metrics(doc, final_findings: list[dict]) -> dict:
    """The English metrics. final_findings are the findings after block kinds."""
    tokens_by_sentence = doc.sentence_tokens
    words = doc.words
    coordinations = [n for tokens in tokens_by_sentence for n in _coordination_lengths(tokens)]
    noun_stacks = [p for tokens in tokens_by_sentence for p in _noun_stacks(tokens)]
    human_verbs = [f"{s} ... {v}" for tokens in tokens_by_sentence for s, v in _human_verbs_on_things(tokens)]
    english_share, language_warning = _language_check(words)
    return {
        "ai_vocabulary_density": _compute_ai_vocab_density(words, doc.spacy_lemmas),
        "passive_voice_rate": _compute_passive_voice_rate(doc.sentences, _passive_data(doc)),
        "flesch_kincaid_grade": _compute_readability(doc.read_text),
        "contraction_rate": _compute_contraction_rate(doc.prose_text, doc.sentences),
        "signature_markers": _detect_signature_markers(doc.prose_text),
        "tier2_density": _compute_lexicon_density(words, AI_TIER2_WORDS, doc.spacy_lemmas),
        "kobak_common10_density": _compute_lexicon_density(words, KOBAK_COMMON_10, doc.spacy_lemmas),
        "long_sentence_count": sum(1 for length in doc.sentence_lengths if length > LONG_SENTENCE_WORDS),
        "plain_swap_count": sum(
            1 for finding in final_findings for issue in finding["issues"]
            if issue.startswith("Plain word:")
        ),
        "nominalization_density": _compute_nominalization_density(tokens_by_sentence, len(words)),
        "coordination_lengths": {
            "pairs": coordinations.count(2),
            "triads": coordinations.count(3),
            "longer": sum(1 for n in coordinations if n > 3),
        },
        "noun_stack_count": len(noun_stacks),
        "noun_stacks": noun_stacks,
        "human_verb_count": len(human_verbs),
        "human_verbs": human_verbs,
        "english_stopword_share": english_share,
        "language_warning": language_warning,
        **_compute_textstat_metrics(doc.read_text, tokens_by_sentence),
    }


def metric_lines(result: dict) -> list[str]:
    """The English metrics for the human report, with their thresholds."""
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


PROFILE = Profile(
    name="en",
    model="en_core_web_sm",
    word_re=ASCII_WORD_RE,
    requirement_re=REQUIREMENT_RE,
    heading_issue_prefixes=HEADING_ISSUE_PREFIXES,
    bold_label_message=BOLD_LABEL_MESSAGE,
    repeat_message=REPEAT_MESSAGE,
    visuals=VISUALS,
    findings=findings,
    metrics=metrics,
    empty_metrics=empty_metrics,
    metric_lines=metric_lines,
)
