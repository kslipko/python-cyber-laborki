"""Testy poprawek bezpieczeństwa w reports.py."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import reports


class ReportPathTest(unittest.TestCase):
    def test_traversal_rejected(self):
        with self.assertRaises(ValueError):
            reports.report_path("../data/settings.txt")

    def test_absolute_rejected(self):
        with self.assertRaises(ValueError):
            reports.report_path("/etc/passwd")

    def test_symlink_outside_rejected(self):
        with tempfile.TemporaryDirectory() as top:
            base = Path(top, "reports")
            base.mkdir()
            (base / "link").symlink_to("/etc")
            with mock.patch.object(reports, "REPORTS_DIR", str(base)):
                with self.assertRaises(ValueError):
                    reports.report_path("link/passwd")
                self.assertEqual(reports.report_path("a.txt"),
                                 (base / "a.txt").resolve())



class HeadersTest(unittest.TestCase):
    def test_token_from_environment(self):
        with mock.patch.dict(os.environ, {"A34_TOKEN": "token-testowy"}):
            self.assertEqual(reports.headers()["Authorization"],
                             "Bearer token-testowy")

    def test_missing_variable(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(RuntimeError):
                reports.headers()

    def test_no_token_in_code(self):
        source = Path(reports.__file__).read_text(encoding="utf-8")
        self.assertNotIn("a34-szkola", source)
        self.assertEqual(reports.TOKEN_VAR, "A34_TOKEN")



class AlarmThresholdTest(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(reports.alarm_threshold("1"), 1)
        self.assertEqual(reports.alarm_threshold("1000"), 1000)
        self.assertEqual(reports.alarm_threshold("5"), 5)

    def test_out_of_range(self):
        for text in ("0", "-5", "1001", "1000000"):
            with self.assertRaises(ValueError, msg=text):
                reports.alarm_threshold(text)

    def test_not_a_number(self):
        for text in ("abc", "", "1e3", "+5", "1_000", "٥", "5.0"):
            with self.assertRaises(ValueError, msg=text):
                reports.alarm_threshold(text)



class Payload:
    """Obiekt, który przy rozpakowaniu przez pickle tworzy plik-ślad."""

    def __init__(self, marker):
        self.marker = marker

    def __reduce__(self):
        return (open, (self.marker, "w"))


class NoCodeExecutionTest(unittest.TestCase):
    def test_settings_with_code_rejected(self):
        with tempfile.TemporaryDirectory() as top:
            marker = os.path.join(top, "WYKONANO")
            settings = os.path.join(top, "settings.txt")
            with open(settings, "w", encoding="utf-8") as file:
                file.write(f"__import__('pathlib').Path({marker!r}).touch()")
            with self.assertRaises(ValueError):
                reports.load_settings(settings)
            self.assertFalse(os.path.exists(marker))

    def test_settings_json(self):
        self.assertEqual(reports.load_settings("data/settings.txt")["threshold"], 3)

    def test_memory_roundtrip(self):
        with tempfile.TemporaryDirectory() as top:
            path = os.path.join(top, "memory.json")
            reports.save_memory(["198.51.100.23"], path)
            self.assertEqual(reports.load_memory(path), ["198.51.100.23"])
            with open(path, encoding="utf-8") as file:
                self.assertIn("198.51.100.23", file.read())

    def test_malicious_memory_not_executed(self):
        import pickle
        with tempfile.TemporaryDirectory() as top:
            marker = os.path.join(top, "WYKONANO")
            path = os.path.join(top, "memory.json")
            with open(path, "wb") as file:
                pickle.dump(Payload(marker), file)
            with self.assertRaises(ValueError):
                reports.load_memory(path)
            self.assertFalse(os.path.exists(marker))


if __name__ == "__main__":
    unittest.main()
