"""Testy zastępujące sprawdzarkę check.py (oryginał niedostępny).

Uruchom z katalogu L07:  python3 -m unittest discover -s tests -v
"""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import task2_port, task3_parse, task4_report, task4b_refactor  # noqa: E402
import task5_permissions as perm, task6_mask as mask, task7_hash  # noqa: E402


class Task2(unittest.TestCase):
    def test_table(self):
        cases = {"22": "port 22: ssh", " 80 ": "port 80: http",
                 "8080": "port 8080: usługa nieznana",
                 "abc": 'błąd: "abc" nie jest liczbą',
                 "70000": "błąd: port 70000 poza zakresem od 1 do 65535",
                 "0": "błąd: port 0 poza zakresem od 1 do 65535"}
        for text, expected in cases.items():
            self.assertEqual(task2_port.describe_port(text), expected)

    def test_extra_not_numbers(self):
        for text in ["²", "١٢", "4_43", "-22", "+22", ""]:
            self.assertIn("nie jest liczbą", task2_port.describe_port(text))

    def run_main(self, data):
        return subprocess.run([sys.executable, "task2_port.py"], input=data,
                              capture_output=True, text=True, timeout=5)

    def test_main_session(self):
        out = self.run_main("22\nabc\n\n99\n")
        self.assertEqual(out.stdout,
                         'port 22: ssh\nbłąd: "abc" nie jest liczbą\n')

    def test_main_eof(self):
        out = self.run_main("22\n²")
        self.assertEqual(out.returncode, 0)
        self.assertEqual(out.stdout.splitlines()[-1], 'błąd: "²" nie jest liczbą')


class Task3(unittest.TestCase):
    def test_example(self):
        d = task3_parse.parse_line("Sep 15 08:14:22 srv sshd[2210]: Failed "
                                   "password for admin from 10.0.0.55 port "
                                   "51322 ssh2")
        self.assertEqual(d, {"time": "Sep 15 08:14:22", "host": "srv",
                             "pid": 2210, "result": "Failed",
                             "method": "password", "user": "admin",
                             "invalid_user": False, "address": "10.0.0.55",
                             "port": 51322})

    def test_variants(self):
        d = task3_parse.parse_line("Sep  9 21:41:02 srv sshd[1]: Failed "
                                   "password for invalid user test from "
                                   "198.51.100.23 port 5 ssh2")
        self.assertEqual((d["time"], d["user"], d["invalid_user"]),
                         ("Sep  9 21:41:02", "test", True))
        d = task3_parse.parse_line("Sep 10 08:02:44 srv sshd[2]: Accepted "
                                   "publickey for backup from 10.0.0.12 port "
                                   "50190 ssh2: RSA SHA256:abc")
        self.assertEqual((d["result"], d["method"]), ("Accepted", "publickey"))

    def test_broken_lines(self):
        with open("data/auth_l7.log", encoding="utf-8") as f:
            rows = f.read().splitlines()
        bad = [n for n, r in enumerate(rows, 1) if task3_parse.parse_line(r) is None]
        self.assertEqual(bad, [9, 22, 31])
        for junk in ["", "xyz", "Sep 10 01:00:00 srv CRON[1]: session opened"]:
            self.assertIsNone(task3_parse.parse_line(junk))


EXPECTED_REPORT = """wierszy w pliku: 40
wpisy o logowaniu: 37 (nieudane: 26, udane: 11)
odrzucone wiersze: 3 (numery: 9, 22, 31)
nieudane logowania według konta:
  root: 8
  test: 2 (konto nie istnieje)
  oracle: 2 (konto nie istnieje)
  sekretariat: 1
  admin: 9
  guest: 2 (konto nie istnieje)
  nauczyciel07: 1
  backup: 1
udane logowania:
  Sep  9 21:58:02 nauczyciel07 z 10.0.0.23 (password)
  Sep  9 22:14:05 backup z 10.0.0.12 (publickey)
  Sep  9 22:32:04 sekretariat z 10.0.0.31 (password)
  Sep 10 01:20:56 admin z 203.0.113.77 (password)
  Sep 10 07:41:30 nauczyciel07 z 10.0.0.23 (password)
  Sep 10 07:55:09 nauczyciel07 z 10.0.0.23 (password)
  Sep 10 08:02:44 backup z 10.0.0.12 (publickey)
  Sep 10 08:14:25 admin z 10.0.0.55 (password)
  Sep 10 09:03:47 sekretariat z 10.0.0.31 (password)
  Sep 10 10:31:02 backup z 10.0.0.12 (password)
  Sep 10 12:00:00 nauczyciel07 z 10.0.0.23 (password)""".splitlines()


