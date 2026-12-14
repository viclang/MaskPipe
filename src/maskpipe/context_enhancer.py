from collections.abc import Iterable, Sequence
from collections.abc import Set as AbstractSet
from pathlib import Path
from typing import (
    Any,
    NotRequired,
    Required,
    TypedDict,
)

import srsly
from spacy import util
from spacy.language import Language
from spacy.matcher import Matcher
from spacy.pipeline import Pipe
from spacy.tokens import Doc, Span
from spacy.util import SimpleFrozenList, ensure_path


class ContextPattern(TypedDict):
    label: Required[str]
    pattern: Required[str | list[dict[str, Any]]]
    score: NotRequired[float]
    context_label: NotRequired[str]


@Language.factory("context_enhancer")
class ContextEnhancer(Pipe):
    """spaCy pipeline component that enhances or invalidates entities by context."""

    def __init__(
        self,
        nlp: Language,
        name: str = "context_enhancer",
        spans_key: str = "sc",
        style: str = "span",
        default_score: float = 0.35,
        min_enhanced_score: float = 0.4,
        # Sequence, not tuple: a saved config stores the window as a JSON list.
        context_window: Sequence[int] = (5, 3),
        allow_dependency_link: bool = True,
    ):
        """Initialize ContextEnhancer.

        Args:
            nlp: The spaCy Language object
            name: Name of the component
            patterns: List of context patterns for enhancement/invalidation
            added_context_words: Additional context words to append to doc
            default_score: Score increase for enhanced spans
            min_enhanced_score: Minimum score after enhancement
            context_window: (before, after) token window for context matching
            allow_dependency_link: If True, allows dependency-based context matching
            style: "ent" or "span" for where to store results
            spans_key: Key for doc.spans if style="span"
        """
        self.nlp = nlp
        self.name = name
        self.default_score = default_score
        self.min_enhanced_score = min_enhanced_score
        self.context_before, self.context_after = context_window
        self.allow_dependency_link = allow_dependency_link
        self.style = style
        self.spans_key = spans_key

        # Store our own patterns
        self._patterns = []

    def __call__(self, doc: Doc) -> Doc:
        """Process document."""
        # Get spans
        spans = self._get_spans(doc)
        if not spans or not self._patterns:
            return doc

        extended_text = doc.text
        if doc._.context_words:
            extended_text += " " + " ".join(doc._.context_words)

        with self.nlp.select_pipes(
            disable=[
                "recognizer",
                "context_enhancer",
                "conflict_resolver",
                "anonymizer",
            ]
        ):
            extended_doc = self.nlp(extended_text)

        # Normalize lemmas to lowercase so LEMMA patterns match case-insensitively.
        # This modifies only the matching copy — the original doc is untouched.
        for token in extended_doc:
            token.lemma_ = token.lemma_.lower()

        # Build matcher with all patterns
        matcher = Matcher(self.nlp.vocab)
        pattern_map = {}  # Maps pattern_id to pattern config

        for idx, pattern_config in enumerate(self._patterns):
            label = pattern_config["label"]
            pattern_list = pattern_config["pattern"]
            context_label = pattern_config.get("context_label", None)

            pattern_id = f"{label}_{idx}"
            matcher.add(pattern_id, [pattern_list])
            pattern_map[pattern_id] = {
                "label": label,
                "pattern": pattern_list,
                "context_label": context_label,
            }

        # Find all matches
        matches = matcher(extended_doc)

        # Process each span
        processed_spans = []
        for span in spans:
            # Skip if already enhanced
            if hasattr(span._, "context") and span._.context:
                processed_spans.append(span)
                continue

            context_label = None
            context: AbstractSet[str] = set()

            # Check all matches for this span
            for match_id, start, end in matches:
                match = doc[start:end]
                if not self._in_context(span, match, len(doc)):
                    continue

                pattern_id = self.nlp.vocab.strings[match_id]
                pattern_config = pattern_map.get(pattern_id)

                if pattern_config and pattern_config["label"] == span.label_:
                    if pattern_config["context_label"]:
                        context_label = pattern_config["context_label"]
                    context_text = extended_doc[start:end].text
                    context.add(context_text)

            # Apply results
            if context:
                enhanced_span = self._create_enhanced_span(span, context, context_label)
                processed_spans.append(enhanced_span)
            else:
                processed_spans.append(span)

        # Update spans
        self._set_spans(doc, processed_spans)
        return doc

    def add_patterns(self, patterns: Iterable[ContextPattern]) -> None:
        """Add patterns to the context enhancer."""
        self._patterns.extend(patterns)

    def from_bytes(
        self,
        bytes_data: bytes,
        *,
        exclude: Iterable[str] = SimpleFrozenList(),
    ) -> "ContextEnhancer":
        """Load context patterns from a byte blob, replacing the current ones."""
        self._patterns = []
        deserializers = {"patterns": lambda b: self.add_patterns(srsly.json_loads(b))}
        util.from_bytes(bytes_data, deserializers, exclude)  # ty:ignore[invalid-argument-type]
        return self

    def to_bytes(self, *, exclude: Iterable[str] = SimpleFrozenList()) -> bytes:
        """Serialize the context patterns to a byte blob."""
        serializers = {"patterns": lambda: srsly.json_dumps(self._patterns)}
        return util.to_bytes(serializers, exclude)  # ty:ignore[invalid-argument-type]

    def from_disk(
        self,
        path: str | Path,
        *,
        exclude: Iterable[str] = SimpleFrozenList(),
    ) -> "ContextEnhancer":
        """Load context patterns from a directory, replacing the current ones."""
        self._patterns = []
        path = ensure_path(path)
        deserializers = {"patterns": lambda p: self.add_patterns(srsly.read_jsonl(p))}
        util.from_disk(path, deserializers, exclude)  # ty:ignore[invalid-argument-type]
        return self

    def to_disk(
        self,
        path: str | Path,
        *,
        exclude: Iterable[str] = SimpleFrozenList(),
    ) -> None:
        """Save the context patterns to a directory."""
        path = ensure_path(path)
        serializers = {"patterns": lambda p: srsly.write_jsonl(p, self._patterns)}
        util.to_disk(path, serializers, exclude)  # ty:ignore[invalid-argument-type]

    def _get_spans(self, doc: Doc) -> list[Span]:
        """Get current spans."""
        return (
            list(doc.ents)
            if self.style == "ent"
            else list(doc.spans.get(self.spans_key, []))
        )

    def _set_spans(self, doc: Doc, spans: list[Span]) -> None:
        """Set spans on document."""
        if self.style == "ent":
            doc.ents = spans
        else:
            doc.spans[self.spans_key] = spans

    def _has_dependency_link(self, span: Span, match_tokens: Span) -> bool:
        """Check if span and match_tokens are directly related via dependency (head or
        child)."""
        if not span.doc.has_annotation("DEP"):
            return False

        for token in span:
            for match_token in match_tokens:
                if token.head == match_token or match_token.head == token:
                    return True
        return False

    def _in_context(self, span: Span, match: Span, doc_length: int) -> bool:
        """Check if match is in span's context window."""
        # Check if match is one of the added_context_words

        if match.start >= doc_length:
            return True

        context_window_start = max(0, span.start - self.context_before)
        context_window_end = min(doc_length, span.end + self.context_after)

        # Before context - check if match ends in the before-window
        if context_window_start < match.end <= span.start:
            return True

        # After context - check if match starts in the after-window
        if span.end <= match.start < context_window_end:
            return True

        # Outside of window: try dependency-based relation as fallback
        if self.allow_dependency_link:
            return self._has_dependency_link(span, match)

        return False

    def _create_enhanced_span(
        self,
        span: Span,
        context: AbstractSet[str],
        context_label: str | None = None,
    ) -> Span:
        """Create enhanced version of span."""
        label = context_label if context_label else span.label_
        enhanced = Span(span.doc, span.start, span.end, label=label)

        # Calculate new score
        original_score = getattr(span._, "score", 1.0)
        new_score = min(
            max(original_score + self.default_score, self.min_enhanced_score), 1.0
        )

        enhanced._.score = new_score
        enhanced._.context = context

        return enhanced
