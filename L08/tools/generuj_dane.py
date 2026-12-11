"""Odtworzenie danych do L8 (oryginalny katalog data/ nie był dostępny).

Uruchom z katalogu L08:  python3 tools/generuj_dane.py
"""
import random
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

AUTH_L8 = """\
Sep 15 08:14:22 srv sshd[2210]: Failed password for admin from 10.0.0.55 port 51322 ssh2
Sep 15 08:14:29 srv sshd[2210]: Failed password for admin from 10.0.0.55 port 51322 ssh2
Sep 15 08:14:40 srv sshd[2210]: Accepted password for admin from 10.0.0.55 port 51322 ssh2
Sep 15 08:14:40 srv sshd[2210]: pam_unix(sshd:session): session opened for user admin(uid=1001) by (uid=0)
Sep 15 08:41:57 srv sshd[2251]: Failed password for invalid user test from 198.51.100.23 port 40122 ssh2
Sep 15 08:42:03 srv sshd[2253]: Failed password for invalid user oracle from 198.51.100.23 port 40188 ssh2
Sep 15 08:42:10 srv sshd[2255]: Failed password for root from 198.51.100.23 port 40210 ssh2
Sep 15 09:00:01 srv CRON[2301]: (root) CMD (grep -c "Failed password" /var/log/auth.log >> /var/log/stats/failed.txt)
Sep 15 09:12:44 srv sshd[2320]: Accepted publickey for backup from 10.0.0.12 port 50190 ssh2: ED25519 SHA256:q3Nf0bQkZ1d8
Sep 15 09:12:44 srv sshd[2320]: pam_unix(sshd:session): session opened for user backup(uid=1002) by (uid=0)
Sep 15 10:03:15 srv sshd[2388]: Failed password for root from 203.0.113.77 port 33012 ssh2
Sep 15 10:03:21 srv sshd[2388]: Failed password for root from 203.0.113.77 port 33012 ssh2
Sep 15 10:03:24 srv sshd[2388]: Connection closed by authenticating user root 203.0.113.77 port 33012 [preauth]
Sep 15 10:20:08 srv sshd[2402]: Failed password for invalid user guest from 203.0.113.77 port 33480 ssh2
Sep 15 10:20:30 srv sshd[2404]: Failed password for admin from
Sep 15 10:21:02 srv sshd[2410]: Failed password for admin from 203.0.113.77 port 33x12 ssh2
Sep 15 11:30:45 srv sshd[2470]: Accepted password for nauczyciel07 from 10.0.0.23 port 52211 ssh2
Sep 15 11:30:45 srv sshd[2470]: pam_unix(sshd:session): session opened for user nauczyciel07(uid=1003) by (uid=0)
Sep 15 12:05:10 srv sshd[2501]: Failed password for sekretariat from 10.0.0.31 port 52800 ssh2
Sep 15 12:05:19 srv sshd[2501]: Accepted password for sekretariat from 10.0.0.31 port 52800 ssh2
Sep 15 13:44:02 srv sshd[2560]: Failed password for invalid user ubnt from 198.51.100.40 port 41101 ssh2
Sep 15 13:44:05 srv sshd[2560]: Connection closed by invalid user ubnt 198.51.100.40 port 41101 [preauth]
Sep 15 14:10:33 srv sshd[2601]: Received disconnect from 10.0.0.23 port 52211:11: disconnected by user
"""

# Wpisy z dwóch serwerów (srv, potem www), każdy plik osobno chronologiczny.
SRV = [
    ("Sep 30 23:58:10", "srv sshd[4101]: Accepted publickey for backup from 10.0.0.12 port 50190 ssh2"),
    ("Sep 30 23:59:41", "srv sshd[4105]: Failed password for root from 198.51.100.23 port 40122 ssh2"),
    ("Oct  1 00:00:03", "srv sshd[4110]: Failed password for root from 198.51.100.23 port 40188 ssh2"),
    ("Oct  1 00:01:15", "srv sshd[4120]: Failed password for admin from 203.0.113.77 port 33012 ssh2"),
    ("Oct  1 00:01:21", "srv sshd[4120]: Failed password for admin from 203.0.113.77 port 33012 ssh2"),
    ("Oct  1 00:02:02", "srv sshd[4127]: Accepted password for admin from 203.0.113.77 port 33090 ssh2"),
    ("Oct  1 00:03:30", "srv sshd[4130]: Accepted password for nauczyciel07 from 10.0.0.23 port 52211 ssh2"),
    ("Oct  1 00:05:00", "srv CRON[4140]: (root) CMD (/usr/local/bin/backup.sh)"),
]
WWW = [
    ("Sep 30 23:59:02", "www nginx[880]: 10.0.0.23 \"GET /plan/ HTTP/1.1\" 200"),
    ("Oct  1 00:00:30", "www nginx[880]: 198.51.100.23 \"GET /wp-login.php HTTP/1.1\" 404"),
    ("Oct  1 00:01:30", "www nginx[880]: 203.0.113.77 \"POST /panel/login HTTP/1.1\" 401"),
    ("Oct  1 00:01:45", "www nginx[880]: 203.0.113.77 \"POST /panel/login HTTP/1.1\" 401"),
    ("Oct  1 00:01:58", "www nginx[880]: 203.0.113.77 \"GET /panel/config.bak HTTP/1.1\" 200"),
    ("Oct  1 00:04:10", "www nginx[880]: 10.0.0.31 \"GET /dziennik/oceny HTTP/1.1\" 200"),
    ("Oct  1 00:06:00", "www nginx[880]: 10.0.0.23 \"GET /plan/ HTTP/1.1\" 200"),
    ("Oct  1 00:07:12", "www nginx[880]: 10.0.0.31 \"GET /dziennik/ HTTP/1.1\" 200"),
]


def probes(items, target):
    low, high, count = 0, len(items) - 1, 0
    while low <= high:
        middle = (low + high) // 2
        count += 1
        if items[middle] == target:
            return count
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return count


def blocklist():
    last = "2.166.25.214"
    for seed in range(1000):
        rng = random.Random(seed)
        addresses = set()
        while len(addresses) < 9999:
            a = f"{rng.randint(1, 223)}.{rng.randint(0, 255)}." \
                f"{rng.randint(0, 255)}.{rng.randint(1, 254)}"
            if a not in (last, "10.0.0.7"):
                addresses.add(a)
        items = list(addresses)
        rng.shuffle(items)
        items.append(last)
        ordered = sorted(items)
        if probes(ordered, last) == 12 and probes(ordered, "10.0.0.7") == 14:
            return items
    raise RuntimeError("nie znaleziono ziarna")


def main():
    DATA.mkdir(exist_ok=True)
    (DATA / "auth_l8.log").write_text(AUTH_L8, encoding="utf-8")
    rows = [f"{t} {m}" for t, m in SRV + WWW]
    (DATA / "two_servers.log").write_text("\n".join(rows) + "\n", encoding="utf-8")
    items = blocklist()
    (DATA / "blocklist.txt").write_text("\n".join(items) + "\n", encoding="utf-8")
    print("dane L8 zapisane w", DATA)


if __name__ == "__main__":
    main()
