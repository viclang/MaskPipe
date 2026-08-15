import pytest

from maskpipe import StructuredAnonymizer
from maskpipe.structured_analyzer import ColumnAnalysis


def analysis(label: str, score: float = 0.8) -> ColumnAnalysis:
    return ColumnAnalysis(label=label, score=score, entity_distribution={})


def test_redacts_pii_column_with_default_placeholder():
    anonymizer = StructuredAnonymizer()
    data = {"name": ["Anna de Vries", "Bob Jansen"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert result["name"] == ["[PERSOON]", "[PERSOON]"]


def test_non_pii_column_left_unchanged():
    anonymizer = StructuredAnonymizer()
    data = {"age": [30, 40]}
    result = anonymizer.anonymize(data, {"age": analysis("NON_PII")})

    assert result["age"] == [30, 40]


def test_column_missing_from_analysis_left_unchanged():
    anonymizer = StructuredAnonymizer()
    data = {"unknown": ["x", "y"]}
    result = anonymizer.anonymize(data, {})

    assert result["unknown"] == ["x", "y"]


def test_column_below_min_score_left_unchanged():
    anonymizer = StructuredAnonymizer(min_score=0.5)
    data = {"name": ["Anna de Vries"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon", score=0.4)})

    assert result["name"] == ["Anna de Vries"]


def test_column_at_min_score_is_redacted():
    anonymizer = StructuredAnonymizer(min_score=0.5)
    data = {"name": ["Anna de Vries"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon", score=0.5)})

    assert result["name"] == ["[PERSOON]"]


def test_none_values_preserved_in_redacted_column():
    anonymizer = StructuredAnonymizer()
    data = {"name": ["Anna de Vries", None]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert result["name"] == ["[PERSOON]", None]


def test_custom_string_redactor_overrides_default():
    anonymizer = StructuredAnonymizer()
    anonymizer.add_redactors({"persoon": "REDACTED"})
    data = {"name": ["Anna de Vries"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert result["name"] == ["REDACTED"]


def test_custom_zero_arg_redactor_generates_replacement():
    anonymizer = StructuredAnonymizer()
    counter = iter(["fake-1", "fake-2"])
    anonymizer.add_redactors({"persoon": lambda: next(counter)})
    data = {"name": ["Anna de Vries", "Bob Jansen"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert result["name"] == ["fake-1", "fake-2"]


def test_custom_one_arg_redactor_receives_original_value():
    anonymizer = StructuredAnonymizer()
    anonymizer.add_redactors({"persoon": lambda v: v[:1] + "***"})
    data = {"name": ["Anna de Vries"]}
    result = anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert result["name"] == ["A***"]

def test_anonymize_does_not_mutate_input_data():
    anonymizer = StructuredAnonymizer()
    data = {"name": ["Anna de Vries"]}
    anonymizer.anonymize(data, {"name": analysis("persoon")})

    assert data["name"] == ["Anna de Vries"]
