"""Small dependency-free Python code review scanner.

Checks are intentionally conservative, local AST patterns rather than
attempts at whole-program static analysis.
"""

from __future__ import annotations

import argparse
import ast
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sys
from typing import Sequence


@dataclass(frozen=True, order=True)
class Finding:
    """A rule hit with enough context to display in a PR review."""

    path: str
    line: int
    column: int
    rule: str
    severity: str
    message: str


RULES = {
    "CR001": ("medium", "Mutable default argument"),
    "CR002": ("medium", "Bare except catches system-exiting exceptions"),
    "CR003": ("high", "Dynamic code execution via eval/exec"),
    "CR004": ("high", "Subprocess launched with shell=True"),
    "CR005": ("low", "Wildcard import obscures dependencies"),
}


class _Reviewer(ast.NodeVisitor):
    def __init__(self, path: str) -> None:
        self.path = path
        self.findings: list[Finding] = []

    def report(self, node: ast.AST, rule: str, detail: str = "") -> None:
        severity, message = RULES[rule]
        self.findings.append(Finding(
            self.path,
            getattr(node, "lineno", 1),
            getattr(node, "col_offset", 0) + 1,
            rule,
            severity,
            f"{message}{': ' + detail if detail else ''}",
        ))

    @staticmethod
    def _mutable_default(value: ast.expr) -> bool:
        if isinstance(value, (ast.List, ast.Dict, ast.Set)):
            return True
        return (isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id in {"list", "dict", "set"})

    def _check_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        arguments = node.args
        positional = arguments.posonlyargs + arguments.args
        first_default = len(positional) - len(arguments.defaults)
        paired = list(zip(positional[first_default:], arguments.defaults))
        paired += [(arg, value) for arg, value in zip(
            arguments.kwonlyargs, arguments.kw_defaults) if value is not None]
        for argument, value in paired:
            if self._mutable_default(value):
                self.report(value, "CR001", f"parameter '{argument.arg}'")

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_function(node)
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None:
            self.report(node, "CR002")
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        if any(alias.name == "*" for alias in node.names):
            self.report(node, "CR005", f"module '{node.module or ''}'")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
            self.report(node, "CR003", f"call to {node.func.id}()")
        if (isinstance(node.func, ast.Attribute)
                and isinstance(node.func.value, ast.Name)
                and node.func.value.id == "subprocess"
                and node.func.attr in {"run", "call", "Popen", "check_call", "check_output"}):
            if any(kw.arg == "shell" and isinstance(kw.value, ast.Constant)
                   and kw.value.value is True for kw in node.keywords):
                self.report(node, "CR004", f"subprocess.{node.func.attr}()")
        self.generic_visit(node)


def review_source(source: str, path: str = "<input>") -> list[Finding]:
    """Return sorted findings; propagate SyntaxError for invalid Python."""
    if not isinstance(source, str):
        raise TypeError("source must be a string")
    reviewer = _Reviewer(path)
    reviewer.visit(ast.parse(source, filename=path))
    return sorted(reviewer.findings, key=lambda f: (f.line, f.column, f.rule))


def review_file(path: str | Path) -> list[Finding]:
    """Read UTF-8 Python source from disk and review it."""
    file_path = Path(path)
    return review_source(file_path.read_text(encoding="utf-8"), str(file_path))


def main(argv: Sequence[str] | None = None) -> int:
    """CLI exit codes: 0 clean, 1 findings, 2 invalid input / unreadable file."""
    parser = argparse.ArgumentParser(description="Review Python source for common pitfalls")
    parser.add_argument("files", nargs="+", help="Python files to review")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    findings: list[Finding] = []
    failed = False
    for file_name in args.files:
        try:
            findings.extend(review_file(file_name))
        except (OSError, UnicodeError, SyntaxError) as exc:
            failed = True
            print(f"Cannot review {file_name}: {exc}", file=sys.stderr)

    findings.sort(key=lambda f: (f.path, f.line, f.column, f.rule))
    if args.format == "json":
        print(json.dumps([asdict(item) for item in findings], indent=2))
    else:
        for item in findings:
            print(f"{item.path}:{item.line}:{item.column}: "
                  f"{item.rule} [{item.severity}] {item.message}")
        print(f"Review complete: {len(findings)} finding(s)")
    if failed:
        return 2
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
