"""Testy zastępujące sprawdzarkę check.py L8 (oryginał niedostępny)."""
import ast
import inspect
import itertools
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import task1_chain, task2_patterns, task3_conditions as rules  # noqa: E402
import task4_equivalence as eq, task5_tree, task6_search, task7_sorting  # noqa


class Task1(unittest.TestCase):
    def test_categories(self):
        c = task1_chain.classify
        self.assertEqual(c("sshd[1]: Failed password for invalid user x from 1.1.1.1"),
                         "nieistniejace konto")
        self.assertEqual(c("sshd[1]: Failed password for root from 1.1.1.1"),
                         "nieudane logowanie")
        self.assertEqual(c("sshd[1]: Accepted publickey for b from 1.1.1.1"),
                         "udane logowanie")
        self.assertEqual(c("sshd[1]: session opened"), "inne")
        self.assertEqual(c("sshd[2]: Connection closed by 1.2.3.4 port 1 [preauth]"),
                         "rozlaczenie przed logowaniem")


class Task2(unittest.TestCase):
    def test_table(self):
        p = task2_patterns.parse_line
        pre = "Sep 15 08:14:22 srv sshd[2210]: "
        self.assertEqual(p(pre + "Failed password for admin from 10.0.0.55 port 51322 ssh2"),
                         ("nieudane logowanie", "admin", "10.0.0.55"))
        self.assertEqual(p(pre + "Failed password for invalid user test from 198.51.100.23 port 1 ssh2"),
                         ("nieistniejace konto", "test", "198.51.100.23"))
        self.assertEqual(p(pre + "Accepted publickey for backup from 10.0.0.12 port 50190 ssh2: RSA x"),
                         ("udane logowanie", "backup", "10.0.0.12"))
        self.assertIsNone(p(pre + "pam_unix(sshd:session): session opened for user admin"))
        self.assertIsNone(p(pre + "Failed password for admin from"))
        self.assertIsNone(p(pre + "Failed password for admin from 1.1.1.1 port 33x12 ssh2"))

    def test_uses_match(self):
        tree = ast.parse(inspect.getsource(task2_patterns.parse_line))
        self.assertTrue(any(isinstance(n, ast.Match) for n in ast.walk(tree)))

    def test_counts(self):
        self.assertEqual(list(task2_patterns.count_items("data/auth_l8.log").items()),
                         [("nieudane logowanie", 6), ("nieistniejace konto", 4),
                          ("udane logowanie", 4), ("nierozpoznane", 9)])
        self.assertEqual(len(task2_patterns.diffs("data/auth_l8.log")), 3)


class Task3(unittest.TestCase):
    NAMES = ("deny", "allow", "block", "alert", "warning")

    def test_equivalent(self):
        for name in self.NAMES:
            f, g = getattr(rules, name), getattr(rules, "simple_" + name)
            n = len(inspect.signature(f).parameters)
            for combo in itertools.product([True, False], repeat=n):
                self.assertEqual(bool(f(*combo)), bool(g(*combo)), (name, combo))

    def test_form(self):
        for name in self.NAMES:
            fn = ast.parse(inspect.getsource(getattr(rules, "simple_" + name))).body[0]
            body = [s for s in fn.body if not isinstance(s, ast.Expr)]
            self.assertEqual(len(body), 1)
            self.assertIsInstance(body[0], ast.Return)
            for node in ast.walk(body[0]):
                if isinstance(node, ast.UnaryOp):
                    self.assertIsInstance(node.op, ast.Not)
                    self.assertIsInstance(node.operand, ast.Name, name)

    def test_warning_each_variable_once(self):
        fn = ast.parse(inspect.getsource(rules.simple_warning)).body[0]
        names = [n.id for n in ast.walk(fn.body[-1]) if isinstance(n, ast.Name)]
        self.assertEqual(len(names), len(set(names)))


