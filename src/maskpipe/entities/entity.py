from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from typing import (
    Any,
    NotRequired,
    Required,
    TypedDict,
)

from spacy.tokens import Doc, Span

RedactorFunc = str | Callable[[], str] | Callable[[str], str]
CustomMatcherFunc = Callable[[Doc], list[tuple[int, int, float]]]

class Pattern(TypedDict):
    pattern: Required[str | list[dict[str, Any]]]
    score: NotRequired[float]
    id: NotRequired[str]

class ContextPattern(TypedDict):
    pattern: Required[str | list[dict[str, Any]]]
    score: NotRequired[float]
    context_label: NotRequired[str]

@dataclass(frozen=True)
class Entity:
    """Configuration for a sensitive entity type."""
    
    label: str
    patterns: Sequence[Pattern] | None = None
    custom_matcher: CustomMatcherFunc | None = None
    validator: Callable[[Span], bool] | None = None
    context_patterns: Sequence[ContextPattern] | None = None
    redactor: RedactorFunc | None = None

    def __post_init__(self):
        """Convert sequences to tuples for immutability."""
        if self.patterns and not isinstance(self.patterns, tuple):
            object.__setattr__(self, 'patterns', tuple(self.patterns))
        if self.context_patterns and not isinstance(self.context_patterns, tuple):
            object.__setattr__(self, 'context_patterns', tuple(self.context_patterns))

    def replace(self, **changes: Any) -> "Entity":
        """Create a copy with modified attributes."""
        return replace(self, **changes)