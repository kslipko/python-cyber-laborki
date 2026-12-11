# L12 – analiza incydentu z tygodnia 9–15 listopada 2026

**Odpowiedź na pytanie zajęć:** tak. 203.0.113.77 zalogował się na konto `backup`
**2026-11-12 02:47:44** (czas lokalny serwera, CET) po 14 nieudanych próbach na 4 konta
i po skanowaniu 150 portów o 01:58:02–01:58:53. Potwierdzają to dwa niezależne źródła:
dziennik `auth.log` (seria prób i udane logowanie hasłem) i dziennik zapory (skan,
165 połączeń w godzinie przed logowaniem). Zrzut ruchu pokazuje, że skanujący dostał
odpowiedzi z portów 22, 80, 443 i 3306, a usługa reputacji oznacza adres jako „złośliwy”.
Raport: [`wyniki/raport/report.html`](wyniki/raport/report.html) (także `.md`, `.json`, `.csv`).

> **Dane są odtworzone.** Oryginalnych dzienników (`auth.log`, `firewall.csv`, zrzutu) ani
> programów pomocniczych (`log.py`, `pcap_reader.py`, `reputation.py`, `prepare.py`) nie było.
> Napisałem je sam, a dane wygenerowałem skryptem [`tools/generuj_dane.py`](tools/generuj_dane.py)
> z tą samą historią co w instrukcji. Kluczowe liczby się zgadzają: kandydaci z
> `series`, 165/150 z zapory, ranking 225 adresów (najwięcej 400, większych od
> 203.0.113.77 jest 200), skany 25 i 150 portów, powolny skan, wynik `floor`, 6
> odstępstw, oś czasu z 16 zdarzeń, czas reputacji 10,0 s. Liczby ogólne (liczba wierszy
> i wpisów, rozkład godzinowy) są inne niż w oryginale.

Uruchomienie z katalogu `L12` (potrzebne `pip install -r requirements.txt`):
`./uruchom_wszystko.sh`. Skrypt sam uruchamia na 127.0.0.1 `http.server` i atrapę usługi
reputacji, a po wszystkim je zatrzymuje. Testy: [`tests/test_l12.py`](tests/test_l12.py)
(23 testy OK).

| Zad. | Plik | Wynik |
|---|---|---|
| 1 | `task1_load.py` | `load_auth`, `load_firewall` (UTC → CET), `counter`; 60 powtórzeń, 34 wiersze zapory odrzucone ✔ |
| 2 | `task2_correlation.py` | `series` → 192.168.4.17 i 203.0.113.77; `with_firewall` → 0/0 i 165/150; `summary` ✔ |
| 3 | `task3_scanning.py` | okno przesuwne: 198.51.100.23 (25 portów) i 203.0.113.77 (150); `floor` widzi tylko 203.0.113.77; okno 30 min dodaje 198.51.100.40 ✔ |
| 4 | `task4_charts.py` | rozkład godzinowy, mapa 7×24, [`mapa_udanych_logowan.png`](wyniki/mapa_udanych_logowan.png) ✔ |
| 5 | `task5_network.py` | `local_only`, `availability`, `server_header`, `pcap_responses` (scapy i bez niej), `reputation` (429/Retry-After, 401) ✔ |
| 6 | `task6_audit.py`, `prepare.py` | 6 odstępstw, `fix` najpierw pokazuje plan, a po `fix` zostaje 0 ✔ |
| 7 | `task7_report.py` | raport JSON/CSV/HTML/MD, `<script>` z nazwy konta zamieniony na `&lt;script&gt;` ✔ |

## Odpowiedzi na pytania do przemyślenia

1. **Adres z największą liczbą prób (400) nie jest incydentem**, bo żadna jego próba się nie
   udała: to bot zgadujący nieistniejące konta. 203.0.113.77 miał tylko 14 prób, ale celowane
   (root, admin, backup), poprzedzone skanem i **zakończone udanym logowaniem**. O incydencie
   decyduje skutek, a nie głośność.
