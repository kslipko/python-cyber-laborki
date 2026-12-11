"""Szczyt pamięci: summarize na liście (load_all) i na generatorze (entries)."""
import os
import sys
import time
import tracemalloc

import analysis
import log


def measure(name, make_entries):
    tracemalloc.start()
    start = time.perf_counter()
    result = analysis.summarize(make_entries())
    seconds = time.perf_counter() - start
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    print(f"{name:10s} szczyt pamięci: {peak / 2**20:7.2f} MB, "
          f"czas {seconds:.2f} s, wpisów {result['entries']}")


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "big.log"
    print(f"plik {path}: {os.path.getsize(path) / 2**20:.1f} MB")
    measure("lista", lambda: log.load_all(path))
    measure("generator", lambda: log.entries(path))
