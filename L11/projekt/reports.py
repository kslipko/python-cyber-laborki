"""Raporty z dziennika: adresy podejrzane, podgląd raportów i wysyłka.

Rozbudowa modułów z L9 przygotowana przez kolegę z pracowni.
Polecenia: (brak) | show NAZWA | suspicious PRÓG | send NAZWA
"""
import json
import os
import random
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import analysis
import events
import log

LOG_FILE = "data/auth_l11.log"
REPORTS_DIR = "reports"
MEMORY_FILE = "data/memory.json"
SETTINGS_FILE = "data/settings.txt"
TOKEN_VAR = "A34_TOKEN"  # nosec B105 # to nazwa zmiennej środowiskowej, nie token


def load_settings(path=SETTINGS_FILE):
    """Ustawienia programu (słownik) z pliku JSON path.

    Plik, który nie jest poprawnym JSON-em ze słownikiem, to ValueError;
    jego treść nigdy nie jest wykonywana jako kod.
    """
    with open(path, encoding="utf-8") as file:
        settings = json.load(file)
    if not isinstance(settings, dict):
        raise ValueError(f"plik ustawień nie zawiera słownika: {path}")
    return settings


def headers():
    """Nagłówki HTTP do wysyłki raportu na szkolny serwer.

    Token pochodzi ze zmiennej środowiskowej TOKEN_VAR (A34_TOKEN); gdy jej
    nie ma, zgłaszany jest RuntimeError. W kodzie nie ma wartości zapasowej.
    """
    token = os.environ.get(TOKEN_VAR)
    if not token:
        raise RuntimeError(f"brak zmiennej środowiskowej {TOKEN_VAR}")
    return {"Authorization": "Bearer " + token,
            "Content-Type": "text/plain; charset=utf-8"}


def report_path(name):
    """Ścieżka pliku raportu o nazwie name wewnątrz katalogu raportów.

    Ścieżka jest rozwijana (resolve: "..", dowiązania); nazwa, która
    wychodzi poza katalog raportów albo jest bezwzględna, to ValueError.
    """
    base = Path(REPORTS_DIR).resolve()
    target = (base / name).resolve()
    if Path(name).is_absolute() or not target.is_relative_to(base):
        raise ValueError(f"nazwa raportu wychodzi poza katalog raportów: {name}")
    return target


def alarm_threshold(text):
    """Próg alarmu (liczba nieudanych prób) z tekstu text: liczba 1-1000.

    Każda inna wartość, także tekst, który nie jest liczbą zapisaną cyframi
    0-9, to ValueError.
    """
    value = text.strip()
    if not value or not (value.isascii() and value.isdigit()):
        raise ValueError(f"próg alarmu nie jest liczbą: {text}")
    threshold = int(value)
    if not 1 <= threshold <= 1000:
        raise ValueError(f"próg alarmu poza zakresem 1–1000: {text}")
    return threshold


def suspicious(entries, threshold):
    """Adresy spoza szkoły z co najmniej threshold nieudanymi próbami."""
    condition = analysis.and_also(analysis.CRITERIA["failed"],
                                  analysis.CRITERIA["external"])
    index = analysis.address_index(analysis.filter_events(entries, condition))
    return sorted(a for a, items in index.items() if len(items) >= threshold)


def build_report(entries, threshold):
    """Wiersze raportu: podsumowanie i adresy podejrzane."""
    summary = analysis.summarize(entries)
    rows = [f"wpisów: {summary['entries']}"]
    for category, count in sorted(summary["categories"].items()):
        rows.append(f"{category}: {count}")
    rows.append(f"podejrzane (próg {threshold}):")
    rows.extend("  " + a for a in suspicious(entries, threshold))
    return rows


def save_report(name, rows):
    """Zapisuje raport rows pod nazwą name w katalogu raportów."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(report_path(name), "w", encoding="utf-8") as file:
        file.write("\n".join(rows) + "\n")


def sample(entries, n, seed=None):
    """Losowa próbka n wpisów do ręcznego przeglądu."""
    return random.Random(seed).sample(list(entries), n)  # nosec B311 # próbka do przeglądu, nie kryptografia


def save_memory(addresses, path=MEMORY_FILE):
    """Zapamiętuje listę adresów podejrzanych (JSON) w pliku path."""
    with open(path, "w", encoding="utf-8") as file:
        json.dump(list(addresses), file)


def load_memory(path=MEMORY_FILE):
    """Lista adresów zapamiętanych w pliku path (JSON); brak pliku: [].

    Plik, który nie jest listą tekstów w JSON-ie, to ValueError.
    """
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as file:
        addresses = json.load(file)
    if not isinstance(addresses, list) or \
            not all(isinstance(a, str) for a in addresses):
        raise ValueError(f"plik pamięci nie zawiera listy adresów: {path}")
    return addresses


def show(name):
    """Treść zapisanego raportu name."""
    with open(report_path(name), encoding="utf-8") as file:
        return file.read()


def send(name, server):
    """Wysyła raport name na serwer server; zwraca status HTTP."""
    if urllib.parse.urlsplit(server).scheme not in ("http", "https"):
        raise ValueError(f"niedozwolony adres serwera: {server}")
    data = show(name).encode("utf-8")
    request = urllib.request.Request(server, data=data, headers=headers())
    with urllib.request.urlopen(request, timeout=5) as response:  # nosec B310 # schemat sprawdzony wyżej: tylko http(s)
        return response.status


def main(args):
    settings = load_settings()
    entries = log.load_all(LOG_FILE)
    if args[:1] == ["show"]:
        print(show(args[1]), end="")
    elif args[:1] == ["suspicious"]:
        found = suspicious(entries, alarm_threshold(args[1]))
        print("\n".join(found) if found else "brak adresów podejrzanych")
    elif args[:1] == ["send"]:
        print("status:", send(args[1], settings["server"]))
    else:
        threshold = settings["threshold"]
        rows = build_report(entries, threshold)
        save_report("report.txt", rows)
        known = load_memory()
        new = [a for a in suspicious(entries, threshold) if a not in known]
        save_memory(known + new)
        print("\n".join(rows))
        print("nowe adresy podejrzane:", ", ".join(new) or "brak")
        for event in map(events.create, sample(entries, 3, seed=1)):
            print("do przeglądu:", event.description())


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except ValueError as error:
        print(f"błąd: {error}")
        sys.exit(1)
