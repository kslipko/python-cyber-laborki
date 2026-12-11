#!/usr/bin/env bash
# Zadanie 1 - środowisko wirtualne i pakiet bez internetu (polecenia z W1/D1b).
# Uruchamiaj z katalogu L07, w którym jest katalog packages/ z plikiem .whl.
run() { echo "\$ $*"; "$@"; echo; }

run python3 -m venv .venv
echo "\$ source .venv/bin/activate"; source .venv/bin/activate
run pip install --no-index --find-links packages tabulate
echo "\$ pip freeze > requirements.txt"; pip freeze > requirements.txt
run cat requirements.txt
run python3 task1_table.py                      # w środowisku: tabela
run python3 -c "import tabulate; print(tabulate.__file__)"   # gdzie leży pakiet
echo "\$ deactivate"; deactivate
run python3 task1_table.py                      # poza środowiskiem: błąd

# Zadanie dodatkowe: odtworzenie środowiska z requirements.txt
run python3 -m venv .venv2
run .venv2/bin/pip install --no-index --find-links packages -r requirements.txt
run .venv2/bin/python task1_table.py
