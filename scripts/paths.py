"""File routing: map Presidio recognizer metadata to paths and write entity files.

Change this file when the output directory layout or file naming conventions change.
"""

import re
import subprocess
import sys
from pathlib import Path


def _snake_case(name: str) -> str:
    name = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def derive_output_path(
    module: str,
    entities_root: Path,
    class_name: str | None = None,
) -> Path:
    """Output path for a recognizer's entity file.

    The filename comes from the recognizer module, stripping only the _recognizer
    suffix (us_bank_recognizer → us_bank). Pass ``class_name`` when the module defines
    several recognizers, so each gets its own file named after its class
    (ZaMobileNumberRecognizer → za_mobile_number).
    """
    parts = module.split(".")
    subdir = ""
    if "country_specific" in parts:
        idx = parts.index("country_specific")
        if idx + 1 < len(parts):
            subdir = parts[idx + 1]

    if class_name is not None:
        name = _snake_case(class_name.removesuffix("Recognizer"))
    else:
        name = parts[-1].removesuffix("_recognizer")

    return entities_root / subdir / (name + ".py")


def format_source(source: str, path: Path) -> str:
    """Format generated source with the project's ruff config.

    ``--stdin-filename`` makes ruff resolve the config (line length, per-file
    settings) as if the file already lived at ``path``.
    """
    result = subprocess.run(
        [sys.executable, "-m", "ruff", "format", "--stdin-filename", str(path), "-"],
        input=source,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"ruff format failed for {path}: {result.stderr}")
    return result.stdout


def write_entity_file(source: str, path: Path, *, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(format_source(source, path), encoding="utf-8")
