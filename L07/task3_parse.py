"""Zadanie 3: rozbiór wiersza dziennika sshd."""
import re

LINE_RE = re.compile(
    r"(?P<time>[A-Z][a-z]{2} [ 0-9][0-9] [0-9]{2}:[0-9]{2}:[0-9]{2}) "
    r"(?P<host>\S+) sshd\[(?P<pid>[0-9]+)\]: "
    r"(?P<result>Failed|Accepted) (?P<method>password|publickey) for "
    r"(?P<invalid>invalid user )?(?P<user>\S+) "
    r"from (?P<address>[0-9]{1,3}(?:\.[0-9]{1,3}){3}) "
    r"port (?P<port>[0-9]+) ssh2(?::.*)?",
    re.ASCII,
)


def parse_line(line):
    """Zamienia wiersz o próbie logowania na słownik albo zwraca None.

    >>> d = parse_line("Sep 15 08:14:22 srv sshd[2210]: Failed password "
    ...                "for admin from 10.0.0.55 port 51322 ssh2")
    >>> d["time"], d["pid"], d["user"], d["invalid_user"], d["port"]
    ('Sep 15 08:14:22', 2210, 'admin', False, 51322)
    >>> parse_line("Sep  9 21:57:59 srv sshd[1]: Failed password for") is None
    True
    """
    match = LINE_RE.fullmatch(line.rstrip("\r\n"))
    if match is None:
        return None
    address = match["address"]
    if any(int(octet) > 255 for octet in address.split(".")):
        return None
    port = int(match["port"])
    if not 0 < port <= 65535:
        return None
    return {
        "time": match["time"],
        "host": match["host"],
        "pid": int(match["pid"]),
        "result": match["result"],
        "method": match["method"],
        "user": match["user"],
        "invalid_user": match["invalid"] is not None,
        "address": address,
        "port": port,
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/auth_l7.log"
    with open(path, encoding="utf-8") as file:
        for number, row in enumerate(file, start=1):
            print(number, parse_line(row))
