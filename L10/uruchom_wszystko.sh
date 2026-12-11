#!/usr/bin/env bash
# Uruchamia programy L10 i zapisuje wyniki w katalogu wyniki/.
cd "$(dirname "$0")"
mkdir -p wyniki
python3 prepare.py > /dev/null
python3 task1_files.py > wyniki/zadanie1.txt
{
  echo "\$ bash -c 'ulimit -n 1024; python3 task2_monitor.py w4'"
  bash -c 'ulimit -n 1024; python3 task2_monitor.py w4' 2>&1
  echo
  echo "--- krok 2: tryb wolny, liczba deskryptorów co 2 s (ls /proc/PID/fd | wc -l)"
  python3 task2_monitor.py w4 wolno > /dev/null 2>&1 &
  PID=$!; sleep 0.5
  for i in 1 2 3 4 5; do echo "  po $((2*i-2)) s  otwartych: $(ls /proc/$PID/fd 2>/dev/null | wc -l)"; sleep 2; done
  kill $PID 2>/dev/null; wait $PID 2>/dev/null
  echo
  echo "--- krok 3a: tylko with, w raporcie nadal obiekt wyjątku"
  python3 - <<'PY'
import task2_monitor as t, tracemalloc
def cycle_step1(path, minute, report):
    try:
        with open(path, encoding="utf-8") as file:
            return t.process_data(file)
    except ValueError as e:
        report.append((minute, e))
        return []
report = []; tracemalloc.start()
for minute in range(1, t.WEEK + 1): cycle_step1(t.PATH, minute, report)
print(f"otwartych plików {t.open_files()}; wpisów w raporcie: {len(report)}; pamięć: {tracemalloc.get_traced_memory()[0]/2**20:.1f} MB")
PY
  echo
  echo "--- krok 3b: with + tekst komunikatu (python3 task2_monitor.py)"
  python3 task2_monitor.py
  echo
  echo "--- zadanie dodatkowe: listing(func, path, 1000)"
  for f in cycle_w4 cycle; do   # każdy wariant w osobnym procesie
    python3 -c "import task2_monitor as t; print('$f', t.listing(t.$f, t.PATH, 1000))"
  done
} > wyniki/zadanie2.txt
python3 services.py > /dev/null 2>&1 &
SERVICES=$!; sleep 1
python3 task3_services.py > wyniki/zadanie3.txt
python3 -c "
import asyncio, task3_services as t
try: asyncio.run(t.fetch_limited('127.0.0.1', 8125))
except ValueError as e: print('fetch_limited na usłudze 2 MB: ValueError:', e)" >> wyniki/zadanie3.txt
python3 task4_failures.py > wyniki/zadanie4.txt
python3 -c "
import asyncio, time, task4_failures as f
a=[f'127.0.0.1:{p}' for p in range(8101,8121)]
for c in (None, 10, 5, 1):
    s=time.perf_counter(); r=asyncio.run(f.query(a, 1.0, concurrently=c))
    print(f'concurrently={c}: {time.perf_counter()-s:.2f} s, OK: {sum(x[1]==\"OK\" for x in r)}')" >> wyniki/zadanie4.txt
kill $SERVICES; wait $SERVICES 2>/dev/null
python3 -m unittest discover -s tests -v > wyniki/testy.txt 2>&1
echo "wyniki zapisane w wyniki/"; grep -E '^(Ran|OK|FAILED)' wyniki/testy.txt
