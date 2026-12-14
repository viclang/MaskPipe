"""Collect Presidio's test inputs for each generated entity, with Presidio's answers.

For each generated entity file, this finds the Presidio test module of its recognizer
(at the installed presidio-analyzer version), takes the sample texts from that
module's ``pytest.mark.parametrize`` rows, and runs the real Presidio recognizer on
them. The result is written to ``tests/presidio_codegen/presidio_samples.json``, which
``test_presidio_samples.py`` replays against the generated maskpipe entities.

The expected results come from Presidio itself, never from the generator, so a
generator bug cannot leak into the expectations. Presidio's test modules are only
parsed, never imported or run.

Usage:
    python tools/presidio_codegen/extract_samples.py
    python tools/presidio_codegen/extract_samples.py --tests-dir DIR

Change this file when Presidio's test layout changes or the samples file needs more
fields.
"""

import argparse
import ast
import importlib
import importlib.metadata
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

from codegen import GENERATED_MARKER

_REPO_ROOT = Path(__file__).parents[2]
_ENTITIES_ROOT = _REPO_ROOT / "src" / "maskpipe" / "entities"
_SAMPLES_PATH = _REPO_ROOT / "tests" / "presidio_codegen" / "presidio_samples.json"
_RAW_TESTS_URL = (
    "https://raw.githubusercontent.com/microsoft/presidio/{version}/"
    "presidio-analyzer/tests/{name}"
)


