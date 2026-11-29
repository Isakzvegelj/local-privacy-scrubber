import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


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

    def test_manifest_cannot_overwrite_input_even_with_force(self):
        for force in ([], ["--force"]):
            with self.subTest(force=bool(force)), tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
                output = Path(directory) / "result.txt"
                source = output.with_suffix(".txt.json")
                source.write_text("Contact alice@example.com", encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, str(SCRUB), str(source), "--no-model", "-o", str(output), *force],
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(result.returncode, 3, result.stderr)
                self.assertEqual(source.read_text(), "Contact alice@example.com")
                self.assertFalse(output.exists())

    def test_existing_manifest_is_not_overwritten_without_force(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            output = Path(directory) / "result.txt"
            manifest = output.with_suffix(".txt.json")
            manifest.write_text("keep this", encoding="utf-8")
            command = [sys.executable, str(SCRUB), "--stdin", "--no-model", "-o", str(output)]
            result = subprocess.run(
                command,
                input="alice@example.com\n",
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertEqual(manifest.read_text(), "keep this")
            self.assertFalse(output.exists())
            replaced = subprocess.run(
                [*command, "--force"], input="alice@example.com\n", text=True, capture_output=True, check=False
            )
            self.assertEqual(replaced.returncode, 0, replaced.stderr)
            self.assertEqual(output.read_text(), "[REDACTED:EMAIL]\n")
            self.assertEqual(json.loads(manifest.read_text())["entities_redacted"], 1)

    def test_force_rejects_manifest_hardlinked_to_input(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            source = Path(directory) / "source.txt"
            source.write_text("Contact alice@example.com", encoding="utf-8")
            output = source.with_name("result.txt")
            output.with_suffix(".txt.json").hardlink_to(source)
            result = subprocess.run(
                [sys.executable, str(SCRUB), str(source), "--no-model", "-o", str(output), "--force"],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 3, result.stderr)
            self.assertEqual(source.read_text(), "Contact alice@example.com")
            self.assertFalse(output.exists())

    def test_manifest_collision_during_write_cleans_up_new_output(self):
        import scrub

        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            output = Path(directory) / "result.txt"
            manifest = output.with_suffix(".txt.json")
            manifest.write_text("another writer's manifest", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                scrub.write_outputs(output, manifest, "scrubbed", "{}", force=False)
            self.assertEqual(manifest.read_text(), "another writer's manifest")
            self.assertFalse(output.exists())

    def test_force_rolls_back_if_second_replacement_fails(self):
        import scrub

        replace = Path.replace
        for existing in (False, True):
            with self.subTest(existing=existing), tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
                output = Path(directory) / "result.txt"
                manifest = output.with_suffix(".txt.json")
                if existing:
                    output.write_text("previous text", encoding="utf-8")
                    manifest.write_text("previous manifest", encoding="utf-8")
                replacements = []

                def fail_second_replacement(stage, destination):
                    replacements.append(destination)
                    if len(replacements) == 2:
                        raise PermissionError("fixture replacement failure")
                    return replace(stage, destination)

                with patch.object(Path, "replace", fail_second_replacement):
                    with self.assertRaisesRegex(PermissionError, "fixture replacement failure"):
                        scrub.write_outputs(output, manifest, "new text", "{}", force=True)
                if existing:
                    self.assertEqual(output.read_text(), "previous text")
                    self.assertEqual(manifest.read_text(), "previous manifest")
                else:
                    self.assertFalse(output.exists())
                    self.assertFalse(manifest.exists())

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

    def test_deterministic_overlaps_redact_the_full_detected_range(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "tests") as directory:
            output = Path(directory) / "result.txt"
            secret = "password=555-010 1234"
            result = subprocess.run(
                [sys.executable, str(SCRUB), "--stdin", "--no-model", "-o", str(output)],
                input=f"Test {secret}.\n", text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(output.read_text(), "Test [REDACTED:API_KEY_OR_TOKEN].\n")
            items = json.loads(output.with_suffix(".txt.json").read_text())["items"]
            self.assertEqual(items, [{"label": "api_key_or_token", "score": 1.0, "original_length": len(secret)}])

    def test_model_detection_can_extend_a_deterministic_span(self):
        import scrub

        text = "Test a@example.com-123 !"
        end = text.index(" !")
        model = [{"start": text.index("com"), "end": end, "label": "account number", "score": 0.9}]
        with patch.object(scrub, "model_entities", return_value=model):
            clean, items = scrub.scrub(text, threshold=0.45)
        self.assertEqual(clean, "Test [REDACTED:EMAIL] !")
        self.assertEqual(items[0]["original_length"], end - len("Test "))

    def test_overlap_chain_keeps_separate_adjacent_span(self):
        import scrub

        entities = [
            {"start": 7, "end": 10, "label": "third", "score": 0.9},
            {"start": 0, "end": 5, "label": "first", "score": 0.8},
            {"start": 10, "end": 13, "label": "adjacent", "score": 1.0},
            {"start": 4, "end": 8, "label": "second", "score": 0.9},
        ]
        spans = scrub.merge_entities(entities)
        self.assertEqual([(span["start"], span["end"], span["label"]) for span in spans],
                         [(0, 10, "second"), (10, 13, "adjacent")])


if __name__ == "__main__":
    unittest.main()
