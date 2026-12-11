"""Odtworzenie danych tygodnia 9-15 listopada 2026 do L12.

Oryginalnych danych nie było. Ten generator tworzy dane z tą samą historią
co w instrukcji (skan i włamanie z 203.0.113.77, literówki nauczyciela07,
szybki skan 198.51.100.23, powolny skan 198.51.100.40, boty), ale liczby
ogólne (wiersze, wpisy) są inne niż w oryginale.

Uruchom z katalogu L12:  python3 tools/generuj_dane.py
"""
import csv
import json
import random
import struct
from datetime import datetime, timedelta
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
RNG = random.Random(1112)
START = datetime(2026, 11, 9, 0, 0, 0)          # poniedziałek, czas lokalny
END = datetime(2026, 11, 15, 23, 0, 0)
SERVER = "192.168.10.20"
UTC_OFFSET = timedelta(hours=1)                  # CET = UTC + 1 h

pid = [60000]
FAILED_FROM = set()


def next_pid():
    pid[0] += RNG.randint(1, 9)
    return pid[0]


def stamp(t):
    return f"{t:%b} {t.day:2d} {t:%H:%M:%S}"


def sshd(t, text, p=None):
    return (t, f"{stamp(t)} srv sshd[{p or next_pid()}]: {text}")


def attempt(t, user, address, ok=False, invalid=False, method="password"):
    p = next_pid()
    port = RNG.randint(32768, 60999)
    if ok:
        tail = " ssh2: ED25519 SHA256:k3Yv0" if method == "publickey" else " ssh2"
        rows = [sshd(t, f"Accepted {method} for {user} from {address} port {port}{tail}", p),
                sshd(t, f"pam_unix(sshd:session): session opened for user {user}(uid=1{RNG.randint(100, 999)}) by (uid=0)", p)]
        end = t + timedelta(minutes=RNG.randint(3, 90))
        rows.append(sshd(end, f"pam_unix(sshd:session): session closed for user {user}", p))
        return rows
    inv = "invalid user " if invalid else ""
    FAILED_FROM.add(address)
    rows = []
    if invalid:
        rows.append(sshd(t, f"Invalid user {user} from {address} port {port}", p))
    rows.append(sshd(t, f"Failed password for {inv}{user} from {address} port {port} ssh2", p))
    if RNG.random() < 0.6:
        rows.append(sshd(t + timedelta(seconds=1),
                         f"Connection closed by {inv}{user} {address} port {port} [preauth]", p))
    return rows


def rand_time(day_from=START, day_to=END):
    span = int((day_to - day_from).total_seconds())
    return day_from + timedelta(seconds=RNG.randint(0, span))


