# L10 – pliki i kodowanie, wyciek deskryptorów, asyncio i awarie usług

Uruchamiasz z katalogu `L10`, jako zwykły użytkownik (nie root). Najpierw
`python3 prepare.py`. Wyniki są w [`wyniki/`](wyniki/), całość odtwarza
`./uruchom_wszystko.sh`, który sam uruchamia i zatrzymuje `services.py`.

> Oryginalnych plików (`prepare.py`, `services.py`, gotowe funkcje, `data/`) nie było.
> Napisałem je według instrukcji: `open_files`, `process_data`, `cycle_w4`,
> `http_request`, `http_response`, `load_addresses`, `comparison` i funkcje `main`.
> Wszystkie wyniki z instrukcji wyszły co do znaku, łącznie z awarią
> `Too many open files` po minucie 1000 i czasami 4,03 s / 0,21 s / 1,00 s.
> Testy: [`tests/test_l10.py`](tests/test_l10.py) (11 testów OK, same uruchamiają usługi).

| Zad. | Plik | Wynik |
|---|---|---|
| 1 | `task1_files.py` | `read_back`, `file_encoding`, `append`, `save_new` (tryb `x`), `reencode` ✔ |
| 2 | `task2_monitor.py` | `cycle` bez wycieku: stałe 4 deskryptory przez 10080 minut, 1,7 MB; `listing` ✔ |
| 3 | `task3_services.py`, `services.py` | po kolei 4,03 s, równolegle 0,21 s; `fetch_limited` przerywa przy 2 MB ✔ |
| 4 | `task4_failures.py` | 24 usługi w 1,00 s, cztery stany awarii; `concurrently` przez `Semaphore` ✔ |

**Pomiar wycieku (zad. 2):**

| wariant | deskryptory po 1000 min | pamięć raportu po tygodniu |
|---|---|---|
| `cycle_w4` (W4) | 1004, potem awaria | 128 MB po 1000 min |
| tylko `with`, w raporcie wyjątek | 4 | 24,6 MB |
| `with` + `str(e)` | 4 | 1,7 MB |

## Odpowiedzi na pytania do przemyślenia

**Dwie linie, które razem powodują wyciek w `cycle_w4`:** `file.close()` stoi w `try`
za `process_data(file)`, więc przy wyjątku się nie wykonuje, a `report.append((minute, e))`
zapisuje obiekt wyjątku. Wyjątek ma `__traceback__`, ślad trzyma ramkę `cycle_w4`, a ramka
trzyma zmienną `file`. Plik nie może zostać odśmiecony, więc deskryptor zostaje otwarty.
Bez którejkolwiek z tych dwóch linii wycieku nie ma.

1. **Dlaczego komunikat nie wskazał przyczyny?** `OSError: Too many open files` pada w `open()`
   w minucie 1021, czyli tam, gdzie zabrakło zasobu, a nie tam, gdzie go zgubiono.
   Przyczyna, czyli zapisany wyjątek, siedzi w zupełnie innej linii.
2. **Pamięć raportu z wyjątkami.** Każdy wyjątek trzyma ślad, ramki z ich zmiennymi lokalnymi,
   obiekt pliku z buforem i wiersz danych. Po pierwszej zmianie pliki są już zamknięte,
   ale ramki nadal żyją, stąd 24,6 MB zamiast 1,7 MB.
3. **Liczba deskryptorów a śledzenie każdego pliku.** Sama liczba nie wykryje programu, który
   zamyka jeden plik i otwiera inny (liczba stała, a zamknięty nie ten), ani pliku zamykanego
   dopiero przez odśmiecacz. Bez `with`, ale z `str(e)` w raporcie, pliki zamyka CPython
   (licznik referencji przy wyjściu z funkcji), a nie program. W PyPy byłby wyciek.
4. **Bez limitu czasu** `asyncio.gather` czekałby na usługę 8121 w nieskończoność i cały
   przegląd by się zawiesił, a wyniki 20 poprawnych usług nigdy by się nie pokazały.
   Gdyby `except OSError` stał przed `except TimeoutError`, zawieszona usługa dostałaby
   stan „niedostępna”, bo `issubclass(TimeoutError, OSError)` daje `True`.
5. **Usługa bez ograniczeń** może wysłać nieskończenie długą odpowiedź i wyczerpać pamięć
   programu. `fetch_limited` czyta po 4 KiB i przerywa po przekroczeniu limitu.
   `concurrently` chroni odpytywane usługi (i własną sieć) przed nagłym zalewem połączeń.

**Zad. 3.** Wariant równoległy trwa tyle, co najwolniejsza odpowiedź, bo program czeka na
sieć, a nie liczy. Przy pracy obliczeniowej (CPU) asyncio by nie pomogło. To, że
198.51.100.40 nie jest na żadnej liście, nie znaczy, że jest bezpieczny. Listy są
niepełne i spóźnione, a ten adres w dzienniku próbował logować się na `root`.
