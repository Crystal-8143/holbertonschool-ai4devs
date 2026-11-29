# Python Code Review Scanner

This self-contained feature demonstrates automated checks as part of the Holberton
AI Code Review Simulator project. Requires Python 3.10+ and no external packages.

## Usage

From the `ai_code_review_simulator/` directory:

```bash
python code_review.py example.py
python code_review.py --format json example.py other.py
python -m unittest discover -s tests -p 'test_*.py' -v
```

Rule ID | Severity | What it flags
--- | --- | ---
CR001 | Medium | Mutable list/dict/set defaults for positional or keyword-only parameters
CR002 | Medium | Bare `except:` handlers
CR003 | High | Direct `eval()` or `exec()` calls
CR004 | High | Direct `subprocess.*` calls with literal `shell=True`
CR005 | Low | `from module import *`

Exit codes are **0** for clean, **1** when findings are present, and **2**
when any source file cannot be read or parsed. Output is either readable text
or a JSON array of findings with file, position, rule, severity, and message.

The rules are intentionally heuristic and do not resolve renamed imports,
shadowed built-ins, aliases, or data flow; findings need human review.
