# L8 – warunki, match/case, De Morgan, drzewo katalogów, wyszukiwanie i sortowanie

Uruchamiasz z katalogu `L08`. Wyniki są w [`wyniki/`](wyniki/), całość odtwarza
`./uruchom_wszystko.sh`.

> Oryginalnych plików (szkielety, `check.py`, `prepare_tree.py`, `data/`) nie było.
> Dane odtworzyłem w [`tools/generuj_dane.py`](tools/generuj_dane.py), a `prepare_tree.py`
> napisałem sam. Gotowe części z instrukcji (`classify_w2`, reguły pierwotne,
> funkcje `main`) też są moją rekonstrukcją. Dane dobrałem tak, żeby wyniki
> liczbowe z instrukcji się zgadzały: 4 pliki zapisywalne dla wszystkich,
> 12 i 14 porównań binarnie, 22 przesunięcia. Sprawdzarkę zastępują
> [`tests/test_l08.py`](tests/test_l08.py): 20 testów, wszystkie przechodzą. Testy
> sprawdzają też budowę kodu, czyli `match`, rekurencję, brak `sorted` oraz
> `not` tylko przed nazwą zmiennej.

| Zad. | Plik | Wynik |
|---|---|---|
| 1 | `task1_chain.py` | `classify` z poprawną kolejnością gałęzi + „rozlaczenie przed logowaniem” ✔ |
| 2 | `task2_patterns.py` | `parse_line` na `match/case` ze strażnikiem portu, `count_items`, `diffs` (3 różnice) ✔ |
| 3 | `task3_conditions.py` | 5 reguł uproszczonych, `warning` z wyłączonym czynnikiem ✔ |
| 4 | `task4_equivalence.py` | `diffs`, `description`, odczyt liczby argumentów przez `inspect` ✔ |
| 5 | `task5_tree.py`, `prepare_tree.py` | 4 pliki, pierwszy `646 tree/documents/.grades_export.csv`; `search_with_stack` działa na drzewie o 1100 poziomach; `open_dirs` ✔ |
| 6 | `task6_search.py` | liniowo 10000/10000, binarnie 12/14 porównań, `add` bez `sort` i `bisect` ✔ |
| 7 | `task7_sorting.py` | 22 przesunięcia, `merge_sort` stabilny (38 porównań) ✔ |

## Odpowiedzi na pytania do przemyślenia

1. **Kolejność gałęzi.** Łańcuch `if/elif` szuka fraz, a fraza „Failed password” jest też
   częścią „Failed password for invalid user”, więc ogólna gałąź postawiona wyżej
   „zjada” szczegółową. Wzorce `match` opisują całą budowę listy słów. Wzorzec
   `[…, "for", user, "from", …]` nie pasuje do `[…, "for", "invalid", "user", …]`,
   bo na pozycji `from` stoi `user`. Wzorce się wykluczają, więc kolejność nie gra roli.
2. **Wiersz CRON (wiersz 8).** W `classify_w2` zadziałała pierwsza gałąź („Failed password”),
   bo polecenie crona zawiera tę frazę w `grep`. Raport generowany codziennie liczy
   więc o jedno nieudane logowanie za dużo za każde uruchomienie zadania. Podobnie
   wliczane są wiersze urwane i z portem `33x12`. To cichy błąd, przez który
   statystyki ataków stają się niewiarygodne.
3. **Uproszczenie kolegi** `not logged_in and not owner` zgadza się z oryginałem tylko
   dla (True, True) i (False, False), czyli dla właściciela i obcego, a tylko na nich
   kolega testował. Wpuszcza zalogowanego nie-właściciela (True, False) i niezalogowanego,
   który podaje się za właściciela (False, True). Dopiero test wszystkich 2ⁿ kombinacji
   to pokazuje.
4. **`ls -lR` a program.** W `ls -lR` widać 3 takie pliki, a program znajduje 4, bo `ls`
   bez `-a` nie pokazuje plików ukrytych (`.grades_export.csv`). Dowiązania mają zawsze
   `lrwxrwxrwx`, więc „na oko” łatwo je wliczyć. Program, który podąża za `public/up -> ..`,
   wpada w pętlę: albo kończy się `RecursionError`/`ELOOP`, albo w nieskończoność zgłasza
   te same pliki pod coraz dłuższymi ścieżkami.
5. **Milion adresów.** Wyszukiwanie binarne potrzebuje najwyżej ⌈log₂(1 000 001)⌉ = 20 porównań,
   a liniowe nawet 1 000 000. Adres dopisany na końcu psuje porządek i wyszukiwanie binarne
   zaczyna się mylić bez ostrzeżenia. Nowe adresy trzeba wstawiać w miejsce znalezione
   binarnie (`add`).

**Zad. 7.** Sortowanie wierszy jako tekstu stawia „Oct” przed „Sep” (litera O < S) i wpisy z
1 października trafiają przed 30 września. Na osi czasu widać, że 203.0.113.77 między
00:01:15 a 00:02:02 jednocześnie zgadywał hasło do panelu WWW (POST /panel/login 401),
pobrał `config.bak` (200) i zaraz potem zalogował się przez SSH na `admin`. W dwóch osobnych
plikach te zdarzenia wyglądają na niezależne.
