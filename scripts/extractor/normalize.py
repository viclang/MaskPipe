"""Output normalization passes — exist because we care how generated code looks.

Change this file when adjusting formatting, sorting, or whitespace rules in
generated entity files.
"""

import ast
import re


def fix_blank_lines(src: str) -> str:
    src = re.sub(r"\n+(def |class )", r"\n\n\1", src)
    return src.lstrip("\n")


def _natural_sort_key(node: ast.expr) -> tuple:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return (0, node.value, "")
        if isinstance(node.value, str):
            parts = re.split(r"(\d+)", node.value)
            return (1,) + tuple(int(p) if p.isdigit() else p.lower() for p in parts)
    return (2, 0, ast.unparse(node))


class _SetLiteralSorter(ast.NodeTransformer):
    def visit_Set(self, node: ast.Set) -> ast.Set:
        self.generic_visit(node)
        try:
            node.elts = sorted(node.elts, key=_natural_sort_key)
        except Exception:  # noqa: BLE001, S110 - leave unsortable literals as-is
            pass
        return node


def sort_set_literals(src: str) -> str:
    """Sort set literal elements in natural order (numeric chunks sorted as ints) for
    deterministic output."""
    tree = ast.parse(src)
    _SetLiteralSorter().visit(tree)
    ast.fix_missing_locations(tree)
    return unparse(tree)


# ---------------------------------------------------------------------------
# Lint-clean rewrites — generated code must pass `ruff check` without fixes.
# Each transformer mirrors one ruff rule that copied Presidio code tends to trip.
# ---------------------------------------------------------------------------

# typing aliases replaced by builtins (UP006) — only applied to names imported from
# typing.
_TYPING_BUILTINS = {
    "List": "list",
    "Dict": "dict",
    "Set": "set",
    "FrozenSet": "frozenset",
    "Tuple": "tuple",
    "Type": "type",
}


class _Unparser(ast._Unparser):  # type: ignore[name-defined]
    """ast.unparse, minus the redundant parentheses around a sole generator argument.

    Avoids UP034.

    Python <3.13 renders `f(x for x in y)` as `f((x for x in y))`.
    """

    def visit_Call(self, node: ast.Call) -> None:
        if (
            len(node.args) == 1
            and not node.keywords
            and isinstance(node.args[0], ast.GeneratorExp)
        ):
            self.set_precedence(ast._Precedence.ATOM, node.func)  # type: ignore[attr-defined]
            self.traverse(node.func)
            self.traverse(node.args[0])
            return
        super().visit_Call(node)


def unparse(tree: ast.AST) -> str:
    return _Unparser().visit(tree)


def _is_bool_const(node: ast.AST | None, value: bool) -> bool:
    return isinstance(node, ast.Constant) and node.value is value


def _returns_bool(stmts: list[ast.stmt]) -> bool | None:
    """True/False when stmts is exactly `return True` / `return False`, else None."""
    if len(stmts) == 1 and isinstance(stmts[0], ast.Return):
        for value in (True, False):
            if _is_bool_const(stmts[0].value, value):
                return value
    return None


_BOOL_CALLS = {"all", "any", "bool", "callable", "hasattr", "isinstance", "issubclass"}

_INVERSE_CMP: dict[type, type] = {
    ast.Eq: ast.NotEq,
    ast.NotEq: ast.Eq,
    ast.In: ast.NotIn,
    ast.NotIn: ast.In,
    ast.Is: ast.IsNot,
    ast.IsNot: ast.Is,
    ast.Lt: ast.GtE,
    ast.GtE: ast.Lt,
    ast.Gt: ast.LtE,
    ast.LtE: ast.Gt,
}


def _is_boolish(node: ast.expr) -> bool:
    if isinstance(node, ast.Compare) or (
        isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not)
    ):
        return True
    if isinstance(node, ast.BoolOp):
        return all(_is_boolish(v) for v in node.values)
    if isinstance(node, ast.Call):
        func = node.func
        if isinstance(func, ast.Name):
            return func.id in _BOOL_CALLS
        if isinstance(func, ast.Attribute):
            return func.attr.startswith(("is", "startswith", "endswith"))
    return False


