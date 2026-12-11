"""Zadanie 2: match/case i porównanie z łańcuchem."""
import sys

from task1_chain import classify

LOGIN_CATEGORIES = ("nieudane logowanie", "nieistniejace konto",
                    "udane logowanie")


def _is_port(text):
    return text.isascii() and text.isdigit()


def parse_line(line):
    """Rozbiór wiersza według budowy (słowa od szóstego) instrukcją match.

    Zwraca krotkę (category, user, address) albo None.

    >>> parse_line("Sep 15 08:14:22 srv sshd[2210]: Failed password for "
    ...            "admin from 10.0.0.55 port 51322 ssh2")
    ('nieudane logowanie', 'admin', '10.0.0.55')
    >>> parse_line("Sep 15 08:14:22 srv sshd[1]: Failed password for admin "
    ...            "from") is None
    True
    """
    match line.split()[5:]:
        case ["Failed", "password", "for", "invalid", "user", user,
              "from", address, "port", port, *_] if _is_port(port):
            return ("nieistniejace konto", user, address)
        case ["Failed", "password", "for", user,
              "from", address, "port", port, *_] if _is_port(port):
            return ("nieudane logowanie", user, address)
        case ["Accepted", "password" | "publickey", "for", user,
              "from", address, "port", port, *_] if _is_port(port):
            return ("udane logowanie", user, address)
        case _:
            return None


def count_items(path):
    """Liczba wierszy pliku w każdej kategorii (stała kolejność kluczy)."""
    counts = dict.fromkeys(("nieudane logowanie", "nieistniejace konto",
                            "udane logowanie", "nierozpoznane"), 0)
    with open(path, encoding="utf-8") as file:
        for line in file:
            result = parse_line(line)
            counts[result[0] if result else "nierozpoznane"] += 1
    return counts


def _as_login_category(category):
    return category if category in LOGIN_CATEGORIES else "inne"


def diffs(path):
    """Wiersze, w których łańcuch (classify) i match dają różne kategorie.

    Kategorie spoza trzech kategorii logowania (inne, rozłączenie, None)
    są traktowane jednakowo jako "inne".
    """
    result = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.rstrip("\n")
            parsed = parse_line(line)
            by_match = parsed[0] if parsed else "inne"
            if _as_login_category(classify(line)) != by_match:
                result.append(line)
    return result


def main(args):
    """Gotowa część (odtworzona): liczniki i lista różnic."""
    path = args[0] if args else "data/auth_l8.log"
    for category, count in count_items(path).items():
        print(f"{category}: {count}")
    print("różnice między łańcuchem a match:")
    for line in diffs(path):
        print("  " + line)


if __name__ == "__main__":
    main(sys.argv[1:])
