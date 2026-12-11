"""Testy zastępujące sprawdzarkę check.py L9 (oryginał niedostępny)."""
import ast
import inspect
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import analysis, events, log, report  # noqa: E402

LOG = "data/auth_l9.log"


class Task1(unittest.TestCase):
    def test_criteria_are_lambdas(self):
        for f in analysis.CRITERIA.values():
            self.assertEqual(f.__name__, "<lambda>")

    def test_filter(self):
        e = log.load_all(LOG)
        self.assertEqual(len(e), 27)
        both = analysis.and_also(analysis.CRITERIA["failed"], analysis.CRITERIA["external"])
        self.assertEqual(len(analysis.filter_events(e, both)), 15)

    def test_counters(self):
        a, b = analysis.create_counter(), analysis.create_counter()
        self.assertEqual([a("x"), a("x"), a("x"), b("x")], [1, 2, 3, 1])
        t = analysis.create_total_counter()
        self.assertEqual([t(), t(), t()], [1, 2, 3])


class Task2(unittest.TestCase):
    def test_generators(self):
        self.assertTrue(inspect.isgeneratorfunction(log.read))
        self.assertTrue(inspect.isgeneratorfunction(log.entries))
        self.assertIn("with open", inspect.getsource(log.read))
        self.assertEqual(list(log.entries(LOG)), log.load_all(LOG))

    def test_summarize_generator(self):
        s = analysis.summarize(log.entries(LOG))
        self.assertEqual(s, {"entries": 27, "categories": {
            "udane logowanie": 9, "nieudane logowanie": 14,
            "nieistniejace konto": 4}, "addresses": 7})

    def test_entries_from(self):
        rows = open(LOG, encoding="utf-8").read().splitlines()
        self.assertEqual(list(log.entries_from(rows)), log.load_all(LOG))


class Task3(unittest.TestCase):
    def setUp(self):
        self.e = log.load_all(LOG)

    def test_related(self):
        self.assertEqual(analysis.related(self.e, "203.0.113.77"),
                         (["10.0.0.55", "203.0.113.77"], ["admin", "guest"]))
        self.assertEqual(analysis.related(self.e, "198.51.100.23"),
                         (["198.51.100.23", "198.51.100.40"],
                          ["oracle", "root", "test", "ubnt"]))

    def test_chain(self):
        chain = [("t", "nieudane logowanie", f"u{i}", f"a{i}") for i in range(5)] + \
                [("t", "nieudane logowanie", f"u{i}", f"a{i+1}") for i in range(4)]
        self.assertEqual(analysis.related(chain, "a0")[0], [f"a{i}" for i in range(5)])
        self.assertEqual(analysis.layers(chain, "a0"), {f"a{i}": i for i in range(5)})

    def test_no_recursion(self):
        src = inspect.getsource(analysis.related)
        self.assertIn(".pop()", src)
        self.assertNotIn("related(entries", src.split('"""')[-1])

    def test_last_items(self):
        last = analysis.last_items(log.entries(LOG), 2)
        self.assertEqual([x[2] for x in last], ["sekretariat"] * 2)
        self.assertTrue(all(x[0].startswith("Sep 12 15:44") for x in last))
        self.assertIn("maxlen", inspect.getsource(analysis.last_items))

    def test_index(self):
        idx = analysis.address_index(self.e)
        self.assertEqual(len(idx["203.0.113.77"]), 11)


class Task4(unittest.TestCase):
    def test_classes(self):
        e = events.FailedLogin("Sep 12 08:14:22", "10.0.0.55", "admin")
        self.assertTrue(isinstance(e, events.LoginEvent))
        self.assertEqual(e.WEIGHT, 3)
        self.assertEqual(events.InvalidUserLogin.WEIGHT, 5)
        self.assertEqual(events.AcceptedLogin.WEIGHT, 1)
        for field in ("timestamp", "address", "user"):
            with self.assertRaises(AttributeError):
                setattr(e, field, "x")

    def test_create(self):
        self.assertEqual(events.create(("Sep 12 08:41:57", "nieistniejace konto",
                                        "test", "198.51.100.23")).description(),
                         "Sep 12 08:41:57 198.51.100.23 InvalidUserLogin (waga 5) user=test")
        self.assertTrue(inspect.isgeneratorfunction(events.from_file))
        self.assertEqual(len(list(events.from_file(LOG))), 27)

    def test_sorting(self):
        a = events.Event("Oct  1 00:00:01", "x")
        b = events.Event("Sep 30 23:59:59", "x")
        self.assertEqual(sorted([a, b]), [b, a])


class Task5(unittest.TestCase):
    def test_docstrings(self):
        self.assertTrue(events.__doc__)
        for cls in (events.Event, events.LoginEvent, events.FailedLogin,
                    events.InvalidUserLogin, events.AcceptedLogin):
            self.assertTrue(cls.__doc__)
        for func, args in [(events.Event.__init__, ["timestamp", "address"]),
                           (events.LoginEvent.__init__, ["timestamp", "address", "user"]),
                           (events.create, ["entry"]), (events.from_file, ["path"])]:
            for a in args:
                self.assertIn(a, func.__doc__)

    def test_doctest(self):
        out = subprocess.run([sys.executable, "-m", "doctest", "events.py"],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)


class Task6(unittest.TestCase):
    EXPECTED = """wpisów o logowaniu: 27
nieudane logowanie: 14
nieistniejace konto: 4
udane logowanie: 9
adresy spoza szkoły z nieudanymi próbami:
  203.0.113.77: 10 (konta: admin, guest)
  198.51.100.23: 4 (konta: oracle, root, test, ubnt)
  198.51.100.40: 1 (konta: root)
udane logowania spoza szkoły:
  Sep 12 12:01:02 203.0.113.77 AcceptedLogin (waga 1) user=admin""".splitlines()

    def test_report(self):
        self.assertEqual(report.report(log.entries(LOG)), self.EXPECTED)

    def test_all(self):
        for mod, names in [(log, ["parse_line", "load_all", "read", "entries"]),
                           (analysis, ["filter_events", "CRITERIA", "and_also",
                                       "create_counter", "summarize", "address_index",
                                       "last_items", "related"]),
                           (events, ["Event", "LoginEvent", "FailedLogin",
                                     "InvalidUserLogin", "AcceptedLogin", "create",
                                     "from_file"])]:
            self.assertTrue(set(names) <= set(mod.__all__))
            self.assertFalse(any(n.startswith("_") for n in mod.__all__))

    def test_stdin(self):
        out = subprocess.run([sys.executable, "report.py", "-"],
                             input=open(LOG, encoding="utf-8").read(),
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.splitlines(), self.EXPECTED)


if __name__ == "__main__":
    unittest.main()
