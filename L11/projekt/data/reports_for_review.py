"""Raporty z dziennika: adresy podejrzane, podgląd raportów i wysyłka.

Rozbudowa modułów z L9 przygotowana przez kolegę z pracowni.
Polecenia: (brak) | show NAZWA | suspicious PRÓG | send NAZWA
"""
import os
import random
import sys
import urllib.request
import pickle

import analysis
import events
import log

LOG_FILE = "data/auth_l11.log"
REPORTS_DIR = "reports"
MEMORY_FILE = "data/memory.pkl"
SETTINGS_FILE = "data/settings.txt"
API_TOKEN = "a34-szkola-DEMO-7f3c9e1b5a"


def load_settings(path=SETTINGS_FILE):
    """Ustawienia programu (słownik) z pliku path."""
    with open(path, encoding="utf-8") as file:
        text = file.read()
    # plik zawiera słownik, eval od razu daje gotowy obiekt
    return eval(text)


def headers():
    """Nagłówki HTTP do wysyłki raportu na szkolny serwer."""
    return {"Authorization": "Bearer " + API_TOKEN,
            "Content-Type": "text/plain; charset=utf-8"}


def report_path(name):
    """Ścieżka pliku raportu o nazwie name w katalogu raportów."""
    return os.path.join(REPORTS_DIR, name)


def alarm_threshold(text):
    """Próg alarmu (liczba nieudanych prób) z tekstu text."""
    return int(text)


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
    return random.Random(seed).sample(list(entries), n)


def save_memory(addresses, path=MEMORY_FILE):
    """Zapamiętuje listę adresów podejrzanych między uruchomieniami."""
    with open(path, "wb") as file:
        pickle.dump(list(addresses), file)


def load_memory(path=MEMORY_FILE):
    """Lista adresów zapamiętanych w poprzednim uruchomieniu."""
    if not os.path.exists(path):
        return []
    with open(path, "rb") as file:
        return pickle.load(file)


def show(name):
    """Treść zapisanego raportu name."""
    with open(report_path(name), encoding="utf-8") as file:
        return file.read()


def send(name, server):
    """Wysyła raport name na serwer server; zwraca status HTTP."""
    data = show(name).encode("utf-8")
    request = urllib.request.Request(server, data=data, headers=headers())
    with urllib.request.urlopen(request, timeout=5) as response:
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
    main(sys.argv[1:])
