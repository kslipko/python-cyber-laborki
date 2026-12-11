"""Odtworzenie data/auth_l9.log (oryginał niedostępny).

Uruchom z katalogu L09:  python3 tools/generuj_dane.py
"""
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

# (czas, wynik, metoda, konto, invalid, adres)
E = [
    ("08:02:10", "Accepted", "publickey", "backup", False, "10.0.0.12"),
    ("08:14:22", "Failed", "password", "admin", False, "10.0.0.55"),
    ("08:14:40", "Accepted", "password", "admin", False, "10.0.0.55"),
    ("08:41:57", "Failed", "password", "test", True, "198.51.100.23"),
    ("08:42:05", "Failed", "password", "ubnt", True, "198.51.100.23"),
    ("08:42:13", "Failed", "password", "oracle", True, "198.51.100.23"),
    ("08:42:20", "Failed", "password", "root", False, "198.51.100.23"),
    ("09:05:33", "Failed", "password", "root", False, "198.51.100.40"),
    ("09:30:12", "Failed", "password", "nauczyciel07", False, "10.0.0.23"),
    ("09:30:25", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
    ("11:20:01", "Failed", "password", "guest", True, "203.0.113.77"),
] + [
    (f"11:{20 + 4 * i:02d}:{(17 * i) % 60:02d}", "Failed", "password", "admin",
     False, "203.0.113.77") for i in range(1, 10)
] + [
    ("12:01:02", "Accepted", "password", "admin", False, "203.0.113.77"),
    ("13:10:00", "Accepted", "password", "admin", False, "10.0.0.55"),
    ("13:45:00", "Accepted", "password", "nauczyciel07", False, "10.0.0.23"),
    ("14:30:11", "Accepted", "publickey", "backup", False, "10.0.0.12"),
    ("15:20:05", "Accepted", "password", "sekretariat", False, "10.0.0.31"),
    ("15:44:10", "Failed", "password", "sekretariat", False, "10.0.0.31"),
    ("15:44:31", "Accepted", "password", "sekretariat", False, "10.0.0.31"),
]

EXTRA = {  # wiersze, które nie są wpisami o logowaniu (po którym wpisie)
    2: "Sep 12 08:14:40 srv sshd[2213]: pam_unix(sshd:session): session opened for user admin(uid=1001) by (uid=0)",
    9: "Sep 12 09:30:25 srv sshd[2290]: pam_unix(sshd:session): session opened for user nauczyciel07(uid=1003) by (uid=0)",
    12: "Sep 12 11:29:40 srv sshd[2350]: Failed password for admin from",
    20: "Sep 12 12:05:01 srv CRON[2399]: (root) CMD (/usr/local/bin/backup.sh)",
    26: "Sep 12 15:44:31 srv sshd[2480]: pam_unix(sshd:session): session opened for user sekretariat(uid=1004) by (uid=0)",
}


def main():
    rows = []
    for i, (time, result, method, user, invalid, address) in enumerate(E):
        inv = "invalid user " if invalid else ""
        tail = " ssh2: ED25519 SHA256:q3Nf0bQk" if method == "publickey" else " ssh2"
        rows.append(f"Sep 12 {time} srv sshd[{2200 + 7 * i}]: {result} {method} "
                    f"for {inv}{user} from {address} port {40000 + 131 * i}{tail}")
        if i in EXTRA:
            rows.append(EXTRA[i])
    DATA.mkdir(exist_ok=True)
    (DATA / "auth_l9.log").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"zapisano {len(rows)} wierszy ({len(E)} wpisów) w data/auth_l9.log")


if __name__ == "__main__":
    main()