def auth_rows():
    rows = []
    # --- normalna praca szkoły: nauczyciele i administracja (sieć 192.168.x)
    staff = {f"nauczyciel{n:02d}": f"192.168.4.{10 + n}" for n in range(1, 13)}
    staff.update({"sekretariat": "192.168.2.31", "dyrektor": "192.168.2.10",
                  "admin": "192.168.10.55"})
    for day in range(7):
        date = START + timedelta(days=day)
        workday = day < 5
        for user, address in staff.items():
            logins = RNG.randint(1, 3) if workday else (1 if RNG.random() < 0.15 else 0)
            for _ in range(logins):
                hour = RNG.randint(7, 15) if workday else RNG.randint(10, 18)
                t = date + timedelta(hours=hour, minutes=RNG.randint(0, 59),
                                     seconds=RNG.randint(0, 59))
                if user == "nauczyciel07" and day == 1 and hour == 8:
                    continue
                if RNG.random() < 0.08:          # literówka w haśle
                    rows += attempt(t - timedelta(seconds=40), user, address)
                rows += attempt(t, user, address, ok=True)
        # kopia zapasowa: codziennie o 01:0x kluczem z serwera kopii
        t = date + timedelta(hours=1, minutes=RNG.randint(0, 5), seconds=RNG.randint(0, 59))
        rows += attempt(t, "backup", "192.168.10.5", ok=True, method="publickey")
    # wtorek 10.11: nauczyciel07 sześć razy myli hasło (nowe hasło po zmianie)
    t0 = datetime(2026, 11, 10, 8, 5, 12)
    for i, gap in enumerate([0, 48, 51, 47, 55, 46]):
        t0 += timedelta(seconds=gap)
        rows += attempt(t0, "nauczyciel07", "192.168.4.17")
    rows += attempt(datetime(2026, 11, 10, 8, 9, 31), "nauczyciel07", "192.168.4.17", ok=True)

    # --- boty: 200 adresów z dużą liczbą prób + 22 z małą
    invalid_users = ["test", "oracle", "ubnt", "pi", "git", "postgres", "user",
                     "ftpuser", "guest", "support", "minecraft", "hadoop",
                     "ansible", "deploy", "jenkins", "student", "uczen"]
    existing = ["root", "root", "root", "admin", "backup", "sekretariat"]
    pool = [f"{net}.{h}" for net in ("192.0.2", "198.51.100", "203.0.113")
            for h in range(1, 255)]
    reserved = {"192.0.2.10", "203.0.113.20", "198.51.100.47", "203.0.113.77",
                "198.51.100.23", "198.51.100.40"}
    pool = [a for a in pool if a not in reserved]
    RNG.shuffle(pool)
    big = pool[:200]
    counts = [400] + [RNG.randint(15, 110) for _ in range(199)]
    # 225 adresów z nieudanymi próbami łącznie (jak w instrukcji): 200 dużych,
    # reszta małych; zostaw miejsce na 203.0.113.77, .23, .40 i 203.0.113.20
    already = len(FAILED_FROM | {"203.0.113.77", "198.51.100.23",
                                 "198.51.100.40", "203.0.113.20"})
    small = pool[200:200 + 225 - 200 - already]
    small_counts = [RNG.randint(1, 13) for _ in small]
    for address, count in list(zip(big, counts)) + list(zip(small, small_counts)):
        t = datetime(2026, 11, 11, 0, 0, 0) if count == 400 else rand_time()
        for _ in range(count):
            t += timedelta(seconds=RNG.randint(2, 400))
            if t > END:
                t = rand_time()
            if RNG.random() < 0.82:
                rows += attempt(t, RNG.choice(invalid_users), address, invalid=True)
            else:
                rows += attempt(t, RNG.choice(existing), address)
    # 198.51.100.23: kilka prób po szybkim skanie (poniedziałek)
    t = datetime(2026, 11, 9, 14, 25, 3)
    for user, inv in [("admin", False), ("test", True), ("oracle", True),
                      ("root", False), ("ubnt", True)]:
        t += timedelta(seconds=RNG.randint(20, 90))
        rows += attempt(t, user, "198.51.100.23", invalid=inv)
    # 198.51.100.40: dwie próby po powolnym skanie (piątek)
    for t, user in [(datetime(2026, 11, 13, 10, 41, 2), "root"),
                    (datetime(2026, 11, 13, 10, 44, 40), "admin")]:
        rows += attempt(t, user, "198.51.100.40")

    # --- incydent: 203.0.113.77, czwartek 12.11 w nocy
    plan = [("root", False), ("admin", False), ("root", False), ("admin", False),
            ("<script>alert(1)</script>", True), ("backup", False), ("root", False),
            ("admin", False), ("backup", False), ("<script>alert(1)</script>", True),
            ("root", False), ("admin", False), ("backup", False), ("backup", False)]
    t = datetime(2026, 11, 12, 2, 31, 5)
    incident_times = []
    for i, (user, inv) in enumerate(plan):
        if i:
            t += timedelta(seconds=RNG.randint(40, 90))
        rows += attempt(t, user, "203.0.113.77", invalid=inv)
        incident_times.append(t)
    login = datetime(2026, 11, 12, 2, 47, 44)
    rows += attempt(login, "backup", "203.0.113.77", ok=True)
    incident_times.append(login)

    # --- wiersze techniczne
    for day in range(7):
        date = START + timedelta(days=day)
        for minute in range(0, 24 * 60, 10):
            t = date + timedelta(minutes=minute, seconds=1)
            rows.append((t, f"{stamp(t)} srv CRON[{next_pid()}]: pam_unix(cron:session): session opened for user root(uid=0) by (uid=0)"))
        for _ in range(250):
            t = rand_time(date, date + timedelta(hours=23, minutes=59))
            a = RNG.choice(pool)
            rows.append(sshd(t, f"Received disconnect from {a} port {RNG.randint(32768, 60999)}:11: Bye Bye [preauth]"))
    rows = [r for r in rows if datetime(2026, 11, 9, 0, 39, 6) <= r[0] < datetime(2026, 11, 15, 22, 10, 25)]
    rows.sort(key=lambda r: r[0])
    # pierwsze i ostatnie wpisy tygodnia
    rows.insert(0, attempt(datetime(2026, 11, 9, 0, 39, 5), "root", "203.0.113.20")[0])
    rows.append(attempt(datetime(2026, 11, 15, 22, 10, 25), "backup", "192.168.10.5",
                        ok=True, method="publickey")[0])
    # 60 wierszy zapisanych przez syslog dwa razy
    lines = [text for _, text in rows]
    for index in sorted(RNG.sample(range(1, len(lines) - 1), 60), reverse=True):
        lines.insert(index + 1, lines[index])
    return lines, incident_times


