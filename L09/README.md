# L9 – funkcje, lambda, domknięcia, generatory, moduły, klasy, docstringi

Uruchamiasz z katalogu `L09`. Wyniki są w [`wyniki/`](wyniki/), całość odtwarza
`./uruchom_wszystko.sh`.

> Oryginalnego zestawu nie było, więc wszystkie moduły napisałem od zera razem z
> „gotowymi” częściami (`log.parse_line`, `log.load_all`, `report.main`,
> `prepare_big.py`, `measurement.py`). Dane `data/auth_l9.log` odtworzyłem
> ([`tools/generuj_dane.py`](tools/generuj_dane.py)) tak, że dają dokładnie liczby
> z instrukcji: 27 wpisów, 15 nieudanych z zewnątrz, wynik `related`, raport.
> Testy: [`tests/test_l09.py`](tests/test_l09.py) (19 testów OK) i
> `python3 -m doctest -v events.py` (8 przykładów OK).

| Zad. | Plik | Wynik |
|---|---|---|
| 1 | `analysis.py` | `CRITERIA` (lambdy), `filter_events`, `and_also`, `create_counter`, `create_total_counter` (`nonlocal`) ✔ |
| 2 | `log.py`, `analysis.py` | generatory `read`, `entries`, `entries_from`; `summarize` w jednym przebiegu ✔ |
| 3 | `analysis.py` | `address_index`, `last_items` (`deque(maxlen)`), `related` (stos), `layers` (kolejka FIFO) ✔ |
| 4 | `events.py` | hierarchia klas z polami tylko do odczytu, `create`, `from_file`, `__lt__` ✔ |
| 5 | `events.py` | docstringi modułu, klas, metod i funkcji, przykłady `>>>` w 5 miejscach ✔ |
| 6 | `report.py` | raport identyczny z oczekiwanym, `__all__` w modułach, `cat … \| python3 report.py -` ✔ |

**Pomiar (zad. 2)**, `big.log`: 300 000 wierszy, 27,6 MB:

| wariant | szczyt pamięci |
|---|---|
| lista (`load_all`) | 100,7 MB |
| generator (`entries`) | 0,14 MB |

Część zadania 6 robiona w parze wymaga drugiej osoby. W `review_sheet.txt` jest
samodzielne sprawdzenie dokumentacji przez `help()`.

## Odpowiedzi na pytania do przemyślenia

1. **Gdzie liczniki trzymają stan?** Każde wywołanie `create_counter` tworzy nowy słownik
   `counts`, a zwrócona funkcja trzyma go w domknięciu (`count_by.__closure__`). Dlatego drugi
   licznik zaczyna od 1. Słownik na poziomie modułu byłby jeden dla wszystkich liczników.
2. **Skąd pamięć generatora?** Na stan `summarize` (słownik kategorii, zbiór adresów), bufor
   odczytu pliku i obiekty jednego wiersza. W moich danych adresów jest 7, więc wyszło 0,14 MB.
   W oryginalnych danych z wieloma adresami zbiór adresów rośnie do kilku MB. Program zbierający
   wszystkie wpisy w słowniku według adresu znowu trzymałby cały plik w pamięci, a generator
   nic by nie dał. Lista zajmuje ponad 3× więcej niż plik, bo każdy wpis to krotka i 4 obiekty
   `str`, każdy z narzutem kilkudziesięciu bajtów. Gdyby `summarize` przeszło generator dwiema
   pętlami, druga pętla dostałaby pusty generator i adresów byłoby 0.
3. **Przerwana pętla po 10 wpisach.** Plik zostaje otwarty, dopóki generator żyje. Zamknie go
   dopiero `close()` generatora albo jego usunięcie przez odśmiecanie (`GeneratorExit` wykonuje
   wtedy `__exit__` bloku `with`). W długo działającym programie trzeba więc zamykać generator
   jawnie (`contextlib.closing`) albo dochodzić do jego końca.
4. **Czy `@property` chroni przed `e._timestamp = …`?** Nie. Chroni przed przypadkową pomyłką,
   a nie przed celową zmianą. Podkreślenie to tylko umowa „nie dotykaj”.
5. **Co trzeba wiedzieć, żeby utworzyć zdarzenie?** Kolejność argumentów `(timestamp, address, user)`
   i format czasu. Dlatego docstringi `__init__` wymieniają każdy argument z przykładem wartości,
   a moduł ma przykład `create(...)`.

**Zad. 3.** Adres 203.0.113.77 dzieli konto `admin` z 10.0.0.55 w sieci szkoły. Atakujący spoza
szkoły zalogował się na to samo konto, którego używa ktoś z wewnątrz, więc analizując incydent
trzeba sprawdzić, co robiono z konta `admin` po 12:01:02, i zmienić hasło.
