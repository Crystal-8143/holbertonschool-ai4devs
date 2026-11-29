"""Behavior and command-line tests for the new code review feature."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from code_review import review_file, review_source, main  # noqa: E402


class ReviewSourceTests(unittest.TestCase):
    def test_clean_source(self):
        self.assertEqual(review_source("def add(x, y=0):\n    return x + y\n"), [])

    def test_mutable_default_list(self):
        found = review_source("def f(items=[]):\n    return items\n")
        self.assertEqual([(f.rule, f.line, f.severity) for f in found],
                         [("CR001", 1, "medium")])
        self.assertIn("items", found[0].message)

    def test_mutable_dict_and_keyword_only_set(self):
        found = review_source("def f(x={}, *, y=set()):\n    pass\n")
        self.assertEqual([f.rule for f in found], ["CR001", "CR001"])
        self.assertIn("'y'", found[1].message)

    def test_async_function_and_positional_only(self):
        found = review_source("async def f(a, b=[], /):\n    return b\n")
        self.assertEqual([f.rule for f in found], ["CR001"])

    def test_bare_except(self):
        found = review_source("try:\n    pass\nexcept:\n    pass\n")
        self.assertEqual((found[0].rule, found[0].line), ("CR002", 3))

    def test_specific_except_is_clean(self):
        self.assertEqual(review_source("try:\n    pass\nexcept ValueError:\n    pass\n"), [])

    def test_eval_and_exec(self):
        found = review_source("x = eval('1')\nexec('print(1)')\n")
        self.assertEqual([f.rule for f in found], ["CR003", "CR003"])
        self.assertTrue(all(f.severity == "high" for f in found))

    def test_shell_true_only(self):
        found = review_source("import subprocess\nsubprocess.run('echo ok', shell=True)\n"
                              "subprocess.run(['echo', 'ok'], shell=False)\n")
        self.assertEqual([(f.rule, f.line) for f in found], [("CR004", 2)])

    def test_wildcard_import(self):
        found = review_source("from math import *\n", "sample.py")
        self.assertEqual((found[0].rule, found[0].path), ("CR005", "sample.py"))

    def test_order_by_source_position(self):
        found = review_source("exec('x')\nfrom math import *\n")
        self.assertEqual([f.line for f in found], [1, 2])

    def test_invalid_python_raises_syntax_error(self):
        with self.assertRaises(SyntaxError):
            review_source("def f(:\n    pass\n")

    def test_non_string_input_rejected(self):
        with self.assertRaises(TypeError):
            review_source(None)


class FileAndCliTests(unittest.TestCase):
    def test_review_file_and_json_cli(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.py"
            path.write_text("value = eval('2 + 2')\n", encoding="utf-8")
            self.assertEqual(review_file(path)[0].rule, "CR003")
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = main([str(path), "--format", "json"])
            self.assertEqual(exit_code, 1)
            self.assertEqual(json.loads(output.getvalue())[0]["rule"], "CR003")

    def test_clean_cli_exit_zero(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.py"
            path.write_text("result = 2 + 2\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(path)]), 0)

    def test_cli_missing_file_exit_two(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "missing.py"
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(path)]), 2)

    def test_cli_syntax_error_exit_two(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "broken.py"
            path.write_text("def f(:\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(path)]), 2)

    def test_cli_multiple_files_reports_sorted(self):
        with tempfile.TemporaryDirectory() as folder:
            path_a = Path(folder) / "a.py"
            path_b = Path(folder) / "b.py"
            path_a.write_text("from math import *\n", encoding="utf-8")
            path_b.write_text("eval('0')\n", encoding="utf-8")
            output = io.StringIO()
            with redirect_stdout(output):
                self.assertEqual(main([str(path_b), str(path_a)]), 1)
            self.assertLess(output.getvalue().find("a.py"), output.getvalue().find("b.py"))


if __name__ == "__main__":
    unittest.main()
