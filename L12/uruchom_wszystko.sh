#!/usr/bin/env bash
# Uruchamia programy L12 i zapisuje wyniki w katalogu wyniki/.
# Potrzebne: pandas, matplotlib, requests (opcjonalnie scapy) - zob. requirements.txt.
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
[ -x ../.venv/bin/python ] && [ -z "$PYTHON" ] && PY="$(cd .. && pwd)/.venv/bin/python"
mkdir -p wyniki
$PY prepare.py > /dev/null
$PY task1_load.py > wyniki/zadanie1.txt
$PY task2_correlation.py > wyniki/zadanie2.txt
{ for t in 5 6 7 8 9 10; do echo "próg $t:" $($PY -c "
import task1_load as a, task2_correlation as b
print(list(b.series(a.load_auth('data/auth.log', 2026), threshold=$t)['address']))"); done; } >> wyniki/zadanie2.txt
$PY task3_scanning.py > wyniki/zadanie3.txt
$PY task4_charts.py > wyniki/zadanie4.txt 2>&1
$PY -m http.server 8080 --bind 127.0.0.1 --directory data/www > /dev/null 2>&1 &
HTTP=$!
$PY reputation.py > /dev/null 2>&1 &
REP=$!
sleep 1.5
A34_API_KEY=lab12-demo-klucz $PY task5_network.py > wyniki/zadanie5.txt 2>&1
$PY -c "
import sys; sys.modules['scapy'] = sys.modules['scapy.all'] = None
import task5_network as t
print('bez scapy:', t.pcap_responses('data/capture.pcap', '203.0.113.77'), 'czytnik:', t.pcap_responses.reader)" >> wyniki/zadanie5.txt
kill $HTTP $REP; wait $HTTP $REP 2>/dev/null
{ $PY task6_audit.py; echo; echo "\$ python3 task6_audit.py fix"; $PY task6_audit.py fix; } > wyniki/zadanie6.txt
$PY prepare.py > /dev/null                         # odtworzenie stanu przed fix
$PY task7_report.py > wyniki/zadanie7.txt
rm -rf wyniki/raport && cp -r reports wyniki/raport
$PY -m unittest discover -s tests -v > wyniki/testy.txt 2>&1
$PY prepare.py > /dev/null
echo "wyniki zapisane w wyniki/"; grep -E '^(Ran|OK|FAILED)' wyniki/testy.txt
