# Python dla cyberbezpieczeństwa – rozwiązania laboratoriów L7–L12

Rozwiązania wszystkich zadań (podstawowych i dodatkowych) z instrukcji
laboratoryjnych A3.4 L7–L12. Każde laboratorium ma osobny katalog z kodem,
danymi, testami, wynikami uruchomienia (`wyniki/`) i własnym README z
odpowiedziami na pytania „do przemyślenia”.

| Lab | Temat | Testy | Najważniejszy wynik |
|---|---|---|---|
| [L07](L07/) | venv i pakiety, wejście/wyjście, ciągi znaków, konwersje | 21 ✔ | raport z dziennika identyczny z oczekiwanym; skrót pakietu zgodny z PyPI |
| [L08](L08/) | if/elif, match/case, De Morgan, drzewo katalogów, wyszukiwanie, sortowanie | 20 ✔ | 4 pliki zapisywalne dla wszystkich (ls pokazuje 3), binarnie 12/14 porównań, 22 przesunięcia |
| [L09](L09/) | lambda, domknięcia, generatory, moduły, klasy, docstringi | 19 ✔ + doctest | lista 100,7 MB vs generator 0,14 MB; raport z modułów |
| [L10](L10/) | pliki i kodowanie, wyciek deskryptorów, asyncio | 11 ✔ | awaria po 1000 min i naprawa (stałe 4 deskryptory); 20 usług w 0,21 s zamiast 4,03 s |
| [L11](L11/) | przegląd bezpieczeństwa, TDD, bandit, pip-audit, testy od AI, git | 24 ✔ | 4 podatności poprawione test→poprawka w 12 commitach; bandit: *No issues* |
| [L12](L12/) | analiza incydentu: pandas, korelacja, skany, wykresy, sieć, audyt, raport | 23 ✔ | **włamanie 203.0.113.77 na konto backup 2026-11-12 02:47:44** po skanie 150 portów |

Jak przenieść rozwiązania na maszynę wirtualną: [CO_WGRAC_NA_MASZYNE.md](CO_WGRAC_NA_MASZYNE.md).

## Ważne: dane i „gotowe części” są odtworzone

W folderze z zadaniami były tylko instrukcje `.docx`. Katalogów z maszyny
wirtualnej (szkielety `taskN_*.py`, sprawdzarka `check.py`, `data/`,
programy pomocnicze) nie było. Dlatego:

- **dane** (dzienniki, listy, pliki pcap itd.) wygenerowałem skryptami `tools/generuj_dane.py`,
  dobierając je tak, żeby dawały wyniki podane w instrukcjach. W L7–L11 wyniki zgadzają się
  co do znaku, a w L12 zgadzają się kluczowe liczby analizy (ogólna liczba wierszy jest inna),
- **gotowe części** z instrukcji (np. `classify_w2`, `cycle_w4`, `services.py`, „kod kolegi”
  `reports.py`, `test_from_ai.py`, `reputation.py`, funkcje `main`) napisałem według opisu,
- **sprawdzarkę** zastępują testy `unittest` w `L*/tests/` (w L11 testy są częścią zadania),
  łącznie z testami budowy kodu (match, rekurencja, brak `sorted`, lambdy, generatory).

Nazwy funkcji i argumentów są takie jak w instrukcjach, więc rozwiązania można
przenieść do oryginalnych szkieletów i sprawdzić prawdziwym `check.py`.

## Uruchomienie

Python 3.12+ (testowane na 3.14). L7–L11 potrzebują tylko biblioteki standardowej.
L12 i narzędzia z L11 potrzebują pakietów:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
```

Wszystko naraz (odświeża katalogi `wyniki/`):

```bash
./uruchom_wszystko.sh
```

Pojedyncze laboratorium: `L08/uruchom_wszystko.sh`, a same testy:
`cd L08 && python3 -m unittest discover -s tests -v`.

Zadania z usługami sieciowymi (L10 zad. 3–4, L12 zad. 5) łączą się wyłącznie
z usługami uruchomionymi lokalnie na `127.0.0.1`. Skrypty same je startują i zatrzymują.

## Zastrzeżenia

- L9 zad. 6 (przegląd dokumentacji w parze) wymaga drugiej osoby. W `L09/review_sheet.txt`
  jest tylko samodzielne sprawdzenie przez `help()`.
- L11: sekcję „przegląd narzędziem AI” wypełniłem z zaznaczeniem, że całe rozwiązanie
  powstało z pomocą asystenta AI, więc porównanie „ręcznie / AI” nie jest niezależne.
- Wszystkie dane są syntetyczne, a adresy pochodzą z zakresów dokumentacyjnych
  (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24) i sieci prywatnych. Token w `L11` jest zmyślony.