def _snake_case(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def generated_entities(entities_root: Path) -> list[tuple[str, str, str]]:
    """(maskpipe module, entity attribute, Presidio dotted path) per generated file."""
    found = []
    for path in sorted(entities_root.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        first_line = source.split("\n", 1)[0]
        if not first_line.startswith(GENERATED_MARKER):
            continue
        dotted_path = first_line[len('"""Entity generated from ') :].rstrip('."')
        module = ".".join(
            (
                "maskpipe",
                "entities",
                *path.relative_to(entities_root).with_suffix("").parts,
            )
        )
        attribute = re.search(r"^(\w+) = Entity\(", source, re.MULTILINE)
        if attribute is None:
            raise ValueError(f"{path}: no `NAME = Entity(` assignment found")
        found.append((module, attribute.group(1), dotted_path))
    return found


def _candidate_test_names(dotted_path: str) -> list[str]:
    module, _, class_name = dotted_path.rpartition(".")
    module_name = module.rpartition(".")[2]
    return [
        f"test_{module_name}.py",
        f"test_{module_name}_recognizer.py",
        f"test_{_snake_case(class_name)}.py",
    ]


def _read_test_module(
    dotted_path: str, version: str, tests_dir: Path | None
) -> tuple[str, str] | None:
    """(file name, source) of the recognizer's Presidio test module, if it has one."""
    for name in _candidate_test_names(dotted_path):
        if tests_dir is not None:
            path = tests_dir / name
            if path.exists():
                return name, path.read_text(encoding="utf-8")
            continue
        url = _RAW_TESTS_URL.format(version=version, name=name)
        try:
            with urllib.request.urlopen(url, timeout=30) as response:  # noqa: S310
                return name, response.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
    return None


def _parametrize_calls(tree: ast.Module):
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for decorator in node.decorator_list:
            if (
                isinstance(decorator, ast.Call)
                and isinstance(decorator.func, ast.Attribute)
                and decorator.func.attr == "parametrize"
                and len(decorator.args) >= 2
            ):
                yield decorator


def _text_column(argnames: list[str]) -> int | None:
    """Index of the argument that holds the text to analyze."""
    if "text" in argnames:
        return argnames.index("text")
    # Validator tests look like ("pesel, expected") and pass the bare value.
    if len(argnames) == 2 and argnames[1] == "expected":
        return 0
    return None


def _row_elements(row: ast.expr) -> list[ast.expr] | None:
    if isinstance(row, ast.Call) and getattr(row.func, "attr", None) == "param":
        return list(row.args)  # pytest.param(...)
    if isinstance(row, ast.Tuple):
        return list(row.elts)
    return None


def _names_recognizer(element: ast.expr) -> str | None:
    if isinstance(element, ast.Call) and isinstance(element.func, ast.Name):
        return element.func.id
    return None


def sample_texts(source: str, class_name: str) -> list[str]:
    """Literal sample texts from the parametrize rows of a Presidio test module.

    In a module that tests several recognizers, rows with a ``recognizer`` column
    count only when they build ``class_name``.
    """
    texts: list[str] = []
    for call in _parametrize_calls(ast.parse(source)):
        try:
            argnames = ast.literal_eval(call.args[0])
        except ValueError:
            continue
        if isinstance(argnames, str):
            argnames = [a.strip() for a in argnames.split(",")]
        column = _text_column(argnames)
        if column is None or not isinstance(call.args[1], (ast.List, ast.Tuple)):
            continue
        recognizer_column = (
            argnames.index("recognizer") if "recognizer" in argnames else None
        )
        for row in call.args[1].elts:
            elements = [row] if len(argnames) == 1 else _row_elements(row)
            if elements is None or len(elements) != len(argnames):
                continue
            if (
                recognizer_column is not None
                and _names_recognizer(elements[recognizer_column]) != class_name
            ):
                continue
            try:
                text = ast.literal_eval(elements[column])
            except ValueError:
                continue
            if isinstance(text, str) and text not in texts:
                texts.append(text)
    return texts


def presidio_answer(recognizer, text: str) -> list[list]:
    """[start, end, matched text, score] for each result, ordered by position."""
    results = recognizer.analyze(text, recognizer.supported_entities, None)
    return sorted(
        [r.start, r.end, text[r.start : r.end], round(r.score, 4)] for r in results
    )


def extract(
    entities_root: Path, version: str, tests_dir: Path | None = None
) -> tuple[dict, list[str]]:
    from resolve_recognizer import resolve_recognizer

    entities: dict[str, dict] = {}
    notes: list[str] = []
    for module, attribute, dotted_path in generated_entities(entities_root):
        test_module = _read_test_module(dotted_path, version, tests_dir)
        if test_module is None:
            notes.append(f"{module}: Presidio has no test module for {dotted_path}")
            continue
        test_name, source = test_module
        texts = sample_texts(source, dotted_path.rpartition(".")[2])
        if not texts:
            notes.append(f"{module}: no literal sample texts in {test_name}")
            continue
        recognizer = resolve_recognizer(dotted_path)
        entities[f"{module}:{attribute}"] = {
            "recognizer": dotted_path,
            "source": test_name,
            "samples": [
                {"text": text, "expected": presidio_answer(recognizer, text)}
                for text in texts
            ],
        }
    return {"presidio_version": version, "entities": entities}, notes


def write_samples(data: dict, path: Path = _SAMPLES_PATH) -> None:
    path.write_text(
        json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
    )


def update_samples(entities_root: Path, tests_dir: Path | None = None) -> None:
    version = importlib.metadata.version("presidio-analyzer")
    data, notes = extract(entities_root, version, tests_dir)
    write_samples(data)
    count = sum(len(e["samples"]) for e in data["entities"].values())
    print(
        f"wrote {count} samples for {len(data['entities'])} entities "
        f"(Presidio {version}) to {_SAMPLES_PATH.relative_to(_REPO_ROOT)}",
        file=sys.stderr,
    )
    for note in notes:
        print(f"  skipped {note}", file=sys.stderr)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    parser.add_argument(
        "--tests-dir",
        metavar="DIR",
        help=(
            "Read Presidio's test modules from a local presidio-analyzer/tests "
            "checkout instead of downloading them for the installed version"
        ),
    )
    parser.add_argument(
        "--entities-root",
        metavar="DIR",
        default=str(_ENTITIES_ROOT),
        help="Root directory for entity files (default: src/maskpipe/entities)",
    )
    args = parser.parse_args()
    importlib.import_module("presidio_analyzer.predefined_recognizers")
    update_samples(
        Path(args.entities_root), Path(args.tests_dir) if args.tests_dir else None
    )


if __name__ == "__main__":
    main()