2. **nauczyciel07 to fałszywy alarm:** adres wewnętrzny 192.168.4.17 (sala nauczycielska),
   jedno konto (zawsze to samo, istniejące), godzina 8:05 we wtorek, zero wpisów w zaporze
   (żadnego skanu) i typowy rytm literówek co ~50 s. Przy progu 7 znika z wyniku, a
   203.0.113.77 zostaje do progu 14. Dla szkoły lepszy jest próg 5–10 w oknie 30 min,
   liczony tylko dla adresów spoza sieci, plus osobna, łagodniejsza reguła dla sieci wewnętrznej.
3. **Skan 198.51.100.23 znika w pełnych minutach**, bo trwał 26 s na przełomie minut
   (14:20:45–14:21:11): 15 portów wpadło do minuty 14:20, a 10 do 14:21, więc żadna
   „pełna minuta” nie przekroczyła progu 20. Okno przesuwne zaczyna się przy każdym wpisie,
   więc widzi wszystkie 25. Żadna reguła z oknem 60 s nie zobaczy powolnego skanu
   (198.51.100.40: jeden port co ~70 s). Do tego trzeba dłuższego okna.
4. **Prawdziwa usługa reputacji z limitem kilku zapytań na minutę:** pamięć podręczna wyników
   (na dysku, z czasem ważności), wysyłanie tylko adresów zewnętrznych i tylko tych z listy
   kandydatów, a nie wszystkich z dziennika, szanowanie `Retry-After` z górnym limitem czasu,
   klucz API tylko ze zmiennej środowiskowej. Do tego zgoda na przekazanie adresów
   zewnętrznej firmie (RODO).
5. **Reguła dla szkoły:** udane logowanie z adresu spoza sieci szkoły po ≥ 5 nieudanych
   próbach w 30 min **i** wcześniejszy skan tego adresu w zaporze (okno 60 s i 30 min).
   Źródła: `auth.log` serwera i dziennik zapory brzegowej, a do potwierdzenia: logi
   serwera WWW i dziennika elektronicznego.

**Zadanie 1.** Skan z zapory (01:58:02) poprzedza pierwszą próbę logowania (02:31:05) o
33 minuty. Bez przeliczenia strefy (zapora w UTC: 00:58:02) wyglądałoby to na 93 minuty
różnicy, a przy odwrotnej pomyłce skan wypadłby *po* próbach, co zmieniłoby przyczynę i skutek.

**Zadanie 4.** Rozkład nieudanych prób jest prawie płaski przez całą dobę (boty nie śpią),
więc o incydencie nic nie mówi. Na mapie udanych logowań widać wzorzec szkoły: dni robocze
7–15 i codzienną kopię zapasową o 01:00. Odstaje jedna komórka, **czwartek 02:00**: logowanie
na `backup` hasłem z zewnątrz, kiedy kopia zawsze loguje się kluczem o 01:00 z 192.168.10.5.
(Niedziela 22:00 to też `backup`, ale kluczem z serwera kopii, czyli ręczne uruchomienie,
do wyjaśnienia z administratorem.)

**Zadanie 5.** Z czterech portów, które odpowiedziały skanującemu, z internetu nie powinien
być widoczny **3306 (MySQL)**: bazy danych nie wystawia się na zewnątrz. Adres 192.168.4.17
nie jest wysyłany do usługi reputacji, bo to adres prywatny sieci szkoły. Zewnętrzna usługa
i tak nic o nim nie wie, a wysyłka ujawniałaby strukturę sieci wewnętrznej.

**Zadanie 6.** Najpierw plan, potem wykonanie na życzenie (`fix`), czyli warunek
„człowiek zatwierdza zmianę przed jej wykonaniem” (możliwość sprawdzenia i cofnięcia).

**Zadanie 7.** Bez `html.escape` nazwa konta `<script>alert(1)</script>` z dziennika
wykonałaby się w przeglądarce osoby czytającej raport (stored XSS). Atakujący może
w ten sposób wstrzyknąć kod do raportu, po prostu próbując logować się na takie „konto”.
