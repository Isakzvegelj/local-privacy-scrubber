import json
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRUB = ROOT / "scrub.py"


class ScrubTests(unittest.TestCase):
    def test_version_flag(self):
        result = subprocess.run(
            [sys.executable, str(SCRUB), "--version"],
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertRegex(result.stdout.strip(), r"^local-privacy-scrubber \d+\.\d+\.\d+$")

    def test_no_model_redacts_sensitive_text(self):
        import scrub

        text = "Contact Alice Example at alice@example.com or +386 51 603 858."
        entities = scrub.merge_entities(scrub.regex_entities(text))
        parts, cursor, manifest = [], 0, []
        for entity in entities:
            parts += [text[cursor:entity["start"]], f"[REDACTED:{entity['label'].upper()}]"]
            manifest.append(entity)
            cursor = entity["end"]
        clean = "".join(parts) + text[cursor:]

        self.assertNotIn("alice@example.com", clean)
        self.assertNotIn("+386 51 603 858", clean)
        self.assertEqual([item["label"] for item in manifest], ["email", "phone"])

    def test_stdin_mode_writes_scrubbed_text_and_manifest(self):
        output = ROOT / "tests" / "tmp-output.txt"
        manifest = output.with_suffix(output.suffix + ".json")
        try:
            result = subprocess.run(
                [sys.executable, str(SCRUB), "--stdin", "--no-model", "-o", str(output)],
                input="Name: Alice Example\nEmail: alice@example.com\n",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("wrote", result.stdout)
            self.assertEqual(
                output.read_text(),
                "Name: Alice Example\nEmail: [REDACTED:EMAIL]\n",
            )
            data = json.loads(manifest.read_text())
            self.assertEqual(data["input"], "<stdin>")
            self.assertEqual(data["model"], None)
            self.assertEqual(data["entities_redacted"], 1)
        finally:
            output.unlink(missing_ok=True)
            manifest.unlink(missing_ok=True)

    def test_stdin_requires_nonempty_text(self):
        result = subprocess.run(
            [sys.executable, str(SCRUB), "--stdin", "--no-model"],
            input="",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("no text", result.stderr)

    def test_existing_output_is_not_overwritten_without_force(self):
        output = ROOT / "tests" / "existing-output.txt"
        output.write_text("keep this", encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, str(SCRUB), "--stdin", "--no-model", "-o", str(output)],
                input="alice@example.com\n",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 3)
            self.assertIn("refusing to overwrite", result.stderr.lower())
            self.assertEqual(output.read_text(), "keep this")
        finally:
            output.unlink(missing_ok=True)

    def test_stdout_mode_returns_only_scrubbed_text(self):
        result = subprocess.run(
            [sys.executable, str(SCRUB), "--stdin", "--no-model", "--stdout"],
            input="Email: alice@example.com\n",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "Email: [REDACTED:EMAIL]\n")
        self.assertIn("redacted 1 spans", result.stderr)


if __name__ == "__main__":
    unittest.main()
