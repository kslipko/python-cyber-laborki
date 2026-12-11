# L7 – pierwsze programy, venv, wejście/wyjście, ciągi znaków, konwersje

Wszystkie programy uruchamiasz z katalogu `L07`. Wyniki są w [`wyniki/`](wyniki/),
a całość odtwarza `./uruchom_wszystko.sh`.

> Oryginalnego katalogu `A3.4_L7` (szkielety, `check.py`, `data/`) nie było.
> Dane w `data/` odtworzyłem skryptem [`tools/generuj_dane.py`](tools/generuj_dane.py)
> tak, żeby dawały wyniki z instrukcji. Sprawdzarkę zastępują testy w
> [`tests/test_l07.py`](tests/test_l07.py) (21 testów, wszystkie przechodzą).
> Pakiet `packages/tabulate-0.10.0-py3-none-any.whl` pobrałem z PyPI. Jego skrót
> SHA-256 zgadza się z wpisem z instrukcji.

| Zad. | Plik | Wynik |
|---|---|---|
| 1 | `zadanie1_polecenia.sh`, `task1_table.py`, `requirements.txt` | w `.venv` tabela, poza nim `ModuleNotFoundError`; `.venv2` odtworzone z `requirements.txt` ✔ |
| 2 | `task2_port.py` | wszystkie przypadki z tabeli i dodatkowe (`²`, `١٢`, `4_43`, `-22`, `+22`, koniec danych bez pustego wiersza) ✔ |
| 3 | `task3_parse.py` | 37 wpisów, `None` dla wierszy 9, 22, 31 ✔ |
| 4 | `task4_report.py` | raport identyczny z oczekiwanym z instrukcji, pusty plik daje 5 wierszy ✔ |
| 4b | `task4b_refactor.py` | `user_and_address` zamiast `f`, urwany wiersz daje `""` ✔ (oryginalnej `f` nie było, odtworzyłem ją w komentarzu) |
| 5 | `task5_permissions.py` | `to_symbolic`, `to_octal`, `to_symbolic_special` ✔ |
| 6 | `task6_mask.py` | `to_binary`, `prefix_length`, `mask_from_prefix` ✔ |
| 7 | `task7_hash.py` | werdykty jak w instrukcji, zgodne z `sha256sum -c` ✔ |

## Odpowiedzi na pytania do przemyślenia

1. **Gdzie leży pakiet?** W `.venv/lib/python3.X/site-packages/tabulate/`. Interpreter
   systemowy ma inną ścieżkę `sys.path` i do tego katalogu nie zagląda. Aktywacja
   środowiska tylko ustawia `PATH` tak, żeby `python3` wskazywał na `.venv/bin/python3`.
2. **`"²".isdigit()` daje True, a `int("²")` rzuca błąd.** `isdigit()` przepuszcza
   znaki Unicode z właściwością „digit” (indeksy górne), a `int()` przyjmuje
   cyfry dziesiętne dowolnego alfabetu (`int("١٢") == 12`) oraz podkreślenia
   (`int("4_43") == 443`) i znaki `+`/`-`. Dane od użytkownika trzeba więc
   sprawdzać wprost, białą listą znaków `0-9`, a nie metodami, które „mniej więcej” pasują.
3. **Numery odrzuconych wierszy.** Raport, który po cichu pomija wiersze, sugeruje,
   że przeczytał wszystko. Uszkodzony wiersz może być śladem manipulacji dziennikiem
   albo błędu parsera, więc analityk musi wiedzieć, które wiersze sprawdzić ręcznie.
4. **Ósemkowo i szesnastkowo.** Jedna cyfra ósemkowa to dokładnie 3 bity, czyli jedna
   trójka `rwx`. Jedna cyfra szesnastkowa to 4 bity, więc bajt to dwie cyfry.
   Wielkość liter w zapisie szesnastkowym nie zmienia wartości, dlatego skrót
   `108422FA…` jest równy `108422fa…` i program porównuje skróty po `lower()`.
5. **Co potwierdza zgodny skrót z PyPI?** Że plik jest bit w bit tym, który PyPI
   opublikowało (nie uszkodził się, nikt go nie podmienił po drodze). Nie potwierdza,
   że paczka jest bezpieczna ani że opublikował ją uczciwy autor. Jeśli przejęte
   jest konto autora albo sam PyPI, skrót też będzie „zgodny”.

**Niepokojące udane logowania (zad. 4):** `admin z 203.0.113.77` o 01:20 w nocy,
spoza sieci szkoły, po serii nieudanych prób z tego samego adresu (to wygląda na
udany atak słownikowy). Program wskazałby je sam, gdyby łączył adres spoza `10.0.0.0/8`,
nietypową porę i wcześniejsze nieudane próby z tego adresu.
