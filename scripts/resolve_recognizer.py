"""Locate and instantiate Presidio EntityRecognizer subclasses by name or dotted path.

Change this file when Presidio restructures its module hierarchy or subclass
registration.
"""

import importlib

from presidio_analyzer import EntityRecognizer


def collect_recognizer_subclasses(root: type) -> set[type]:
    return set(root.__subclasses__()).union(
        s for c in root.__subclasses__() for s in collect_recognizer_subclasses(c)
    )


def generatable_recognizers(
    module: str | None = None,
) -> list[tuple[type, EntityRecognizer]]:
    """Generic and country-specific recognizers that --add-new can generate.

    Those that build without arguments and report at least one entity, sorted by
    class name. ``module`` limits the search to one Presidio module.
    """
    found = []
    for cls in sorted(
        collect_recognizer_subclasses(EntityRecognizer), key=lambda c: c.__name__
    ):
        if module is not None and cls.__module__ != module:
            continue
        if "generic" not in cls.__module__ and "country_specific" not in cls.__module__:
            continue
        try:
            recognizer = cls()
        except Exception:  # noqa: BLE001, S112 - skip recognizers that can't be built standalone
            continue
        if recognizer.supported_entities:
            found.append((cls, recognizer))
    return found


def shares_module(cls: type) -> bool:
    """True when cls's Presidio module defines more than one generatable recognizer."""
    return len(generatable_recognizers(cls.__module__)) > 1


def _find_recognizer_class(name: str, candidates: set[type]) -> type:
    for cls in candidates:
        if cls.__name__ == name:
            return cls
    raise ValueError(f"'{name}' not found among EntityRecognizer subclasses")


def _import_recognizer_class(dotted_path: str) -> type:
    module_path, _, class_name = dotted_path.rpartition(".")
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError as e:
        raise ValueError(f"cannot import module '{module_path}': {e}") from e
    try:
        return getattr(module, class_name)
    except AttributeError as err:
        raise ValueError(f"'{class_name}' not found in '{module_path}'") from err


def resolve_recognizer(spec: str) -> EntityRecognizer:
    if "." in spec:
        cls = _import_recognizer_class(spec)
    else:
        cls = _find_recognizer_class(
            spec, collect_recognizer_subclasses(EntityRecognizer)
        )
    return cls()
