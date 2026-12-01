from spacy.tokens import Doc, Span

from . import span_filter
from .anonymizer import Anonymizer
from .conflict_resolver import ConflictResolver
from .context_enhancer import ContextEnhancer
from .doc_builder import DocBuilder
from .entity_mapper import (
    GLINER2_MAPPER,
    GLINER_MAPPER,
    HF_NER_MAPPER,
    OPENMED_MAPPER,
    BaseEntityMapper,
    EntityMapper,
    EntityResult,
    Gliner2Mapper,
)
from .pipeline_builder import PipelineBuilder
from .recognizer import Recognizer
from .structured_analyzer import StructuredAnalyzer

if not Doc.has_extension("masked"):
    Doc.set_extension("masked", default=None)

if not Doc.has_extension("context_words"):
    Doc.set_extension("context_words", default=[])

if not Span.has_extension("score"):
    Span.set_extension("score", default=0.0)

if not Span.has_extension("context"):
    Span.set_extension("context", default=[])

if not Span.has_extension("replacement"):
    Span.set_extension("replacement", default=None)

__all__ = [
    "GLINER2_MAPPER",
    "GLINER_MAPPER",
    "HF_NER_MAPPER",
    "OPENMED_MAPPER",
    "Anonymizer",
    "BaseEntityMapper",
    "ConflictResolver",
    "ContextEnhancer",
    "DocBuilder",
    "EntityMapper",
    "EntityResult",
    "Gliner2Mapper",
    "PipelineBuilder",
    "Recognizer",
    "StructuredAnalyzer",
    "span_filter",
]
