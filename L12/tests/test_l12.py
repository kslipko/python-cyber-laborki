"""Testy zastępujące sprawdzarkę check.py L12 (oryginał niedostępny).

Uruchom z katalogu L12 (potrzebne pandas, matplotlib, requests):
    python3 -m unittest discover -s tests -v
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

import task1_load as t1, task2_correlation as t2, task3_scanning as t3  # noqa
import task4_charts as t4, task5_network as t5, task6_audit as t6  # noqa
import task7_report as t7  # noqa

AUTH = t1.load_auth("data/auth.log", 2026)
FIREWALL = t1.load_firewall("data/firewall.csv")


class Task1(unittest.TestCase):
    def test_columns_and_order(self):
        self.assertEqual(list(AUTH.columns), ["timestamp", "category", "user", "address"])
        self.assertEqual(list(FIREWALL.columns), t1.FIREWALL_COLUMNS)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(AUTH["timestamp"]))
        self.assertTrue(AUTH["timestamp"].is_monotonic_increasing)
        self.assertEqual(list(AUTH.index[:3]), [0, 1, 2])
        self.assertTrue(pd.api.types.is_integer_dtype(FIREWALL["target_port"]))
        self.assertIsNone(FIREWALL["timestamp"].dt.tz)

    def test_timezone(self):
        first = FIREWALL.loc[FIREWALL["source"] == "203.0.113.77", "timestamp"].min()
        self.assertEqual(str(first), "2026-11-12 01:58:02")

    def test_duplicates_own_example(self):
        rows = [
            "Nov  9 10:00:00 srv sshd[1]: Failed password for root from 1.2.3.4 port 5 ssh2",
            "Nov  9 10:00:00 srv sshd[1]: Failed password for root from 1.2.3.4 port 5 ssh2",
            "Nov  9 10:00:00 srv sshd[2]: Failed password for root from 1.2.3.4 port 6 ssh2",
            "śmieci",
        ]
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".log") as f:
            f.write("\n".join(rows) + "\n")
        try:
            self.assertEqual(len(t1.load_auth(f.name, 2026)), 2)
            self.assertEqual(t1.counter(f.name), {"lines": 4, "repeated": 1,
                                                  "recognized": 2, "rejected": 1})
        finally:
            os.unlink(f.name)

    def test_dirty_firewall(self):
        text = ("timestamp,action,protocol,source,source_port,target,target_port\n"
                "2026-11-08T23:00:07Z,ACCEPT,tcp,1.1.1.1,5,2.2.2.2,22\n"
                "2026-11-08T23:00:08Z,ACCEPT,tcp,1.1.1.1,5,2.2.2.2,\n"
                "2026-11-08T23:00:09Z,ACCEPT,tcp,1.1.1.1\n"
                "2026-11-08T23:00:10Z,ACCEPT,tcp,1.1.1.1,5,2.2.2.2,22a\n")
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".csv") as f:
            f.write(text)
        try:
            table = t1.load_firewall(f.name)
            self.assertEqual(len(table), 1)
            self.assertEqual(str(table["timestamp"][0]), "2026-11-09 00:00:07")
        finally:
            os.unlink(f.name)


class Task2(unittest.TestCase):
    def test_series(self):
        c = t2.series(AUTH)
        self.assertEqual(list(c.columns), ["address", "user", "timestamp", "attempts", "first"])
        self.assertEqual(list(c["address"]), ["192.168.4.17", "203.0.113.77"])
        self.assertEqual(list(c["attempts"]), [6, 14])
        self.assertEqual(str(c["first"][1]), "2026-11-12 02:31:05")

    def test_with_firewall(self):
        c = t2.series(AUTH)
        before = c.copy()
        w = t2.with_firewall(c, FIREWALL)
        pd.testing.assert_frame_equal(c, before)
        self.assertEqual(list(w["connections"]), [0, 165])
        self.assertEqual(list(w["ports"]), [0, 150])

    def test_summary(self):
        s = t2.summary(AUTH)
        self.assertEqual(list(s.columns), ["address", "failed", "users", "accepted"])
        self.assertEqual(len(s), 225)
        self.assertEqual(s["failed"].iloc[0], 400)
        row = s[s["address"] == "203.0.113.77"].iloc[0]
        self.assertEqual((row["failed"], row["users"], bool(row["accepted"])), (14, 4, True))
        self.assertTrue(s["failed"].is_monotonic_decreasing)


class Task3(unittest.TestCase):
    def test_scans(self):
        s = t3.scans(FIREWALL)
        self.assertEqual(list(s.columns), ["source", "ports", "beginning", "end"])
        self.assertEqual(list(s["source"]), ["198.51.100.23", "203.0.113.77"])
        self.assertEqual(list(s["ports"]), [25, 150])

    def test_sliding_vs_floor(self):
        self.assertEqual(t3.scans_floor(FIREWALL), ["203.0.113.77"])

    def test_slow_scan(self):
        self.assertEqual(list(t3.scans(FIREWALL, window="30min")["source"]),
                         ["198.51.100.23", "203.0.113.77", "198.51.100.40"])

    def test_incidents(self):
        self.assertEqual(t3.incidents(t2.series(AUTH), t3.scans(FIREWALL)), ["203.0.113.77"])


class Task4(unittest.TestCase):
    def test_hourly(self):
        values = t4.hourly_distribution(AUTH, "nieudane logowanie")
        self.assertEqual(len(values), 24)
        self.assertEqual(sum(values), (AUTH["category"] == "nieudane logowanie").sum())
        self.assertTrue(all(isinstance(v, int) for v in values))

    def test_heatmap(self):
        grid = t4.heatmap(AUTH, "udane logowanie")
        self.assertEqual(grid.shape, (7, 24))
        self.assertEqual(list(grid.index), list(range(7)))
        self.assertEqual(int(grid.loc[3, 2]), 1)          # czwartek, 02:00
        self.assertEqual(int(grid.values.sum()), (AUTH["category"] == "udane logowanie").sum())

    def test_save_map(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "m.png")
            t4.save_map(t4.heatmap(AUTH, "udane logowanie"), path, "test")
            self.assertEqual(Path(path).read_bytes()[:4], b"\x89PNG")


class FakeReputation(BaseHTTPRequestHandler):
    calls = []

    def do_GET(self):
        FakeReputation.calls.append(self.path)
        if self.headers.get("X-API-Key") != "k":
            self.send_response(401); self.end_headers(); return
        if len(FakeReputation.calls) == 2:
            self.send_response(429); self.send_header("Retry-After", "1")
            self.end_headers(); return
        body = json.dumps({"verdict": "brak danych"}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


class Task5(unittest.TestCase):
    def test_local_only(self):
        for good in ("127.0.0.1", "127.8.8.8", "::1", "localhost"):
            t5.local_only(good)
        for bad in ("192.168.1.1", "8.8.8.8", "example.com", "127.0.0.1.nip.io"):
            with self.assertRaises(ValueError):
                t5.local_only(bad)
        with self.assertRaises(ValueError):
            t5.availability([80], host="10.0.0.1")

    def test_availability(self):
        with socket.socket() as server:
            server.bind(("127.0.0.1", 0)); server.listen()
            port = server.getsockname()[1]
            self.assertEqual(t5.availability([port]), {port: True})
        self.assertEqual(t5.availability([port]), {port: False})

    def test_pcap(self):
        expected = [("192.168.10.20", p) for p in (22, 80, 443, 3306)]
        self.assertEqual(t5.pcap_responses("data/capture.pcap", "203.0.113.77"), expected)

    def test_reputation(self):
        FakeReputation.calls = []
        server = ThreadingHTTPServer(("127.0.0.1", 0), FakeReputation)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            port = server.server_address[1]
            start = time.perf_counter()
            result = t5.reputation(["1.1.1.1", "192.168.4.17", "1.1.1.1", "2.2.2.2"], "k", port)
            self.assertGreaterEqual(time.perf_counter() - start, 1.0)
            self.assertEqual(result["192.168.4.17"], "wewnętrzny")
            self.assertEqual(len(FakeReputation.calls), 3)      # 1.1.1.1 raz, 429 ponowione
            with self.assertRaises(PermissionError):
                t5.reputation(["3.3.3.3"], "zly", port)
        finally:
            server.shutdown()


class Task6(unittest.TestCase):
    def setUp(self):
        subprocess.run([sys.executable, "prepare.py"], check=True, capture_output=True)
        self.policy = json.loads(Path("data/policy.json").read_text(encoding="utf-8"))

    def test_evaluate(self):
        self.assertEqual(t6.evaluate("x.key", 0o100646, self.policy),
                         ["zapis dla innych", "sekret czytelny dla innych"])
        self.assertEqual(t6.evaluate("tmp", 0o41777, self.policy), [])
        self.assertEqual(t6.evaluate("help", 0o104755, self.policy), ["bit SUID"])

    def test_audit(self):
        self.assertEqual(t6.audit("lab", self.policy), [
            ("config/.env", "0o640", "sekret czytelny dla innych"),
            ("projects/3a/results.csv", "0o666", "zapis dla innych"),
            ("scripts/backup.key", "0o644", "sekret czytelny dla innych"),
            ("scripts/backup.sh", "0o777", "zapis dla innych"),
            ("scripts/help", "0o4755", "bit SUID"),
            ("shared", "0o777", "zapis dla innych")])

    def test_fix(self):
        plan = t6.fix("lab", self.policy)
        self.assertEqual(len(plan), 6)
        self.assertEqual(len(t6.audit("lab", self.policy)), 6)    # bez execute nic
        t6.fix("lab", self.policy, execute=True)
        self.assertEqual(t6.audit("lab", self.policy), [])


class Task7(unittest.TestCase):
    def test_axis(self):
        axis = t7.time_axis("203.0.113.77", AUTH, t3.scans(FIREWALL))
        self.assertEqual(len(axis), 16)
        self.assertEqual(axis[0], ("2026-11-12 01:58:02", "zapora",
                                   "skanowanie: 150 portów w 51 s"))
        self.assertEqual(axis[-1], ("2026-11-12 02:47:44", "auth", "udane logowanie: backup"))

    def test_formats(self):
        results = {"answer": "tak: ąę <b>&", "deviations": 0,
                   "open_ports": [["1.2.3.4", 22]],
                   "axis": [("2026-11-12 02:35:44", "auth", "konto: <script>a|b</script>")]}
        with tempfile.TemporaryDirectory() as d:
            t7.save_json(results, f"{d}/r.json")
            self.assertIn("ąę", Path(f"{d}/r.json").read_text(encoding="utf-8"))
            t7.save_csv(results["axis"], f"{d}/r.csv")
            self.assertTrue(Path(f"{d}/r.csv").read_text(encoding="utf-8")
                            .startswith("timestamp,source,description"))
            t7.save_html(results, f"{d}/r.html")
            page = Path(f"{d}/r.html").read_text(encoding="utf-8")
            self.assertNotIn("<script>", page)
            self.assertIn("&lt;script&gt;", page)
            t7.save_md(results, f"{d}/r.md")
            md = Path(f"{d}/r.md").read_text(encoding="utf-8")
            self.assertIn("&lt;script&gt;a\\|b&lt;/script&gt;", md)


if __name__ == "__main__":
    unittest.main()
