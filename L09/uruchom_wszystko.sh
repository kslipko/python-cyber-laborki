#!/usr/bin/env bash
# Uruchamia programy L9 i zapisuje wyniki w katalogu wyniki/.
cd "$(dirname "$0")"
mkdir -p wyniki
python3 - > wyniki/zadanie1-3.txt <<'PY'
import log, analysis
entries = log.load_all("data/auth_l9.log")
print(">>> len(entries)"); print(len(entries))
cond = analysis.and_also(analysis.CRITERIA["failed"], analysis.CRITERIA["external"])
print(">>> len(filter_events(entries, and_also(failed, external)))")
print(len(analysis.filter_events(entries, cond)))
a, b = analysis.create_counter(), analysis.create_counter()
print(">>> dwa liczniki:", [a("x"), a("x"), a("x")], [b("x")])
print(">>> summarize(log.entries(...))"); print(analysis.summarize(log.entries("data/auth_l9.log")))
print(">>> related(entries, '203.0.113.77')"); print(analysis.related(entries, "203.0.113.77"))
print(">>> related(entries, '198.51.100.23')"); print(analysis.related(entries, "198.51.100.23"))
print(">>> last_items(log.entries(...), 2)")
for e in analysis.last_items(log.entries("data/auth_l9.log"), 2): print(e)
print(">>> layers(entries, '198.51.100.23')"); print(analysis.layers(entries, "198.51.100.23"))
PY
{ python3 prepare_big.py; python3 measurement.py big.log; } > wyniki/zadanie2_pomiar.txt
rm -f big.log
python3 -c "import events; help(events.Event)" > wyniki/zadanie5_help_Event.txt
python3 -m doctest -v events.py > wyniki/zadanie5_doctest.txt 2>&1
{ echo "\$ python3 report.py data/auth_l9.log"; python3 report.py data/auth_l9.log;
  echo; echo "\$ cat data/auth_l9.log | python3 report.py -"; cat data/auth_l9.log | python3 report.py -; } > wyniki/zadanie6_raport.txt
python3 -m unittest discover -s tests -v > wyniki/testy.txt 2>&1
echo "wyniki zapisane w wyniki/"; grep -E '^(Ran|OK|FAILED)' wyniki/testy.txt; tail -2 wyniki/zadanie5_doctest.txt
