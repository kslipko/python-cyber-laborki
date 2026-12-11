"""Zadanie 1: łańcuch if/elif."""


def classify_w2(line):
    """Łańcuch z demonstracji D3a na W2 (odtworzony; gotowa część).

    Błąd: gałąź "Failed password" stoi przed "invalid user", więc próby
    na nieistniejące konto trafiają do "nieudane logowanie".
    """
    if "Failed password" in line:
        return "nieudane logowanie"
    elif "invalid user" in line:
        return "nieistniejace konto"
    elif "Accepted" in line:
        return "udane logowanie"
    else:
        return "inne"


def classify(line):
    """Kategoria wiersza dziennika; gałąź szczegółowa stoi przed ogólną.

    >>> classify("... Failed password for invalid user test from 1.2.3.4 ...")
    'nieistniejace konto'
    >>> classify("... Failed password for root from 1.2.3.4 port 22 ssh2")
    'nieudane logowanie'
    >>> classify("... Accepted publickey for backup from 10.0.0.12 ...")
    'udane logowanie'
    >>> classify("... Connection closed by 1.2.3.4 port 22 [preauth]")
    'rozlaczenie przed logowaniem'
    >>> classify("... session opened for user admin")
    'inne'
    """
    if "Failed password for invalid user" in line:
        return "nieistniejace konto"
    elif "Failed password" in line:
        return "nieudane logowanie"
    elif "Accepted password" in line or "Accepted publickey" in line:
        return "udane logowanie"
    elif "Connection closed by" in line and line.rstrip().endswith("[preauth]"):
        return "rozlaczenie przed logowaniem"
    else:
        return "inne"


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "data/auth_l8.log"
    with open(path, encoding="utf-8") as file:
        for number, row in enumerate(file, start=1):
            row = row.rstrip("\n")
            print(f"{number:2d}  W2: {classify_w2(row):20s} "
                  f"poprawiony: {classify(row):28s}")
