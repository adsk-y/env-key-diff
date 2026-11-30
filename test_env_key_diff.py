import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

import env_key_diff


class ParseEnvTests(unittest.TestCase):
    def test_comments_exports_and_quotes(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.env"
            path.write_text(
                '# a comment\n\nexport API_URL="https://example.test"\n'
                "TOKEN='secret'\nDEBUG=1\nDEBUG=0\n",
                encoding="utf-8",
            )
            self.assertEqual(
                env_key_diff.parse_env(path),
                {"API_URL": "https://example.test", "TOKEN": "secret", "DEBUG": "0"},
            )

    def test_invalid_line_is_reported_with_location(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.env"
            path.write_text("OK=1\nnot a key\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "bad.env:2"):
                env_key_diff.parse_env(path)


class CompareTests(unittest.TestCase):
    def test_added_removed_and_changed_are_sorted(self):
        self.assertEqual(
            env_key_diff.compare({"B": "1", "C": "old", "D": "x"}, {"A": "2", "C": "new"}),
            {"added": ["A"], "removed": ["B", "D"], "changed": ["C"]},
        )


class MainTests(unittest.TestCase):
    def test_text_and_json_output(self):
        with TemporaryDirectory() as tmp:
            old = Path(tmp) / "old.env"
            new = Path(tmp) / "new.env"
            old.write_text("SHARED=same\nCHANGED=before\nGONE=1\n", encoding="utf-8")
            new.write_text("SHARED=same\nCHANGED=after\nADDED=1\n", encoding="utf-8")

            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(env_key_diff.main([str(old), str(new)]), 0)
            self.assertEqual(
                out.getvalue(),
                "added: ADDED\nremoved: GONE\nchanged: CHANGED\n",
            )

            out = io.StringIO()
            with redirect_stdout(out):
                env_key_diff.main([str(old), str(new), "--json", "--show-values"])
            self.assertEqual(
                json.loads(out.getvalue()),
                {
                    "added": ["ADDED"],
                    "removed": ["GONE"],
                    "changed": ["CHANGED"],
                    "changed_values": {"CHANGED": ["before", "after"]},
                },
            )


if __name__ == "__main__":
    unittest.main()
