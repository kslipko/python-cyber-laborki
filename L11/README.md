# L11 – przegląd bezpieczeństwa, test przed poprawką, bandit, testy od AI, Git

> Oryginalnego katalogu `A3.4_L11` nie było, w tym „kodu kolegi” `reports.py`,
> `test_from_ai.py` i `data/`. Napisałem je według instrukcji, z tymi samymi
> czterema podatnościami. Bandit na mojej wersji `data/reports_for_review.py`
> zgłasza dokładnie te same 6 problemów co w instrukcji (B403, B105, B307, B311,
> B301, B310), tylko numery wierszy są trochę inne. Token w kodzie
> (`a34-szkola-DEMO-…`) jest zmyślony i do niczego nie służy.

Struktura:

- [`projekt/`](projekt/) – końcowy stan repozytorium (poprawiony `reports.py`, testy, karta `card_L11.txt`,
  `.gitignore`, `README.md`). Uruchamiasz z katalogu `projekt/`: `python3 -m unittest -v`.
- [`historia_git/`](historia_git/) – pełna historia pracy: `A3.4_L11.bundle` (odtworzysz ją poleceniem
  `git clone A3.4_L11.bundle A3.4_L11`), `git_log_oneline.txt`, `git_log_stat.txt`.
- [`wyniki/`](wyniki/) – zapis każdego kroku: testy czerwone i zielone, bandit przed i po, pip-audit,
  `test_from_ai.py`, symulacja sprawdzarki z mutacjami.

Historia (12 commitów, każdy krok: test czerwony → poprawka → zielony):

```
d60e9b2 .gitignore i README
6132ed4 testy events według dokumentacji, ocena testów AI (karta E, F, G)
d93674c poprawka: JSON zamiast eval i pickle, nosec z uzasadnieniem, usunięty PyYAML (zielony)
7231956 test: ustawienia i pamięć nie wykonują kodu (czerwony)
a0be0b7 poprawka: próg alarmu 1–1000, błąd zamiast śladu wywołania (zielony)
639b394 test: zakres progu alarmu (czerwony)
1a010a2 poprawka: token z A34_TOKEN zamiast w kodzie (zielony)
5f3bff3 test: token ze zmiennej środowiskowej (czerwony)
504da8f poprawka: report_path nie wychodzi poza katalog raportów (zielony)
8f7ee2e test: przejście ścieżki (czerwony)
a225884 karta: przegląd ręczny
c23399f stan przekazany do przeglądu
```

| Zad. | Wynik |
|---|---|
| 1 | karta A–D: eval (w. 28) i pickle (w. 10/81/89), token (w. 20), próg bez zakresu (w. 44), `os.path.join` bez kontroli (w. 39) ✔ |
| 2 | `report_path` (resolve + `is_relative_to`, ścieżki bezwzględne, dowiązania), `headers` z `A34_TOKEN`, `alarm_threshold` 1–1000; komunikaty błędów jak w instrukcji ✔ |
| 3 | JSON zamiast `eval`/`pickle`; bandit po poprawkach: *No issues identified* (3 × `nosec` z numerem i uzasadnieniem); pip-audit: PyYAML 5.3.1 (PYSEC-2021-142) usunięty, bo program go nie używa ✔ |
| 4 | ocena 8 testów AI (sekcja F); `test_events.py` wykrywa 6/6 wprowadzonych błędów, testy AI 4/5 ✔ |
| 5 | sekcja G, `.gitignore`, `README.md`, `git status` czysty ✔ |

## Odpowiedzi na pytania do przemyślenia

1. **Czego bandit nie zgłosił?** Braku walidacji progu i przejścia ścieżki. To błędy logiki:
   wywołania `int()` i `os.path.join()` same w sobie są bezpieczne, a niebezpieczne jest dopiero
   to, skąd pochodzą argumenty. Bandit szuka wzorców w kodzie, a nie przepływu danych.
2. **Po co test ma najpierw zawieść?** Czerwony test dowodzi, że naprawdę wykrywa podatność.
   Test, który przechodzi od początku, mógłby niczego nie sprawdzać. Po poprawce ten sam test
   pilnuje, żeby błąd nie wrócił (regresja).
3. **Token w historii.** `git log -S a34-szkola` pokazuje commit, który token wprowadził
   (`c23399f`), i commit, który go usunął. Usunięcie z kodu nie wymazuje go z historii, więc
   token trzeba uznać za ujawniony i **unieważnić na serwerze** (wygenerować nowy).
   Przepisanie historii (`git filter-repo`) nie pomoże, jeśli ktoś już ma kopię.
4. **Najbardziej mylący test AI:** `test_invalid_user_weight`. Wygląda konkretnie i
   wiarygodnie (porównuje liczbę), ale oczekuje wagi 4, której nie ma ani w dokumentacji,
   ani w kodzie. Rozpoznałem to, porównując z docstringiem modułu. Kusiłoby „poprawić” kod
   pod test, a to wprowadziłoby błąd.
5. **Jedna metoda dla szkolnego skryptu:** przegląd ręczny wsparty testami, bo tylko on łapie
   błędy logiki (ścieżki, zakresy). Wtedy łatwo przeoczyć mniej oczywiste konstrukcje, które
   bandit wyłapuje mechanicznie w kilka sekund, dlatego najlepiej uruchamiać bandit dodatkowo,
   na przykład w CI.

Uwaga: commity w historii mają autora `Kacper <kacper@localhost>`, bo na komputerze nie było
skonfigurowanego `git config user.email`.
