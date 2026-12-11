#!/usr/bin/env bash
# Uruchamia wszystkie programy L7 i zapisuje wyniki w katalogu wyniki/.
cd "$(dirname "$0")"
mkdir -p wyniki
rm -rf .venv .venv2
bash ./zadanie1_polecenia.sh > wyniki/zadanie1.txt 2>&1
rm -rf .venv .venv2
printf '22\n 80 \n8080\nabc\n70000\n0\n²\n١٢\n4_43\n-22\n+22\n' > /tmp/porty_$$.txt
{ echo "\$ python3 task2_port.py < porty.txt   (dane bez pustego wiersza na końcu)";
  cat /tmp/porty_$$.txt | sed 's/^/> /'; echo "--- wynik:"; python3 task2_port.py < /tmp/porty_$$.txt; } > wyniki/zadanie2.txt
rm -f /tmp/porty_$$.txt
python3 task3_parse.py data/auth_l7.log > wyniki/zadanie3.txt
python3 task4_report.py data/auth_l7.log > wyniki/zadanie4.txt
python3 -c "
import task5_permissions as p, task6_mask as m
for x in ['755','640','421']: print('to_symbolic', x, '->', p.to_symbolic(x))
for x in ['rwxr-xr-x','rw-r-----']: print('to_octal', x, '->', p.to_octal(x))
for x in ['4755','2750','1777','4644']: print('to_symbolic_special', x, '->', p.to_symbolic_special(x))
for x in ['799','75','7555','abc','wrxr-xr-x','RWXR-XR-X','٧٥٥']:
    try: p.to_symbolic(x) if x[0] not in 'wR' else p.to_octal(x)
    except ValueError as e: print('ValueError:', e)
" > wyniki/zadanie5.txt
python3 -c "
import task6_mask as m
print(m.to_binary('255.255.255.192'))
for x in ['255.255.255.0','255.255.255.192','0.0.0.0']: print('prefix_length', x, '->', m.prefix_length(x))
print('mask_from_prefix 26 ->', m.mask_from_prefix(26))
for x in ['255.255.256.0','255.255.255','a.b.c.d','255.0.255.0']:
    try: m.prefix_length(x)
    except ValueError as e: print('ValueError:', e)
" > wyniki/zadanie6.txt
{ echo "\$ python3 task7_hash.py data/SHA256SUMS"; python3 task7_hash.py data/SHA256SUMS;
  echo; echo "\$ sha256sum -c data/SHA256SUMS   (porównanie z narzędziem systemowym)";
  sha256sum -c data/SHA256SUMS 2>&1;
  echo; echo "\$ python3 task7_hash.py data/SHA256SUMS_binary   (zadanie dodatkowe)";
  python3 task7_hash.py data/SHA256SUMS_binary; } > wyniki/zadanie7.txt
python3 -m unittest discover -s tests -v > wyniki/testy.txt 2>&1
echo "wyniki zapisane w wyniki/"; tail -3 wyniki/testy.txt
