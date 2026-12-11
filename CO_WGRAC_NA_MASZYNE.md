# Co wgrać do katalogów A3.4_Lx na maszynie wirtualnej

Na maszynie wirtualnej katalogi `~/A3.4_L7` … `~/A3.4_L12` mają już własne `data/`,
`check.py` i programy pomocnicze. **Nie nadpisuj ich** plikami z tego repo, bo
tutejsze dane są odtworzone. Kopiujesz tylko pliki, w których uzupełniasz funkcje.
Jeśli w szkielecie są gotowe części (np. `main`, `classify_w2`), zostaw wersję
z maszyny i przenieś tylko treść funkcji, które miały `raise NotImplementedError`.

| Lab | Pliki do skopiowania (Twoja praca) | Dodatkowo do zrobienia na maszynie | Nie kopiuj (odtworzone) |
|---|---|---|---|
| L7 | `task2_port.py`, `task3_parse.py`, `task4_report.py`, `task4b_refactor.py`, `task5_permissions.py`, `task6_mask.py`, `task7_hash.py` | zad. 1: wpisz polecenia z `zadanie1_polecenia.sh` (powstaną `.venv`, `requirements.txt`, `.venv2`) | `data/`, `packages/`, `task1_table.py`, `tools/`, `tests/` |
| L8 | `task1_chain.py` (tylko `classify`), `task2_patterns.py` (bez `main`), `task3_conditions.py` (tylko `simple_*`), `task4_equivalence.py` (`diffs`, `description`), `task5_tree.py`, `task6_search.py`, `task7_sorting.py` (bez `main`) | `python3 prepare_tree.py` przed zad. 5 | `prepare_tree.py`, `data/`, oryginalne reguły i `classify_w2` |
| L9 | `log.py` (`read`, `entries`, `entries_from`, `__all__`), `analysis.py`, `events.py` (z docstringami), `report.py` (tylko `report`) | `python3 prepare_big.py`, `python3 measurement.py big.log`; zad. 6 część 2 w parze (`review_sheet.txt`) | `parse_line`, `load_all`, `prepare_big.py`, `measurement.py`, `data/` |
| L10 | `task1_files.py` (bez `main`), `task2_monitor.py` (`cycle`, `listing`), `task3_services.py` (`fetch`, `fetch_limited`, `one_by_one`, `parallel`, `collect`), `task4_failures.py` (`check`, `query`) | `python3 prepare.py`; w drugim terminalu `python3 services.py` | `prepare.py`, `services.py`, gotowe funkcje, `data/` |
| L11 | z `L11/projekt/`: zmiany w `reports.py`, `test_reports.py`, `test_events.py`, `card_L11.txt`, `.gitignore`, `README.md` | **całą historię git zrób sam na maszynie** (kolejność commitów niżej); numery wierszy w karcie popraw według *swojego* `data/reports_for_review.py` | `log.py`, `analysis.py`, `events.py`, `test_from_ai.py`, `data/` |
| L12 | `task1_load.py` … `task7_report.py` (bez funkcji opisanych jako gotowe) | `python3 prepare.py`; zad. 5: `python3 -m http.server 8080 …` i `python3 reputation.py`, potem `export A34_API_KEY=…` | `log.py`, `pcap_reader.py`, `reputation.py`, `prepare.py`, `data/` |

Po skopiowaniu w każdym katalogu uruchom `python3 check.py`. Jeśli coś wyjdzie `[BŁĄD]`,
najczęściej różni się format wyniku albo dane, bo tutejsze są odtworzone.

## L11 – kolejność commitów (sprawdzarka czyta historię)

1. `git init`, `git add .`, `git commit -m "stan przekazany do przeglądu"`
2. karta A–D → `karta: przegląd ręczny`
3. test `report_path` (ma zawieść) → `test: przejście ścieżki (czerwony)`
4. poprawka `report_path` → osobny commit (zielony)
5. to samo dla `headers` (A34_TOKEN) i `alarm_threshold` (1–1000): test czerwony, potem poprawka
6. JSON zamiast `eval`/`pickle`, `# nosec B311 # …`, decyzja o zależności z `pip-audit` → commit
7. `test_events.py`, karta E–G → commit
8. `.gitignore` (`__pycache__/`, `.checker_attempts.json`, `reports/`, `data/memory.*`), `README.md` → commit; `git status` ma być czysty

**Nie wpisuj wartości tokenu do karty ani do testów.**

## Liczby z instrukcji, które masz zobaczyć na oryginalnych danych

- L7 zad. 4: `wpisy o logowaniu: 37 (nieudane: 26, udane: 11)`, odrzucone wiersze 9, 22, 31
- L8: `pliki zapisywalne dla wszystkich: 4`, binarnie 12 i 14 porównań, przesunięć 22
- L9: 27 wpisów, filtr failed+external = 15, raport z `203.0.113.77: 10 (konta: admin, guest)`
- L10: awaria po minucie 1000, po poprawce stałe 4 pliki, 4.03 s / 0.21 s, 24 usługi w 1.00 s
- L12: `auth.log: 27413 wierszy, powtórzonych 60, odrzuconych 13986, rozpoznanych wpisów 13367`,
  kandydaci 192.168.4.17 i 203.0.113.77, 165/150, skany 25 i 150 portów, oś czasu 16 zdarzeń