def _as_bool(node: ast.expr) -> ast.expr:
    if _is_boolish(node):
        return node
    return ast.Call(func=ast.Name(id="bool", ctx=ast.Load()), args=[node], keywords=[])


def _negate(node: ast.expr) -> ast.expr:
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return _as_bool(node.operand)
    if isinstance(node, ast.Compare) and len(node.ops) == 1:
        return ast.Compare(
            left=node.left,
            ops=[_INVERSE_CMP[type(node.ops[0])]()],
            comparators=node.comparators,
        )
    return ast.UnaryOp(op=ast.Not(), operand=node)


def _and(a: ast.expr, b: ast.expr) -> ast.BoolOp:
    values: list[ast.expr] = []
    for v in (a, b):
        values.extend(
            v.values if isinstance(v, ast.BoolOp) and isinstance(v.op, ast.And) else [v]
        )
    return ast.BoolOp(op=ast.And(), values=values)


def _dump_stmts(stmts: list[ast.stmt]) -> list[str]:
    return [ast.dump(s) for s in stmts]


def _or_values(node: ast.expr) -> list[ast.expr]:
    return (
        node.values
        if isinstance(node, ast.BoolOp) and isinstance(node.op, ast.Or)
        else [node]
    )


def _affix_call_key(node: ast.expr) -> str | None:
    """Identity of a `<receiver>.startswith(x)` / `.endswith(x)` call, for merging; None
    otherwise."""
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr in ("startswith", "endswith")
        and len(node.args) == 1
        and not node.keywords
        and not isinstance(node.args[0], ast.Starred)
    ):
        return f"{ast.dump(node.func.value)}.{node.func.attr}"
    return None


