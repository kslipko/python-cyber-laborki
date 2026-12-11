#!/usr/bin/env bash
# Uruchamia wszystkie laboratoria po kolei i odświeża katalogi wyniki/.
# L12 potrzebuje pandas/matplotlib/requests: python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cd "$(dirname "$0")"
for lab in L07 L08 L09 L10 L12; do
  echo "=== $lab"; "./$lab/uruchom_wszystko.sh"
done
# ścieżki z katalogu domowego w wynikach zamieniamy na ~/solutions
grep -rlF "$PWD" L*/wyniki | xargs -r sed -i "s#$PWD#~/solutions#g"
echo "L11: historia git w L11/historia_git, wyniki kroków w L11/wyniki (bez ponownego uruchamiania)"
