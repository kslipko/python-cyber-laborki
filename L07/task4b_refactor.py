"""Zadanie 4b: refaktoryzacja.

Oryginalnej funkcji f z maszyny wirtualnej nie było. Odtworzona wersja
(zachowana w komentarzu niżej) zwracała "konto adres", sięgając do pól
listy po indeksach, i przerywała program IndexError na wierszu urwanym
po słowie "from". Zgodnie z instrukcją f została usunięta.

# def f(l):
#     p = l.split()
#     if p[5] == "Failed" or p[5] == "Accepted":
#         if p[8] == "invalid":
#             return p[10] + " " + p[12]
#         else:
#             return p[8] + " " + p[10]
#     return ""
"""

FIRST_MESSAGE_FIELD = 5          # pola 0-4: miesiąc, dzień, czas, host, proces
LOGIN_RESULTS = ("Failed", "Accepted")


def user_and_address(line):
    """Zwraca "konto adres" z wiersza o logowaniu albo pusty tekst.

    Pusty tekst dostaje wiersz, który nie jest wpisem o logowaniu, oraz
    wiersz urwany, w którym brakuje pola z kontem albo adresem.

    >>> user_and_address("Sep 10 00:02:31 srv sshd[2161]: Failed password "
    ...                  "for invalid user guest from 1.2.3.4 port 5 ssh2")
    'guest 1.2.3.4'
    >>> user_and_address("Sep 10 00:02:31 srv sshd[2161]: Failed password "
    ...                  "for invalid user guest from")
    ''
    """
    fields = line.split()
    if len(fields) <= FIRST_MESSAGE_FIELD:
        return ""
    if fields[FIRST_MESSAGE_FIELD] not in LOGIN_RESULTS:
        return ""
    user_position = FIRST_MESSAGE_FIELD + 3
    if len(fields) > user_position and fields[user_position] == "invalid":
        user_position += 2
    address_position = user_position + 2
    if len(fields) <= address_position:
        return ""
    return fields[user_position] + " " + fields[address_position]
