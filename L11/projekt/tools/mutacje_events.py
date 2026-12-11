"""Symulacja sprawdzarki zadania 4: wprowadza do kopii events.py błędy
sprzeczne z dokumentacją i sprawdza, które zestawy testów je wykrywają.

Uruchom z katalogu L11:  python3 tools/mutacje_events.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MUTATIONS = {
    "1 waga FailedLogin 2 zamiast 3":
        ("class FailedLogin(LoginEvent):", None,
         lambda s: s.replace("\n    WEIGHT = 3\n\n\nclass InvalidUserLogin",
                           "\n    WEIGHT = 2\n\n\nclass InvalidUserLogin")),
    "2 description bez ' user='":
        (None, None, lambda s: s.replace('f" user={self.user}"', 'f" {self.user}"')),
    "3 timestamp z setterem (nie tylko do odczytu)":
        (None, None, lambda s: s.replace(
            '        return self._timestamp\n',
            '        return self._timestamp\n\n    @timestamp.setter\n'
            '    def timestamp(self, value):\n        self._timestamp = value\n', 1)),
    "4 create: nieistniejace konto -> FailedLogin":
        (None, None, lambda s: s.replace('"nieistniejace konto": InvalidUserLogin',
                                         '"nieistniejace konto": FailedLogin')),
    "5 __lt__ porównuje teksty czasu":
        (None, None, lambda s: s.replace("return self._key() < other._key()",
                                         "return self.timestamp < other.timestamp")),
    "6 from_file zwraca listę (dodatkowe)":
        (None, None, lambda s: s.replace(
            "    for entry in log.entries(path):\n        yield create(entry)",
            "    return [create(entry) for entry in log.entries(path)]")),
}


def run(test_file, workdir):
    out = subprocess.run([sys.executable, "-m", "unittest", test_file],
                         cwd=workdir, capture_output=True, text=True)
    return out.returncode != 0


def main():
    original = (ROOT / "events.py").read_text(encoding="utf-8")
    print(f"{'błąd':48s} test_events.py  test_from_ai.py")
    for name, (_, _, mutate) in MUTATIONS.items():
        mutated = mutate(original)
        assert mutated != original, name
        with tempfile.TemporaryDirectory() as tmp:
            for f in ("log.py", "analysis.py", "test_events.py", "test_from_ai.py"):
                shutil.copy(ROOT / f, tmp)
            shutil.copytree(ROOT / "data", Path(tmp, "data"))
            Path(tmp, "events.py").write_text(mutated, encoding="utf-8")
            ours = "WYKRYTY" if run("test_events.py", tmp) else "przeoczony"
            # test_from_ai zawodzi już na poprawnym kodzie (2 testy), więc
            # liczymy tylko testy, które przechodzą na oryginale
            ai = subprocess.run(
                [sys.executable, "-m", "unittest",
                 *[f"test_from_ai.TestEvents.{t}" for t in (
                     "test_event_creation", "test_description_returns_string",
                     "test_failed_login_weight", "test_create_accepted",
                     "test_timestamp_readonly", "test_description_format")]],
                cwd=tmp, capture_output=True, text=True).returncode != 0
            print(f"{name:48s} {ours:15s} {'WYKRYTY' if ai else 'przeoczony'}")


if __name__ == "__main__":
    main()
