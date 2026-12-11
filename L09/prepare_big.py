"""Tworzy big.log: 300 000 wierszy (ok. 27 MB) z powielonego auth_l9.log."""
import itertools

with open("data/auth_l9.log", encoding="utf-8") as source:
    rows = source.read().splitlines()
with open("big.log", "w", encoding="utf-8") as target:
    for row in itertools.islice(itertools.cycle(rows), 300_000):
        target.write(row + "\n")
print("zapisano big.log")
