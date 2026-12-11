"""Zadanie 1: program korzystający z pakietu tabulate.

W aktywnym środowisku .venv wypisuje tabelę; poza nim interpreter systemowy
nie widzi pakietu (leży w .venv/lib/pythonX.Y/site-packages) i program
kończy się błędem ModuleNotFoundError.
"""
from tabulate import tabulate

ROWS = [("22", "ssh"), ("80", "http"), ("443", "https")]

if __name__ == "__main__":
    print(tabulate(ROWS, headers=["port", "usługa"], tablefmt="github"))
