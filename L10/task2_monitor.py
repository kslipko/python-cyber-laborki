"""Zadanie 2: wyciek deskryptorów w monitorze i jego naprawa."""
import os
import sys
import time
import tracemalloc

PATH = "data/monitor.log"
THRESHOLD = 90.0
CHECKPOINTS = (1, 10, 100, 1000, 10000)
WEEK = 7 * 24 * 60


def open_files():
    """Liczba otwartych deskryptorów procesu (gotowa, tylko Linux)."""
    return len(os.listdir("/proc/self/fd"))


def process_data(file):
    """Lista alarmów z pliku; wiersz bez liczby to ValueError (gotowa)."""
    alarms = []
    for number, line in enumerate(file, start=1):
        try:
            value = float(line)
        except ValueError:
            raise ValueError(f"wiersz {number} bez liczby: {line.strip()!r}")
        if value > THRESHOLD:
            alarms.append((number, value))
    return alarms


def cycle_w4(path, minute, report):
    """Wersja z wykładu W4 (gotowa, z wyciekiem)."""
    file = open(path, encoding="utf-8")
    try:
        alarms = process_data(file)
        file.close()
        return alarms
    except ValueError as e:
        report.append((minute, e))
        return []


def cycle(path, minute, report):
    """Jedna minuta monitora: lista alarmów albo [] i wpis (minute, tekst)."""
    try:
        with open(path, encoding="utf-8") as file:
            return process_data(file)
    except ValueError as e:
        report.append((minute, str(e)))
        return []


def listing(func, path, n):
    """n minut pracy func z jednym raportem; pliki i pamięć przed i po."""
    report = []
    files_before = open_files()
    tracemalloc.start()
    try:
        memory_before = tracemalloc.get_traced_memory()[0]
        for minute in range(1, n + 1):
            func(path, minute, report)
        memory_after = tracemalloc.get_traced_memory()[0]
    finally:
        tracemalloc.stop()
    return {"files": (files_before, open_files()),
            "memory": (memory_before, memory_after)}


def main(args):
    """Gotowa część (odtworzona). Argumenty: [w4] [wolno]."""
    func = cycle_w4 if "w4" in args else cycle
    slow = "wolno" in args
    if slow:
        print(f"PID {os.getpid()}; w drugim terminalu: "
              f"ls /proc/{os.getpid()}/fd | wc -l", flush=True)
    report = []
    tracemalloc.start()
    for minute in range(1, WEEK + 1):
        func(PATH, minute, report)
        if minute in CHECKPOINTS:
            print(f"minuta {minute}: otwartych plików {open_files()}",
                  flush=True)
        if slow:
            time.sleep(0.02)
    memory = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    print(f"tydzień przepracowany; wpisów w raporcie: {len(report)}; "
          f"pamięć: {memory / 2**20:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1:])