class Task4(unittest.TestCase):
    def test_report(self):
        self.assertEqual(task4_report.report("data/auth_l7.log"), EXPECTED_REPORT)

    def test_empty_file(self):
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            name = f.name
        try:
            self.assertEqual(task4_report.report(name), [
                "wierszy w pliku: 0",
                "wpisy o logowaniu: 0 (nieudane: 0, udane: 0)",
                "odrzucone wiersze: 0",
                "nieudane logowania według konta:", "udane logowania:"])
        finally:
            os.unlink(name)


class Task4b(unittest.TestCase):
    def test_behaviour(self):
        f = task4b_refactor.user_and_address
        self.assertEqual(f("Sep 15 08:14:22 srv sshd[2210]: Failed password "
                           "for admin from 10.0.0.55 port 51322 ssh2"),
                         "admin 10.0.0.55")
        self.assertEqual(f("Sep 10 00:02:31 srv sshd[2161]: Failed password "
                           "for invalid user guest from"), "")
        self.assertEqual(f("krótki"), "")

    def test_style(self):
        src = Path("task4b_refactor.py").read_text(encoding="utf-8")
        self.assertTrue(all(len(r) <= 79 for r in src.splitlines()))
        self.assertNotIn("\ndef f(", src)


class Task5(unittest.TestCase):
    def test_table(self):
        self.assertEqual(perm.to_symbolic("755"), "rwxr-xr-x")
        self.assertEqual(perm.to_symbolic("640"), "rw-r-----")
        self.assertEqual(perm.to_symbolic("421"), "r---w---x")
        self.assertEqual(perm.to_octal("rwxr-xr-x"), "755")
        self.assertEqual(perm.to_octal("rw-r-----"), "640")

    def test_invalid(self):
        for bad in ["799", "75", "7555", "abc", "٧٥٥"]:
            self.assertRaises(ValueError, perm.to_symbolic, bad)
        for bad in ["wrxr-xr-x", "RWXR-XR-X", "rwx", "abc"]:
            self.assertRaises(ValueError, perm.to_octal, bad)

    def test_roundtrip(self):
        for n in range(512):
            o = format(n, "03o")
            self.assertEqual(perm.to_octal(perm.to_symbolic(o)), o)

    def test_special(self):
        for o, s in [("4755", "rwsr-xr-x"), ("2750", "rwxr-s---"),
                     ("1777", "rwxrwxrwt"), ("4644", "rwSr--r--")]:
            self.assertEqual(perm.to_symbolic_special(o), s)


class Task6(unittest.TestCase):
    def test_table(self):
        self.assertEqual(mask.to_binary("255.255.255.192"),
                         "11111111.11111111.11111111.11000000")
        self.assertEqual(mask.prefix_length("255.255.255.0"), 24)
        self.assertEqual(mask.prefix_length("255.255.255.192"), 26)
        self.assertEqual(mask.prefix_length("0.0.0.0"), 0)

    def test_invalid(self):
        for bad in ["255.255.256.0", "255.255.255", "a.b.c.d", "255.0.255.0",
                    "255.255.255.٠"]:
            self.assertRaises(ValueError, mask.prefix_length, bad)

    def test_from_prefix(self):
        self.assertEqual(mask.mask_from_prefix(26), "255.255.255.192")
        for n in range(33):
            self.assertEqual(mask.prefix_length(mask.mask_from_prefix(n)), n)
        for bad in [-1, 33]:
            self.assertRaises(ValueError, mask.mask_from_prefix, bad)


class Task7(unittest.TestCase):
    def test_file_hash(self):
        self.assertEqual(len(task7_hash.file_hash("data/auth_l7.log")), 64)

    def test_list(self):
        self.assertEqual(task7_hash.verify_checksums("data/SHA256SUMS"), [
            "OK  packages/tabulate-0.10.0-py3-none-any.whl",
            "OK  data/report_reference.txt",
            "NIEZGODNY  data/report_modified.txt",
            "OK  data/config_backup.txt",
            "BRAK PLIKU  data/missing_file.txt",
            "BŁĘDNY WPIS  wiersz 6"])

    def test_binary_and_blank(self):
        self.assertEqual(task7_hash.verify_checksums("data/SHA256SUMS_binary"),
                         ["OK  data/report_reference.txt",
                          "OK  data/config_backup.txt"])


if __name__ == "__main__":
    unittest.main()