def firewall_rows(incident_times):
    rows = []
    clients = [f"192.0.2.{h}" for h in range(1, 255)] + ["192.0.2.10"] * 40 + \
              [f"203.0.113.{h}" for h in range(1, 100)]
    clients = [c for c in clients if c not in ("203.0.113.77", "203.0.113.20")]
    t = START - UTC_OFFSET + timedelta(minutes=7)
    while t < END - UTC_OFFSET:
        t += timedelta(seconds=RNG.randint(5, 37))
        port = RNG.choice([443, 443, 443, 80, 80, 22])
        action = "ACCEPT" if port != 22 or RNG.random() < 0.3 else "DROP"
        rows.append((t, action, "tcp", RNG.choice(clients), RNG.randint(32768, 60999), SERVER, port))
    rows.insert(0, (datetime(2026, 11, 8, 23, 0, 7), "ACCEPT", "tcp", "192.0.2.10", 52145, SERVER, 22))
    rows.insert(1, (datetime(2026, 11, 8, 23, 0, 7), "ACCEPT", "tcp", "192.0.2.10", 48641, SERVER, 443))
    common = [21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993,
              995, 1433, 1521, 1723, 3306, 3389, 5432, 5900, 6379, 8080, 8443]

    def scan(source, start, ports, step):
        t = start
        for port in ports:
            open_port = port in (22, 80, 443, 3306)
            rows.append((t, "ACCEPT" if open_port else "DROP", "tcp", source,
                         RNG.randint(32768, 60999), SERVER, port))
            t += step()

    # 198.51.100.23: 25 portów w 26 s, na przełomie minut (14:20:45-14:21:11)
    gaps = iter([1] * 14 + [1, 1, 1, 1, 1, 1, 1, 1, 2, 2])
    scan("198.51.100.23", datetime(2026, 11, 9, 13, 20, 45), common,
         lambda: timedelta(seconds=next(gaps, 0)))
    # 203.0.113.77: 150 portów w 51 s (01:58:02-01:58:53 czasu lokalnego)
    ports = sorted(set(common) | set(RNG.sample(range(1000, 10000), 125)))[:150]
    ports = list(dict.fromkeys(common + ports))[:150]
    offsets = [i * 51 // 149 for i in range(150)]          # 0 ... 51 s
    it = iter([b - a for a, b in zip(offsets, offsets[1:])] + [0])
    scan("203.0.113.77", datetime(2026, 11, 12, 0, 58, 2), ports, lambda: timedelta(seconds=next(it)))
    # połączenia SSH przy każdej próbie i przy logowaniu
    for t in incident_times:
        rows.append((t - UTC_OFFSET, "ACCEPT", "tcp", "203.0.113.77",
                     RNG.randint(32768, 60999), SERVER, 22))
    # po zalogowaniu: pobranie danych (po chwili logowania, poza oknem)
    for k in range(3):
        rows.append((incident_times[-1] - UTC_OFFSET + timedelta(minutes=5 + k),
                     "ACCEPT", "tcp", "203.0.113.77", RNG.randint(32768, 60999), SERVER, 22))
    # 198.51.100.40: powolny skan, 25 portów co ok. 70 s (piątek 13.11)
    scan("198.51.100.40", datetime(2026, 11, 13, 9, 10, 0), common,
         lambda: timedelta(seconds=RNG.randint(65, 75)))
    rows.sort(key=lambda r: r[0])
    text = [[f"{t:%Y-%m-%dT%H:%M:%S}Z", a, p, s, str(sp), d, str(dp)]
            for t, a, p, s, sp, d, dp in rows]
    # wiersze uszkodzone: bez portu, obcięte, port nie jest liczbą
    for kind in ["noport"] * 12 + ["cut"] * 11 + ["nan"] * 11:
        i = RNG.randrange(2, len(text) - 1)
        broken = list(text[i])
        if kind == "noport":
            broken[6] = ""
        elif kind == "cut":
            broken = broken[:4]
        else:
            broken[RNG.choice([4, 6])] = RNG.choice(["http", "22a", "-", "4 43"])
        text.insert(i, broken)
    return text


def pcap(path):
    """Krótki zrzut: odpowiedzi serwera na skan 203.0.113.77 i zwykły ruch."""
    def ip(a):
        return bytes(int(x) for x in a.split("."))

    def checksum(data):
        if len(data) % 2:
            data += b"\0"
        s = sum(struct.unpack(f"!{len(data) // 2}H", data))
        s = (s >> 16) + (s & 0xFFFF)
        s += s >> 16
        return ~s & 0xFFFF

    def packet(src, dst, sport, dport, flags):
        tcp = struct.pack("!HHIIBBHHH", sport, dport, RNG.getrandbits(32), 0,
                          5 << 4, flags, 64240, 0, 0)
        pseudo = ip(src) + ip(dst) + struct.pack("!BBH", 0, 6, len(tcp))
        tcp = tcp[:16] + struct.pack("!H", checksum(pseudo + tcp)) + tcp[18:]
        header = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(tcp), RNG.getrandbits(16),
                             0x4000, 64, 6, 0, ip(src), ip(dst))
        header = header[:10] + struct.pack("!H", checksum(header)) + header[12:]
        eth = b"\x02\x00\x00\x00\x00\x01" + b"\x02\x00\x00\x00\x00\x02" + b"\x08\x00"
        return eth + header + tcp

    SYN, RST_ACK, SYN_ACK, ACK = 0x02, 0x14, 0x12, 0x10
    frames = []
    t = datetime(2026, 11, 12, 0, 58, 2).timestamp()
    for port in [21, 22, 23, 25, 80, 110, 139, 443, 445, 3306, 3389, 8080]:
        frames.append((t, packet("203.0.113.77", SERVER, 40001, port, SYN)))
        reply = SYN_ACK if port in (22, 80, 443, 3306) else RST_ACK
        frames.append((t + 0.001, packet(SERVER, "203.0.113.77", port, 40001, reply)))
        t += 0.34
    for port in (443, 22):                      # zwykły klient
        frames.append((t, packet("192.0.2.10", SERVER, 52145, port, SYN)))
        frames.append((t + 0.001, packet(SERVER, "192.0.2.10", port, 52145, SYN_ACK)))
        frames.append((t + 0.002, packet("192.0.2.10", SERVER, 52145, port, ACK)))
        t += 1
    with open(path, "wb") as file:
        file.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1))
        for ts, data in frames:
            file.write(struct.pack("<IIII", int(ts), int(ts % 1 * 1e6), len(data), len(data)))
            file.write(data)


def main():
    DATA.mkdir(exist_ok=True)
    lines, incident_times = auth_rows()
    (DATA / "auth.log").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(DATA / "firewall.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["timestamp", "action", "protocol", "source",
                         "source_port", "target", "target_port"])
        writer.writerows(firewall_rows(incident_times))
    pcap(DATA / "capture.pcap")
    (DATA / "policy.json").write_text(json.dumps(
        {"secrets": ["*.key", ".env", "*.pem", "id_rsa*", "*.kdbx"]},
        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (DATA / "www").mkdir(exist_ok=True)
    (DATA / "www" / "index.html").write_text(
        "<!DOCTYPE html><html lang=\"pl\"><head><meta charset=\"utf-8\">"
        "<title>Serwer szkolny</title></head><body><h1>Serwer szkolny "
        "(atrapa do L12)</h1></body></html>\n", encoding="utf-8")
    print("dane L12 zapisane w", DATA)


if __name__ == "__main__":
    main()
