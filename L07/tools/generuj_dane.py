"""Odtworzenie danych do L7 (oryginalny katalog data/ z maszyny wirtualnej
nie był dostępny). Dane dobrano tak, żeby dawały wyniki podane w instrukcji.

Uruchom z katalogu L07:  python3 tools/generuj_dane.py
"""
import hashlib
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# (dzień, godzina, wynik, metoda, konto, invalid, adres)
ENTRIES = [
    (9, "21:40:11", "Failed", "password", "root", False, "198.51.100.23"),
    (9, "21:40:15", "Failed", "password", "root", False, "198.51.100.23"),
    (9, "21:41:02", "Failed", "password", "test", True, "198.51.100.23"),
    (9, "21:41:09", "Failed", "password", "oracle", True, "198.51.100.23"),
    (9, "21:50:30", "Failed", "password", "sekretariat", False, "10.0.0.31"),
    (9, "21:55:12", "Failed", "password", "admin", False, "203.0.113.77"),
    (9, "21:56:40", "Failed", "password", "guest", True, "203.0.113.77"),
    (9, "21:57:50", "Failed", "password", "nauczyciel07", False, "10.0.0.23"),
    (9, "21:58:02", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
    (9, "22:05:44", "Failed", "password", "backup", False, "10.0.0.12"),
    (9, "22:14:05", "Accepted", "publickey", "backup", False, "10.0.0.12"),
    (9, "22:30:01", "Failed", "password", "root", False, "198.51.100.23"),
    (9, "22:32:04", "Accepted", "password", "sekretariat", False, "10.0.0.31"),
    (9, "23:10:15", "Failed", "password", "admin", False, "203.0.113.77"),
    (9, "23:10:19", "Failed", "password", "admin", False, "203.0.113.77"),
    (9, "23:41:00", "Failed", "password", "test", True, "198.51.100.23"),
    (10, "00:02:31", "Failed", "password", "guest", True, "203.0.113.77"),
    (10, "00:15:12", "Failed", "password", "admin", False, "203.0.113.77"),
    (10, "00:15:16", "Failed", "password", "admin", False, "203.0.113.77"),
    (10, "00:47:33", "Failed", "password", "root", False, "198.51.100.23"),
    (10, "01:02:09", "Failed", "password", "root", False, "198.51.100.23"),
    (10, "01:15:40", "Failed", "password", "admin", False, "203.0.113.77"),
    (10, "01:18:22", "Failed", "password", "admin", False, "203.0.113.77"),
    (10, "01:20:56", "Accepted", "password", "admin", False, "203.0.113.77"),
    (10, "03:12:12", "Failed", "password", "oracle", True, "198.51.100.23"),
    (10, "05:30:00", "Failed", "password", "root", False, "198.51.100.23"),
    (10, "07:41:30", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
    (10, "07:55:09", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
    (10, "08:02:44", "Accepted", "publickey", "backup", False, "10.0.0.12"),
    (10, "08:10:03", "Failed", "password", "admin", False, "10.0.0.55"),
    (10, "08:14:25", "Accepted", "password", "admin", False, "10.0.0.55"),
    (10, "09:03:47", "Accepted", "password", "sekretariat", False, "10.0.0.31"),
    (10, "09:20:18", "Failed", "password", "root", False, "198.51.100.23"),
    (10, "10:31:02", "Accepted", "password", "backup", False, "10.0.0.12"),
    (10, "11:05:55", "Failed", "password", "admin", False, "203.0.113.77"),
    (10, "11:40:41", "Failed", "password", "root", False, "198.51.100.23"),
    (10, "12:00:00", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
]

BROKEN = {
    9: "Sep  9 21:57:59 srv sshd[2207]: Failed password for invalid user guest from",
    22: "Sep 10 00:58:13 srv sshd[2235]: Failed password for root from "
        "198.51.100.23 port ssh2",
    31: "Sep 10 07:59:1 srv sshd[22",
}


def line(i, e):
    day, hour, result, method, user, invalid, address = e
    pid = 2190 + 3 * i
    port = 40000 + (i * 7919) % 25000
    inv = "invalid user " if invalid else ""
    tail = " ssh2"
    if method == "publickey":
        tail = " ssh2: ED25519 SHA256:q3Nf0bQkZ1d8c2Lr5m0Xw7uYp9tHs4aJvK6eB1iO2gU"
    return (f"Sep {day:2d} {hour} srv sshd[{pid}]: {result} {method} for "
            f"{inv}{user} from {address} port {port}{tail}")


def main():
    DATA.mkdir(exist_ok=True)
    rows, it = [], iter(enumerate(ENTRIES))
    for number in range(1, 41):
        if number in BROKEN:
            rows.append(BROKEN[number])
        else:
            i, e = next(it)
            rows.append(line(i, e))
    (DATA / "auth_l7.log").write_text("\n".join(rows) + "\n", encoding="utf-8")

    reference = "raport tygodniowy\nnieudane logowania: 26\nudane logowania: 11\n"
    (DATA / "report_reference.txt").write_text(reference, encoding="utf-8")
    (DATA / "report_modified.txt").write_text(
        reference.replace("26", "6"), encoding="utf-8")
    (DATA / "config_backup.txt").write_text(
        "PermitRootLogin no\nPasswordAuthentication no\nMaxAuthTries 3\n",
        encoding="utf-8")

    def sha(p):
        return hashlib.sha256((DATA / p).read_bytes()).hexdigest()

    sums = [
        "f0b0622e567335c8fabaaa659f1b33bcb6ddfe2e496071b743aa113f8774f2d3"
        "  packages/tabulate-0.10.0-py3-none-any.whl",
        f"{sha('report_reference.txt')}  data/report_reference.txt",
        # skrót oryginału przypisany plikowi zmienionemu -> NIEZGODNY
        f"{sha('report_reference.txt')}  data/report_modified.txt",
        f"{sha('config_backup.txt').upper()}  data/config_backup.txt",
        "0" * 64 + "  data/missing_file.txt",
        "to nie jest poprawny wpis",
    ]
    (DATA / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")
    # wariant do zadania dodatkowego: gwiazdka i puste wiersze
    extra = ["", f"{sha('report_reference.txt')} *data/report_reference.txt",
             "", f"{sha('config_backup.txt')} *data/config_backup.txt", ""]
    (DATA / "SHA256SUMS_binary").write_text("\n".join(extra) + "\n",
                                            encoding="utf-8")
    print("dane L7 zapisane w", DATA)


if __name__ == "__main__":
    main()
