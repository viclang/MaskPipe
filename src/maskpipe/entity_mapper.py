from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Required, TypedDict, cast


class EntityResult(TypedDict):
    start: Required[int]
    end: Required[int]
    label: Required[str]
    score: Required[float]


@dataclass(frozen=True)
class BaseEntityMapper(ABC):
    """Base class for mapping external model results to canonical entity format."""

    start: str = "start"
    end: str = "end"
    label: str = "label"
    label_fallback: str | None = None
    score: str = "score"

    def _get_label(self, entity: dict[str, Any]) -> str:
        """Extract label from entity, raising KeyError if not found."""
        label = entity.get(self.label)
        if label:
            return label
        if self.label_fallback:
            return entity[self.label_fallback]
        raise KeyError(self.label)

    @abstractmethod
    def map(self, result: Any, default_score: float) -> list[EntityResult]:
        """Map external format to canonical EntityResult list."""
        raise NotImplementedError


@dataclass(frozen=True)
class EntityMapper(BaseEntityMapper):
    """Maps external keys to canonical format {start, end, label, score}."""

    def map(
        self,
        result: list[dict[str, Any]] | dict[str, list[dict[str, Any]]],
        default_score: float = 0.5,
    ) -> list[EntityResult]:
        """Remap keys for each batch item."""

        if isinstance(result, dict) and "entities" in result:
            result: list[dict[str, Any]] = result["entities"]

        entities = [
            EntityResult(
                start=entity[self.start],
                end=entity[self.end],
                label=self._get_label(entity),
                score=entity.get(self.score, default_score),
            )
            for entity in result
            if isinstance(entity, dict)
        ]
        return entities


@dataclass(frozen=True)
class Gliner2Mapper(BaseEntityMapper):
    """Maps GLiNER2's nested {label: {start, end, confidence}} format."""

    def map(
        self,
        result: dict[str, dict[str, Any]] | dict[str, dict[str, dict[str, Any]]],
        default_score: float = 0.5,
    ) -> list[EntityResult]:
        """Flatten nested structure per batch item."""

        if "entities" in result:
            result: dict[str, dict[str, Any]] = result["entities"]

        entities = []
        for label_key, value in result.items():
            items = value if isinstance(value, list) else [value]
            for entity in items:
                if not isinstance(entity, dict):
                    continue
                entities.append(
                    EntityResult(
                        start=cast(int, entity[self.start]),
                        end=cast(int, entity[self.end]),
                        label=label_key,
                        score=cast(float, entity.get(self.score, default_score)),
                    )
                )
        return entities


# Pre-configured constants
GLINER_MAPPER = EntityMapper(label="label", score="score")
HF_NER_MAPPER = EntityMapper(
    label="entity_group", label_fallback="entity", score="score"
)
GLINER2_MAPPER = Gliner2Mapper(score="confidence")
OPENMED_MAPPER = EntityMapper(label="label", score="confidence")
