"""Jinja2-based rendering: RecognizerEntity → Python source file."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from codegen import (
    AnalyzeComponent,
    ContextComponent,
    IdentityComponent,
    PatternsComponent,
    RecognizerEntity,
    ValidatorComponent,
    ValidatorTodoComponent,
)

_STDLIB = getattr(sys, "stdlib_module_names", frozenset())

# ---------------------------------------------------------------------------
# Format filters — registered on the Jinja2 environment
# ---------------------------------------------------------------------------


def _str_literal(s: str) -> str:
    """Format a string as a Python literal, using raw strings when backslashes are
    present."""
    if "\\" in s:
        if '"' not in s:
            return f'r"{s}"'
        if '"""' not in s:
            return 'r"""' + s + '"""'
        escaped = s.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped}"'
    escaped = s.replace('"', '\\"')
    return f'"{escaped}"'


def _literal(v) -> str:
    if isinstance(v, str):
        return _str_literal(v)
    if isinstance(v, dict):
        pairs = ", ".join(f'"{k}": {_literal(val)}' for k, val in v.items())
        return "{" + pairs + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_literal(item) for item in v) + "]"
    return repr(v)


def _format_pattern(p: dict) -> str:
    indent = "    "
    score = p.get("score", 0.5)
    tokens = p["pattern"]
    if len(tokens) == 1:
        return f'{indent}{{"score": {score}, "pattern": [{_literal(tokens[0])}]}}'
    token_lines = "\n".join(f"{indent}    {_literal(t)}," for t in tokens)
    return f'{indent}{{"score": {score}, "pattern": [\n{token_lines}\n{indent}]}}'


def _format_context_pattern(cp: dict) -> str:
    indent = "    "
    parts = [f'"pattern": {_literal(cp["pattern"])}']
    if "score" in cp:
        parts.append(f'"score": {cp["score"]}')
    return f"{indent}{{{', '.join(parts)}}}"


# ---------------------------------------------------------------------------
# Jinja2 environment
# ---------------------------------------------------------------------------

_env = Environment(
    loader=FileSystemLoader(Path(__file__).parent / "templates"),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    keep_trailing_newline=True,
)
_env.filters["format_pattern"] = _format_pattern
_env.filters["format_context_pattern"] = _format_context_pattern


# ---------------------------------------------------------------------------
# Import assembly
# ---------------------------------------------------------------------------

# Emitted import blocks must satisfy ruff's isort rule (I001) with its default
# settings: sections future → stdlib → third-party → first-party → relative,
# separated by one blank line; `import x` before `from x import y` in each
# section; modules sorted case-insensitively; names ordered CONSTANTS, Classes,
# functions; lines over the length limit wrapped one name per line.
_FIRST_PARTY = {"maskpipe"}
_LINE_LENGTH = 88

# Deprecated typing aliases that live in collections.abc (UP035).
_ABC_NAMES = {
    "AsyncGenerator",
    "AsyncIterable",
    "AsyncIterator",
    "Awaitable",
    "Callable",
    "Collection",
    "Container",
    "Coroutine",
    "Generator",
    "Hashable",
    "ItemsView",
    "Iterable",
    "Iterator",
    "KeysView",
    "Mapping",
    "MappingView",
    "MutableMapping",
    "MutableSequence",
    "MutableSet",
    "Reversible",
    "Sequence",
    "Sized",
    "ValuesView",
}


def _section(module: str) -> int:
    if module.startswith("."):
        return 4
    top = module.split(".")[0]
    if top == "__future__":
        return 0
    if top in _STDLIB:
        return 1
    if top in _FIRST_PARTY:
        return 3
    return 2


def _member_key(name: str) -> tuple[int, str]:
    base = name.split(" as ")[0]
    if len(base) > 1 and base.isupper():
        kind = 0
    elif base[:1].isupper():
        kind = 1
    else:
        kind = 2
    return (kind, name.lower())


def _format_from(module: str, names: set[str]) -> str:
    members = sorted(names, key=_member_key)
    line = f"from {module} import {', '.join(members)}"
    if len(line) <= _LINE_LENGTH:
        return line
    body = "".join(f"    {m},\n" for m in members)
    return f"from {module} import (\n{body})"


def _split_import_and_code(raw: list[str]) -> tuple[list[str], list[str]]:
    """Separate import statements from code snippets riding along in the import list
    (e.g. `import logging\\nlogger = ...` or a fallback class definition)."""
    imports: list[str] = []
    code: list[str] = []
    for entry in raw:
        if "\n" not in entry:
            imports.append(entry)
            continue
        rest: list[str] = []
        for line in entry.splitlines():
            if not rest and line.startswith(("import ", "from ")):
                imports.append(line)
            else:
                rest.append(line)
        if rest:
            code.append("\n".join(rest).strip("\n"))
    return imports, code


def build_imports_block(raw: list[str]) -> str:
    """Render import lines (plus any attached code snippets) as an isort-clean block."""
    imports, code = _split_import_and_code(raw)

    plain: dict[int, set[str]] = {}
    from_imports: dict[int, dict[str, set[str]]] = {}
    for imp in imports:
        if imp.startswith("from "):
            module, _, names_str = imp[5:].partition(" import ")
            names = {n.strip() for n in names_str.strip("()").split(",") if n.strip()}
            if module == "typing" and (abc := names & _ABC_NAMES):
                names -= abc
                from_imports.setdefault(_section("collections.abc"), {}).setdefault(
                    "collections.abc", set()
                ).update(abc)
            if names:
                from_imports.setdefault(_section(module), {}).setdefault(
                    module, set()
                ).update(names)
        else:
            stmt = imp.removeprefix("import ").strip()
            plain.setdefault(_section(stmt), set()).add(stmt)

    sections: list[str] = []
    for sec in sorted(plain.keys() | from_imports.keys()):
        lines = [f"import {m}" for m in sorted(plain.get(sec, ()), key=str.lower)]
        mods = from_imports.get(sec, {})
        lines += [_format_from(m, mods[m]) for m in sorted(mods, key=str.lower)]
        sections.append("\n".join(lines))

    block = "\n\n".join(sections)
    if code:
        block += "\n\n" + "\n\n".join(code)
    return block


def _collect_imports(
    entity_import_names: list[str],
    validator: ValidatorComponent | None,
    analyze: AnalyzeComponent | None,
) -> list[str]:
    raw = [f"from maskpipe.entities.entity import {', '.join(entity_import_names)}"]
    if analyze:
        raw.append("from spacy.tokens import Doc")
        raw.extend(analyze.imports)
    if validator:
        raw.extend(validator.imports)
    return raw


# ---------------------------------------------------------------------------
# Render
# ---------------------------------------------------------------------------


def render(entity: RecognizerEntity) -> str:
    validator = entity.get(ValidatorComponent)
    analyze = entity.get(AnalyzeComponent)
    patterns = entity.get(PatternsComponent)
    context = entity.get(ContextComponent)
    entity_import_names = ["Entity"]
    if patterns:
        entity_import_names.append("Pattern")
    if context:
        entity_import_names.append("ContextPattern")
    imports_block = build_imports_block(
        _collect_imports(entity_import_names, validator, analyze)
    )
    src = _env.get_template("entity.j2").render(
        identity=entity.get(IdentityComponent),
        patterns=patterns,
        context=context,
        validator=validator,
        validator_todo=entity.get(ValidatorTodoComponent),
        analyze=analyze,
        imports_block=imports_block,
    )
    return re.sub(r"\n{3,}", "\n\n", src)