class Task4(unittest.TestCase):
    def test_diffs(self):
        self.assertEqual(eq.diffs(lambda a, b: a and b, lambda a, b: b and a, 2), [])
        self.assertEqual(eq.diffs(lambda a, b: not (a and b),
                                  lambda a, b: not a and not b, 2),
                         [(True, False), (False, True)])

    def test_description(self):
        self.assertEqual(eq.description("deny", rules.deny, rules.simple_deny, 2),
                         "deny: równoważne we wszystkich 4 kombinacjach")
        self.assertEqual(eq.description("colleague_deny", rules.deny, eq.colleague_deny, 2),
                         "colleague_deny: RÓŻNE w 2 z 4 kombinacji: (True, False), (False, True)")

    def test_inspect(self):
        self.assertEqual(eq.diffs(lambda a, b, c: a, lambda a, b, c: a), [])
        with self.assertRaises(ValueError):
            eq.diffs(lambda a: a, lambda a, b: a)


class Task5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "prepare_tree.py"], check=True,
                       capture_output=True)

    def test_search(self):
        expected = ["tree/documents/.grades_export.csv", "tree/public/notes.txt",
                    "tree/scripts/deep/a/b/config.ini", "tree/scripts/run.sh"]
        self.assertEqual(task5_tree.search("tree"), expected)
        self.assertEqual(task5_tree.search_with_stack("tree"), expected)

    def test_report(self):
        rows = task5_tree.report("tree")
        self.assertEqual(rows[:2], ["pliki zapisywalne dla wszystkich: 4",
                                    "  646 tree/documents/.grades_export.csv"])

    def test_recursive_no_walk(self):
        src = inspect.getsource(task5_tree.search)
        self.assertIn("search(", src.split(":", 1)[1])
        self.assertNotIn("os.walk", src)

    def test_open_dirs(self):
        self.assertEqual(task5_tree.open_dirs("tree"), ["tree/shared"])

    def test_deep_tree(self):
        top = tempfile.mkdtemp()
        try:
            path = top
            for _ in range(1100):          # os.makedirs też jest rekurencyjne
                path = os.path.join(path, "d")
                os.mkdir(path)
            target = os.path.join(path, "x.txt")
            open(target, "w").close()
            os.chmod(target, 0o666)
            self.assertEqual(task5_tree.search_with_stack(top), [target])
        finally:
            shutil.rmtree(top)


class Task6(unittest.TestCase):
    def test_counts(self):
        items = task6_search.load("data/blocklist.txt")
        self.assertEqual(len(items), 10000)
        ordered = sorted(items)
        self.assertEqual(task6_search.linear_search(items, items[-1]), (True, 10000))
        self.assertEqual(task6_search.binary_search(ordered, items[-1]), (True, 12))
        self.assertEqual(task6_search.binary_search(ordered, "10.0.0.7"), (False, 14))

    def test_add(self):
        items = sorted(task6_search.load("data/blocklist.txt"))
        for a in ["0.0.0.1", "10.0.0.7", "99.99.99.99", "255.255.255.255"]:
            task6_search.add(items, a)
        self.assertEqual(items, sorted(items))
        src = inspect.getsource(task6_search.add)
        self.assertNotIn("sort", src.replace("posortowanej", ""))


class Task7(unittest.TestCase):
    def test_key(self):
        self.assertEqual(task7_sorting.time_key("Oct  1 00:00:03 srv x"), (10, 1, "00:00:03"))

    def test_insertion(self):
        rows = open("data/two_servers.log", encoding="utf-8").read().splitlines()
        result, shifts = task7_sorting.insertion_sort(rows, task7_sorting.time_key)
        self.assertEqual(shifts, 22)
        self.assertEqual(result, sorted(rows, key=task7_sorting.time_key))
        self.assertEqual(rows, open("data/two_servers.log").read().splitlines())

    def test_stable(self):
        data = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        k = lambda x: x[0]
        self.assertEqual(task7_sorting.insertion_sort(data, k)[0],
                         [(0, "b"), (0, "d"), (1, "a"), (1, "c")])
        self.assertEqual(task7_sorting.merge_sort(data, k)[0],
                         [(0, "b"), (0, "d"), (1, "a"), (1, "c")])


if __name__ == "__main__":
    unittest.main()
