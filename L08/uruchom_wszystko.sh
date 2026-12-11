#!/usr/bin/env bash
# Uruchamia programy L8 i zapisuje wyniki w katalogu wyniki/.
cd "$(dirname "$0")"
mkdir -p wyniki
python3 task1_chain.py data/auth_l8.log > wyniki/zadanie1.txt
python3 task2_patterns.py data/auth_l8.log > wyniki/zadanie2.txt
python3 -c "
import task3_conditions as r, inspect
for n in ('deny','allow','block','alert','warning'):
    print(inspect.getsource(getattr(r,n)).strip()); print(inspect.getsource(getattr(r,'simple_'+n)).strip()); print()
" > wyniki/zadanie3.txt
python3 task4_equivalence.py > wyniki/zadanie4.txt
{ python3 prepare_tree.py; echo "\$ ls -lR tree"; ls -lR tree | sed -E 's/ [a-z0-9_]+ [a-z0-9_]+ +[0-9]+ [A-Z][a-z]+ +[0-9]+ [0-9:]+ / /';
  echo; echo "pliki '-' z 'w' na przedostatniej pozycji w ls -lR:"; ls -lR tree | grep -c '^-.......w.';
  echo; echo "\$ python3 task5_tree.py tree"; python3 task5_tree.py tree; } > wyniki/zadanie5.txt
{ python3 task6_search.py data/blocklist.txt; echo;
  echo "\$ python3 task6_search.py data/blocklist.txt 10.0.0.1 192.0.2.1";
  python3 task6_search.py data/blocklist.txt 10.0.0.1 192.0.2.1; } > wyniki/zadanie6.txt
{ python3 task7_sorting.py data/two_servers.log; echo;
  python3 -c "
import task7_sorting as t
rows=open('data/two_servers.log').read().splitlines()
print('merge_sort - porównań:', t.merge_sort(rows, t.time_key)[1])
print('sortowanie jako tekst (błędne) zaczyna się od:', sorted(rows)[0][:15])"; } > wyniki/zadanie7.txt
python3 -m unittest discover -s tests -v > wyniki/testy.txt 2>&1
for f in task1_chain task2_patterns task4_equivalence task7_sorting; do python3 -m doctest $f.py && echo "doctest $f: OK"; done >> wyniki/testy.txt
echo "wyniki zapisane w wyniki/"; grep -E '^(Ran|OK|FAILED)' wyniki/testy.txt
