"""Zadanie 1: wczytanie i oczyszczenie dzienników, jedna oś czasu."""
import pandas as pd

import log

AUTH_COLUMNS = ["timestamp", "category", "user", "address"]
FIREWALL_COLUMNS = ["timestamp", "action", "protocol", "source",
                    "source_port", "target", "target_port"]
LOCAL_ZONE = "Europe/Warsaw"        # w listopadzie CET = UTC + 1 h


def _unique_lines(path):
    with open(path, encoding="utf-8") as file:
        lines = file.read().splitlines()
    return lines, list(dict.fromkeys(lines))   # kolejność pierwszego wystąpienia


def counter(path):
    """Liczby wierszy: wszystkich, powtórzonych, rozpoznanych i odrzuconych.

    Wiersz powtórzony w całości liczy się raz; odrzucone to wiersze
    (bez powtórzeń), których log.parse_line nie rozpoznaje.
    """
    lines, unique = _unique_lines(path)
    recognized = sum(1 for line in unique if log.parse_line(line) is not None)
    return {"lines": len(lines), "repeated": len(lines) - len(unique),
            "recognized": recognized, "rejected": len(unique) - recognized}


def load_auth(path, year):
    """Tabela timestamp, category, user, address z dziennika sshd.

    Powtórzone wiersze tekstu są usuwane przed rozbiorem (dwie próby różniące
    się numerem procesu i portem zostają jako dwa wpisy). timestamp ma typ
    datetime64 z rokiem year; tabela jest posortowana według czasu.
    """
    _, unique = _unique_lines(path)
    entries = [entry for entry in map(log.parse_line, unique) if entry]
    table = pd.DataFrame(entries, columns=AUTH_COLUMNS)
    text = table["timestamp"].str.split().str.join(" ")     # "Nov  9" -> "Nov 9"
    table["timestamp"] = pd.to_datetime(str(year) + " " + text,
                                        format="%Y %b %d %H:%M:%S")
    return (table.sort_values("timestamp", kind="stable")
                 .reset_index(drop=True))


def load_firewall(path):
    """Tabela zapory w czasie lokalnym serwera (bez strefy), porty jako int.

    Pomija wiersze bez portu, obcięte i z portem, który nie jest liczbą.
    """
    table = pd.read_csv(path, dtype=str, keep_default_na=False)
    table = table[FIREWALL_COLUMNS]
    for column in ("source_port", "target_port"):
        table = table[table[column].str.fullmatch(r"[0-9]+")]
    table = table[(table != "").all(axis=1)].copy()
    for column in ("source_port", "target_port"):
        table[column] = table[column].astype(int)
    table["timestamp"] = (pd.to_datetime(table["timestamp"], utc=True)
                            .dt.tz_convert(LOCAL_ZONE).dt.tz_localize(None))
    return (table.sort_values("timestamp", kind="stable")
                 .reset_index(drop=True))


def main():
    """Gotowa część (odtworzona)."""
    c = counter("data/auth.log")
    auth = load_auth("data/auth.log", 2026)
    print(f"auth.log: {c['lines']} wierszy, powtórzonych {c['repeated']}, "
          f"odrzuconych {c['rejected']}, rozpoznanych wpisów {len(auth)}")
    print(auth["category"].value_counts().to_string())
    with open("data/firewall.csv", encoding="utf-8") as file:
        raw = sum(1 for _ in file) - 1
    firewall = load_firewall("data/firewall.csv")
    print(f"firewall.csv: {raw} wierszy, po oczyszczeniu {len(firewall)}")
    print(f"okres: {auth['timestamp'].min()} – {auth['timestamp'].max()} "
          f"(czas lokalny serwera)")
    a = "203.0.113.77"
    print(f"pierwszy wpis zapory z {a}: "
          f"{firewall.loc[firewall['source'] == a, 'timestamp'].min()}")
    print(f"pierwszy wpis auth z {a}:   "
          f"{auth.loc[auth['address'] == a, 'timestamp'].min()}")


if __name__ == "__main__":
    main()
