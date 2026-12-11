"""Czytanie dziennika sshd: rozbiór wiersza, wariant listowy i generatory.

Wpis to krotka (czas, kategoria, konto, adres), np.
("Sep 12 08:14:22", "nieudane logowanie", "admin", "10.0.0.55").
Kategorie: "nieudane logowanie", "nieistniejace konto", "udane logowanie".
"""
import re

__all__ = ["parse_line", "load_all", "read", "entries", "entries_from"]

_LINE = re.compile(
    r"(?P<time>[A-Z][a-z]{2} [ 0-9][0-9] [0-9]{2}:[0-9]{2}:[0-9]{2}) \S+ "
    r"sshd\[[0-9]+\]: (?P<result>Failed|Accepted) (?:password|publickey) "
    r"for (?P<invalid>invalid user )?(?P<user>\S+) from "
    r"(?P<address>[0-9]{1,3}(?:\.[0-9]{1,3}){3}) port [0-9]+ ssh2(?::.*)?",
    re.ASCII,
)


def parse_line(line):
    """Zamienia wiersz dziennika line na wpis albo zwraca None (gotowa).

    >>> parse_line("Sep 12 08:14:22 srv sshd[2210]: Failed password for "
    ...            "admin from 10.0.0.55 port 51322 ssh2")
    ('Sep 12 08:14:22', 'nieudane logowanie', 'admin', '10.0.0.55')
    >>> parse_line("Sep 12 08:14:22 srv CRON[1]: (root) CMD (ls)") is None
    True
    """
    match = _LINE.fullmatch(line.rstrip("\r\n"))
    if match is None:
        return None
    if match["result"] == "Accepted":
        category = "udane logowanie"
    elif match["invalid"]:
        category = "nieistniejace konto"
    else:
        category = "nieudane logowanie"
    return (match["time"], category, match["user"], match["address"])


def load_all(path):
    """Lista wszystkich rozpoznanych wpisów z pliku path (gotowa)."""
    with open(path, encoding="utf-8") as file:
        result = []
        for line in file.readlines():
            entry = parse_line(line)
            if entry is not None:
                result.append(entry)
        return result


def read(path):
    """Generator kolejnych wierszy pliku path, bez znaku końca wiersza.

    Plik jest otwierany instrukcją with i zamykany, gdy generator dojdzie do
    końca albo zostanie zamknięty (close() lub usunięty).
    """
    with open(path, encoding="utf-8") as file:
        for line in file:
            yield line.rstrip("\n")


def entries_from(lines):
    """Generator wpisów z dowolnego źródła wierszy lines (lista, read, stdin).

    Wiersze, których parse_line nie rozpoznaje, są pomijane.

    >>> list(entries_from(["śmieci", "Sep 12 08:14:22 srv sshd[1]: Accepted "
    ...                    "password for a from 10.0.0.1 port 1 ssh2"]))
    [('Sep 12 08:14:22', 'udane logowanie', 'a', '10.0.0.1')]
    """
    for line in lines:
        entry = parse_line(line)
        if entry is not None:
            yield entry


def entries(path):
    """Generator rozpoznanych wpisów z pliku path (potok read -> parse_line)."""
    yield from entries_from(read(path))
