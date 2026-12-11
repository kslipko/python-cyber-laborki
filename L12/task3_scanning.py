"""Zadanie 3: wykrycie skanowania portów (okno przesuwne)."""
from collections import Counter

import pandas as pd

from task1_load import load_auth, load_firewall
from task2_correlation import series

SCAN_COLUMNS = ["source", "ports", "beginning", "end"]


def _best_window(times, ports, span):
    """Największa liczba różnych portów w oknie [t, t + span) - dwa wskaźniki."""
    best = (0, None, None)
    counts = Counter()
    left = 0
    for right in range(len(times)):
        counts[ports[right]] += 1
        while times[right] - times[left] >= span:
            counts[ports[left]] -= 1
            if not counts[ports[left]]:
                del counts[ports[left]]
            left += 1
        if len(counts) > best[0]:
            best = (len(counts), times[left], times[right])
    return best


def scans(firewall, threshold=20, window="60s"):
    """Adresy, które w jakimkolwiek oknie window łączyły się z >= threshold
    różnymi portami. Okno przesuwne (może zaczynać się w dowolnej chwili).

    Kolumny: source, ports (najwięcej różnych portów w jednym oknie),
    beginning i end (pierwszy i ostatni wpis adresu w tym oknie);
    wiersze posortowane według początku.
    """
    span = pd.Timedelta(window)
    rows = []
    ordered = firewall.sort_values("timestamp", kind="stable")
    for source, group in ordered.groupby("source", sort=False):
        if group["target_port"].nunique() < threshold:
            continue
        count, beginning, end = _best_window(list(group["timestamp"]),
                                             list(group["target_port"]), span)
        if count >= threshold:
            rows.append((source, count, beginning, end))
    table = pd.DataFrame(rows, columns=SCAN_COLUMNS)
    return table.sort_values("beginning", kind="stable").reset_index(drop=True)


def scans_floor(firewall, threshold=20):
    """Ta sama reguła liczona w pełnych minutach (floor) - do porównania."""
    minutes = firewall.assign(minute=firewall["timestamp"].dt.floor("min"))
    counts = minutes.groupby(["source", "minute"])["target_port"].nunique()
    return sorted(counts[counts >= threshold].index.get_level_values(0).unique())


def incidents(candidates, scans_table):
    """Posortowane adresy obecne i w wyniku series, i w wyniku scans."""
    return sorted(set(candidates["address"]) & set(scans_table["source"]))


def main():
    """Gotowa część (odtworzona)."""
    firewall = load_firewall("data/firewall.csv")
    found = scans(firewall)
    print("Skanowanie portów (próg 20 portów, okno przesuwne 60 s):")
    print(found.to_string(index=False))
    print("Ta sama reguła w pełnych minutach (floor):", scans_floor(firewall))
    print("Powolny skan, okno 30 min:",
          list(scans(firewall, window="30min")["source"]))
    candidates = series(load_auth("data/auth.log", 2026))
    print("Incydent (skan + seria zakończona logowaniem):",
          incidents(candidates, found))


if __name__ == "__main__":
    main()
