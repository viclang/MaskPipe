from __future__ import annotations

import re
from typing import Any, NotRequired, Required, TypedDict

try:
    from presidio_analyzer import PatternRecognizer  # noqa: F401 - availability check
except ImportError as err:
    raise ImportError(
        "presidio-analyzer is required to use presidio_converter. "
        "Install with: uv sync --group codegen"
    ) from err


# Same shape as maskpipe.entities.entity.Pattern / ContextPattern: spaCy token
# patterns plus a score. Defined here so the generator never imports maskpipe; that
# would run maskpipe/entities/__init__.py, which breaks when an entity file is stale.
class Pattern(TypedDict):
    pattern: Required[str | list[dict[str, Any]]]
    score: NotRequired[float]
    id: NotRequired[str]


class ContextPattern(TypedDict):
    pattern: Required[str | list[dict[str, Any]]]
    score: NotRequired[float]
    context_label: NotRequired[str]


class PresidioConverter:
    """Translate Presidio recognizer internals to maskpipe primitives.

    Requires: uv sync --group codegen

    Args:
        context_boost: Score added to context_patterns. Default 0.35.
        alignment_mode: char_span alignment for EntityRecognizer bridge.
            One of "strict", "contract", "expand". Default "expand".
        min_score: Minimum score to include results from EntityRecognizer.
    """

    def __init__(
        self,
        context_boost: float = 0.35,
        alignment_mode: str = "expand",
        min_score: float = 0.0,
    ) -> None:
        self.context_boost = context_boost
        self.alignment_mode = alignment_mode
        self.min_score = min_score

    # Matches separator char classes that cause spaCy's tokenizer to split:
    #   Group 1: char class with leading hyphen [- .], space [a b], or slash [/.]
    #            (leading hyphen = literal, not a range like [0-9] or [a-z])
    #   Group 2: \s whitespace escape
    # The trailing \?? in each alternative consumes an optional ? quantifier
    # (e.g. [- ]? or \s?) so it doesn't end up dangling in the regex parts.
    _SEP_CLASS = re.compile(
        # char class with -, space, or /
        r"(\[(?:-[^\]]*|[^\]]* [^\]]*|[^\]]*/[^\]]*)\])\??"
        r"|(\\s)\??"  # \s whitespace escape
    )
    # Used to mask char classes when scanning for bare literal separators.
    _CC_MASK = re.compile(r"\[[^\]]*\]")
    _MARKER = "\x00"
    # A global inline flag group such as (?i), which Python's re only accepts at the
    # very start of a pattern; Presidio compiles with the regex module, which allows
    # it anywhere.
    _INLINE_FLAGS = re.compile(r"\(\?([aiLmsux]+)\)")

    def translate_pattern(
        self, regex: str, score: float, *, ignore_case: bool = False
    ) -> list[Pattern]:
        """Translate a Presidio regex to one or two maskpipe Pattern dicts.

        Always produces the original as a single-token pattern (covers tokenizers
        that keep the string together, e.g. nl/es/pt for hyphens).

        When separators are detected, also produces one multi-token pattern:
        each segment is a separate token and the separator is an optional token
        (``OP: "?"`` when space is in the separator class, required otherwise).
        This single multi-token pattern covers all split-tokenizer cases.

        If the split produces unbalanced regex fragments (e.g. from an outer
        capturing group), the multi-token variant is silently skipped.

        Inline flag groups move to the front of every produced regex, and
        ``ignore_case`` adds ``(?i)`` there: Presidio matches case-insensitively
        by default. Returns no patterns when Python's ``re`` cannot compile the
        regex (e.g. a variable-width look-behind, which only the regex module
        supports); spaCy would raise on it.
        """
        flags = set("".join(self._INLINE_FLAGS.findall(regex)))
        if ignore_case:
            flags.add("i")
        regex = self._INLINE_FLAGS.sub("", regex)
        if not self._all_valid(regex):
            return []
        prefix = f"(?{''.join(sorted(flags))})" if flags else ""
        return [
            Pattern(
                pattern=[
                    {**token, "TEXT": {"REGEX": prefix + token["TEXT"]["REGEX"]}}
                    if isinstance(token.get("TEXT"), dict) and "REGEX" in token["TEXT"]
                    else token
                    for token in p["pattern"]
                ],
                score=p["score"],
            )
            for p in self._translate_unflagged(regex, score)
        ]

    def _translate_unflagged(self, regex: str, score: float) -> list[Pattern]:
        single = Pattern(pattern=[{"TEXT": {"REGEX": regex}}], score=score)
        sep_matches = list(self._SEP_CLASS.finditer(regex))

        if sep_matches:
            parts, has_hyphen, has_space, has_dot, has_slash = self._split_at_matches(
                regex, sep_matches
            )
        else:
            # Fallback: scan for literal - or / outside character classes.
            # Masking replaces [...] with \x00 of the same length so positions
            # stay stable; any - or / found afterwards is outside a char class.
            masked = self._CC_MASK.sub(lambda m: self._MARKER * len(m.group()), regex)
            lit = [(m.start(), m.group()) for m in re.finditer(r"(?<!\\)[-/]", masked)]
            if not lit:
                return [single]
            positions = [pos for pos, _ in lit]
            first_sep = lit[0][1]
            has_hyphen, has_space, has_dot, has_slash = (
                first_sep == "-",
                False,
                False,
                first_sep == "/",
            )
            parts = self._split_at_positions(regex, positions)

        bounded = [self._word_bounded(p) for p in parts]
        if not self._all_valid(*bounded):
            return [single]

        # Build the optional separator token.
        # Space is implicit (no token between adjacent space-separated words),
        # so only -, . and / need an explicit separator token.
        sep_chars = [
            c
            for c, flag in [("-", has_hyphen), (".", has_dot), ("/", has_slash)]
            if flag
        ]
        opt = {"OP": "?"} if has_space else {}
        if len(sep_chars) == 1:
            sep_token: dict = {"TEXT": sep_chars[0], **opt}
        elif sep_chars:
            sep_token = {"TEXT": {"IN": sep_chars}, **opt}
        else:
            sep_token = {}

        tokens: list[dict] = []
        for part in bounded[:-1]:
            tokens.append({"TEXT": {"REGEX": part}})
            if sep_token:
                tokens.append(sep_token)
        tokens.append({"TEXT": {"REGEX": bounded[-1]}})

        return [single, Pattern(pattern=tokens, score=score)]

    @staticmethod
    def _split_at_matches(regex: str, matches: list) -> tuple:
        """Split regex at separator match positions; return (parts, has_hyphen,
        has_space, has_dot, has_slash)."""
        has_hyphen = has_space = has_dot = has_slash = False
        parts: list[str] = []
        prev = 0
        for m in matches:
            parts.append(regex[prev : m.start()])
            prev = m.end()
            cc = m.group(1)  # char class e.g. "[- ./]", or None for \s
            if cc:
                inner = cc[1:-1]
                has_hyphen |= inner.startswith("-")
                has_space |= " " in inner
                has_dot |= "." in inner
                has_slash |= "/" in inner
            else:
                has_space = True  # \s
        parts.append(regex[prev:])
        return parts, has_hyphen, has_space, has_dot, has_slash

    @staticmethod
    def _split_at_positions(regex: str, positions: list) -> list:
        """Split regex at specific character positions (width 1)."""
        parts: list[str] = []
        prev = 0
        for pos in positions:
            parts.append(regex[prev:pos])
            prev = pos + 1
        parts.append(regex[prev:])
        return parts

    @staticmethod
    def _word_bounded(s: str) -> str:
        if not s.startswith(r"\b"):
            s = r"\b" + s
        if not s.endswith(r"\b"):
            s = s + r"\b"
        return s

    @staticmethod
    def _all_valid(*regexes: str) -> bool:
        for r in regexes:
            try:
                re.compile(r)
            except re.error:
                return False
        return True

    def translate_context(
        self,
        context: list[str] | None,
    ) -> list[ContextPattern] | None:
        if not context:
            return None
        single_words: list[str] = []
        patterns: list[ContextPattern] = []
        for phrase in context:
            tokens = phrase.lower().split()
            if len(tokens) == 1:
                single_words.append(tokens[0])
            else:
                # Multi-word phrase: one token dict per word so spaCy matches across
                # tokens
                patterns.append(
                    {
                        "pattern": [{"LEMMA": t} for t in tokens],
                        "score": self.context_boost,
                    }
                )
        if len(single_words) == 1:
            patterns.insert(
                0,
                {"pattern": [{"LEMMA": single_words[0]}], "score": self.context_boost},
            )
        elif single_words:
            patterns.insert(
                0,
                {
                    "pattern": [{"LEMMA": {"IN": single_words}}],
                    "score": self.context_boost,
                },
            )
        return patterns or None
