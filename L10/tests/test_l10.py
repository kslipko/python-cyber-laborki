"""Testy zastępujące sprawdzarkę check.py L10 (oryginał niedostępny).

Testy zadań 3 i 4 same uruchamiają services.py i zatrzymują je na końcu.
"""
import asyncio
import inspect
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import task1_files as t1, task2_monitor as t2  # noqa: E402
import task3_services as t3, task4_failures as t4  # noqa: E402


class Task1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, "prepare.py"], check=True, capture_output=True)

    def test_read_back(self):
        rows, err = t1.read_back("data/new_system.log")
        self.assertEqual((len(rows), err), (3, None))
        self.assertEqual(t1.read_back("data/missing.log"), ([], "brak pliku"))
        self.assertEqual(t1.read_back("data/archive"), ([], "to katalog, nie plik"))
        self.assertEqual(t1.read_back("data/old_system.log"),
                         ([], "złe kodowanie: plik nie jest w utf-8"))
        if os.geteuid() != 0:
            self.assertEqual(t1.read_back("data/restricted.log"), ([], "brak uprawnień"))
        with self.assertRaises(TypeError):
            t1.read_back(None)

    def test_encoding(self):
        self.assertEqual(t1.file_encoding("data/new_system.log"), "utf-8")
        self.assertEqual(t1.file_encoding("data/old_system.log"), "cp1250")
        self.assertEqual(t1.read_back("data/old_system.log", "cp1250")[0],
                         t1.read_back("data/new_system.log")[0])

    def test_append_and_save_new(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.txt")
            self.assertTrue(t1.save_new(p, ["a"]))
            self.assertFalse(t1.save_new(p, ["b"]))
            t1.append(p, "c")
            self.assertEqual(t1.read_back(p)[0], ["a", "c"])

    def test_reencode(self):
        with tempfile.TemporaryDirectory() as d:
            target = os.path.join(d, "u.log")
            self.assertEqual(t1.reencode("data/old_system.log", target), 3)
            self.assertEqual(t1.read_back(target)[0], t1.read_back("data/new_system.log")[0])
            with self.assertRaises(FileExistsError):
                t1.reencode("data/old_system.log", target)
            missing = os.path.join(d, "m.log")
            with self.assertRaises(FileNotFoundError):
                t1.reencode(os.path.join(d, "brak"), missing)
            self.assertFalse(os.path.exists(missing))


class Task2(unittest.TestCase):
    def test_no_leak(self):
        report = []
        before = t2.open_files()
        for minute in range(1, 1001):
            t2.cycle("data/monitor.log", minute, report)
        self.assertEqual(t2.open_files(), before)
        self.assertEqual(len(report), 1000)
        self.assertTrue(all(isinstance(m, str) for _, m in report))

    def test_listing(self):
        fixed = t2.listing(t2.cycle, "data/monitor.log", 200)
        self.assertEqual(fixed["files"][0], fixed["files"][1])
        leaky = t2.listing(t2.cycle_w4, "data/monitor.log", 200)
        self.assertGreaterEqual(leaky["files"][1] - leaky["files"][0], 200)
        self.assertGreater(leaky["memory"][1] - leaky["memory"][0],
                           fixed["memory"][1] - fixed["memory"][0])


def port_open(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


class Services(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.proc = subprocess.Popen([sys.executable, "services.py"],
                                    stdout=subprocess.DEVNULL)
        for _ in range(50):
            if port_open(8125):
                break
            time.sleep(0.1)

    @classmethod
    def tearDownClass(cls):
        cls.proc.terminate()
        cls.proc.wait()

    def test_fetch(self):
        status, content = asyncio.run(t3.fetch("127.0.0.1", 8101))
        self.assertEqual((status, content["source"]), (200, "lista-01"))
        self.assertIn("finally", inspect.getsource(t3.fetch))

    def test_parallel_faster(self):
        addresses = [("127.0.0.1", p) for p in range(8101, 8121)]
        start = time.perf_counter()
        results = asyncio.run(t3.parallel(addresses))
        self.assertLess(time.perf_counter() - start, 1.0)
        self.assertEqual([c["source"] for _, c in results],
                         [f"lista-{i:02d}" for i in range(1, 21)])
        found = t3.collect(results)
        self.assertEqual(found["198.51.100.23"],
                         ["lista-03", "lista-08", "lista-14", "lista-20"])
        self.assertNotIn("198.51.100.40", found)
        self.assertEqual(t3.collect([(500, None)]), {})

    def test_fetch_limited(self):
        with self.assertRaises(ValueError):
            asyncio.run(t3.fetch_limited("127.0.0.1", 8125))

    def test_failures(self):
        addresses = [f"127.0.0.1:{p}" for p in range(8101, 8125)]
        start = time.perf_counter()
        results = asyncio.run(t4.query(addresses, 0.5))
        self.assertLess(time.perf_counter() - start, 1.0)
        states = {a: s for a, s, _ in results}
        self.assertEqual(states["127.0.0.1:8121"], "brak odpowiedzi")
        self.assertEqual(states["127.0.0.1:8122"], "błąd HTTP 500")
        self.assertEqual(states["127.0.0.1:8123"], "zła odpowiedź")
        self.assertEqual(states["127.0.0.1:8124"], "niedostępna")
        self.assertEqual(sum(s == "OK" for s in states.values()), 20)
        self.assertNotIn("except Exception", inspect.getsource(t4))

    def test_semaphore(self):
        addresses = [f"127.0.0.1:{p}" for p in range(8101, 8111)]
        start = time.perf_counter()
        asyncio.run(t4.query(addresses, 1.0, concurrently=2))
        self.assertGreater(time.perf_counter() - start, 0.9)   # 5 tur po 0,2 s


if __name__ == "__main__":
    unittest.main()
