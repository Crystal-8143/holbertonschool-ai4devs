# Pull Request: Add Python Code Review Scanner

## Summary

Adds a dependency-free Python code-review feature to `ai_code_review_simulator`.
The new AST-based scanner flags five common security and maintainability
patterns, reports source line/column and severity, and supports both human-
readable and JSON output. It can review one or more Python files from the CLI.

## Changes

- Added `code_review.py` (**150 LOC**) with these review rules:
  - **CR001 (Medium):** Mutable `list`, `dict`, or `set` default arguments.
  - **CR002 (Medium):** Bare `except:` clauses.
  - **CR003 (High):** Direct `eval()` and `exec()` calls.
  - **CR004 (High):** Direct `subprocess` calls with literal `shell=True`.
  - **CR005 (Low):** Wildcard imports (`from module import *`).
- Added file path, line number, column, rule ID, severity, and explanation
  to each finding, with deterministic sorting.
- Added text and JSON command-line output and meaningful exit codes:
  `0` = no findings, `1` = findings, `2` = file or syntax error.
- Added `tests/test_code_review.py` with **17 automated tests** covering the
  rules, clean code, async/keyword-only cases, JSON, multi-file output,
  syntax errors, and missing files.
- Added `README.md` with setup, usage, rule reference, and scope limitations.

## Context and Motivation

This feature provides a practical demonstration of review automation for the
Holberton AI4Devs `ai_code_review_simulator` assignment. It helps reviewers
identify potential issues before a pull request is merged, and provides
structured results suitable for future CI or review-assistant integrations.

**Related issue:** Course assignment "Create a Pull Request"; no issue number
was supplied (do not claim an issue link).

## How to Test

From the repository root:

```bash
python -m unittest discover -s ai_code_review_simulator/tests -p 'test_*.py' -v
python ai_code_review_simulator/code_review.py --format json ai_code_review_simulator/code_review.py
```

**Validation performed:** 17 new automated tests passed (0 failures).
The new module was also syntax-checked and run from the command line.

**Existing test suites:** Not available in the supplied workspace, so their
status cannot be asserted. After merging the files into the real repository,
run its existing tests/CI before requesting merge.

## Notes for Reviewers

- No third-party dependencies; requires Python 3.10+.
- The scanner is heuristic rather than full static analysis: it does not
  resolve import aliases, shadowed built-ins, or dynamic data flow.
- This package contains proposed PR files; a remote GitHub pull request has
  not been created or pushed from this environment.