class _LintFixer(ast.NodeTransformer):
    def __init__(self, typing_names: set[str]):
        self.typing_names = typing_names

    # SIM102: `if a:` whose whole body is `if b:` → `if a and b:`
    # SIM114: `if a: X` / `elif b: X` with identical bodies → `if a or b: X`
    def visit_If(self, node: ast.If) -> ast.If:
        self.generic_visit(node)
        while (
            len(node.orelse) == 1
            and isinstance(node.orelse[0], ast.If)
            and _dump_stmts(node.orelse[0].body) == _dump_stmts(node.body)
        ):
            elif_ = node.orelse[0]
            node.test = ast.BoolOp(
                op=ast.Or(), values=[*_or_values(node.test), *_or_values(elif_.test)]
            )
            node.orelse = elif_.orelse
        while (
            not node.orelse
            and len(node.body) == 1
            and isinstance(node.body[0], ast.If)
            and not node.body[0].orelse
        ):
            inner = node.body[0]
            node.test, node.body = _and(node.test, inner.test), inner.body
        return node

    # SIM103: `if c: return X` + `return not X` → `return c` (or its negation)
    def generic_visit(self, node: ast.AST) -> ast.AST:
        super().generic_visit(node)
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list) and stmts and isinstance(stmts[0], ast.stmt):
                setattr(node, field, self._fold_bool_returns(stmts))
        return node

    @staticmethod
    def _fold_bool_returns(stmts: list[ast.stmt]) -> list[ast.stmt]:
        out: list[ast.stmt] = []
        i = 0
        while i < len(stmts):
            stmt = stmts[i]
            if (
                isinstance(stmt, ast.If)
                and (when_true := _returns_bool(stmt.body)) is not None
            ):
                if stmt.orelse:
                    other, consumed = _returns_bool(stmt.orelse), 1
                elif i + 1 < len(stmts):
                    other, consumed = _returns_bool(stmts[i + 1 : i + 2]), 2
                else:
                    other, consumed = None, 1
                if other is not None and other is not when_true:
                    expr = _as_bool(stmt.test) if when_true else _negate(stmt.test)
                    out.append(ast.Return(value=expr))
                    i += consumed
                    continue
            out.append(stmt)
            i += 1
        return out

    # SIM210 / SIM211: `True if c else False` → `c`, `False if c else True` → `not c`
    def visit_IfExp(self, node: ast.IfExp) -> ast.expr:
        self.generic_visit(node)
        if _is_bool_const(node.body, True) and _is_bool_const(node.orelse, False):
            return _as_bool(node.test)
        if _is_bool_const(node.body, False) and _is_bool_const(node.orelse, True):
            return _negate(node.test)
        return node

    # PIE810: `s.startswith(a) or s.startswith(b)` → `s.startswith((a, b))`
    def visit_BoolOp(self, node: ast.BoolOp) -> ast.expr:
        self.generic_visit(node)
        if not isinstance(node.op, ast.Or):
            return node
        values: list[ast.expr] = []
        for value in node.values:
            prev = values[-1] if values else None
            if (
                (key := _affix_call_key(value))
                and prev is not None
                and _affix_call_key(prev) == key
            ):
                # Either side may already be a tuple: s.startswith(("a", "b"))
                elts = [
                    elt
                    for call in (prev, value)
                    for arg in call.args  # type: ignore[attr-defined]
                    for elt in (arg.elts if isinstance(arg, ast.Tuple) else [arg])
                ]
                prev.args = [ast.Tuple(elts=elts, ctx=ast.Load())]  # type: ignore[attr-defined]
                continue
            values.append(value)
        return values[0] if len(values) == 1 else ast.BoolOp(op=ast.Or(), values=values)

    # PIE808: range(0, n) → range(n)
    def visit_Call(self, node: ast.Call) -> ast.expr:
        self.generic_visit(node)
        # bool(<already boolean>) → <already boolean>
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "bool"
            and len(node.args) == 1
            and not node.keywords
            and _is_boolish(node.args[0])
        ):
            return node.args[0]
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "range"
            and len(node.args) == 2
            and not node.keywords
            and isinstance(node.args[0], ast.Constant)
            and type(node.args[0].value) is int
            and node.args[0].value == 0
        ):
            node.args = node.args[1:]
        # B905: zip() without an explicit strict= — keep Presidio's truncating behaviour
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "zip"
            and len(node.args) >= 2
            and not any(isinstance(a, ast.Starred) for a in node.args)
            and not any(kw.arg == "strict" for kw in node.keywords)
        ):
            node.keywords.append(
                ast.keyword(arg="strict", value=ast.Constant(value=False))
            )
        return node

    # PLC0208: iterate over a tuple, not a set literal
    def _tuple_iter(self, node):
        self.generic_visit(node)
        if isinstance(node.iter, ast.Set):
            node.iter = ast.Tuple(elts=node.iter.elts, ctx=ast.Load())
        return node

    visit_For = visit_comprehension = _tuple_iter

    # UP045: Optional[X] → X | None (only when Optional is imported from typing)
    def visit_Subscript(self, node: ast.Subscript) -> ast.expr:
        self.generic_visit(node)
        if (
            isinstance(node.value, ast.Name)
            and node.value.id == "Optional"
            and "Optional" in self.typing_names
        ):
            return ast.BinOp(left=node.slice, op=ast.BitOr(), right=ast.Constant(None))
        return node

    # UP006: List[int] → list[int]
    def visit_Name(self, node: ast.Name) -> ast.Name:
        if node.id in self.typing_names and node.id in _TYPING_BUILTINS:
            node.id = _TYPING_BUILTINS[node.id]
        return node


def _typing_imports(imports: list[str]) -> set[str]:
    names: set[str] = set()
    for imp in imports:
        if imp.startswith("from typing import "):
            names.update(
                n.strip() for n in imp.removeprefix("from typing import ").split(",")
            )
    return names


def normalize_source(src: str, imports: list[str]) -> str:
    """Final pass over extracted code: deterministic set order plus lint-clean rewrites.

    `imports` are the import lines the code will be emitted with; they tell which
    names come from `typing`. Callers should drop now-unused imports afterwards.
    """
    tree = ast.parse(src)
    _SetLiteralSorter().visit(tree)
    _LintFixer(_typing_imports(imports)).visit(tree)
    ast.fix_missing_locations(tree)
    return fix_blank_lines(unparse(tree))
