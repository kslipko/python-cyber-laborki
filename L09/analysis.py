"""Analiza wpisów dziennika: kryteria, filtry, liczniki, indeksy, powiązania.

Wpis to krotka (czas, kategoria, konto, adres), jak w module log.
"""
from collections import deque

__all__ = ["filter_events", "CRITERIA", "and_also", "create_counter",
           "create_total_counter", "summarize", "address_index",
           "last_items", "related", "layers"]

CRITERIA = {
    "failed": lambda e: e[1] in ("nieudane logowanie", "nieistniejace konto"),
    "accepted": lambda e: e[1] == "udane logowanie",
    "external": lambda e: not e[3].startswith("10."),
}


def filter_events(entries, condition):
    """Lista wpisów z entries, dla których condition(wpis) jest prawdziwe.

    >>> filter_events([("t", "udane logowanie", "a", "10.0.0.1")],
    ...               CRITERIA["accepted"])
    [('t', 'udane logowanie', 'a', '10.0.0.1')]
    """
    return [entry for entry in entries if condition(entry)]


def and_also(*criteria):
    """Nowy warunek: prawdziwy, gdy wszystkie criteria są prawdziwe.

    >>> both = and_also(CRITERIA["failed"], CRITERIA["external"])
    >>> both(("t", "nieudane logowanie", "root", "198.51.100.23"))
    True
    """
    return lambda entry: all(criterion(entry) for criterion in criteria)


def create_counter():
    """Zwraca funkcję count_by(key): zwiększa licznik key i zwraca go.

    Każde wywołanie create_counter tworzy osobny licznik (stan w domknięciu).

    >>> count = create_counter()
    >>> count("a"), count("a"), count("b")
    (1, 2, 1)
    """
    counts = {}

    def count_by(key):
        counts[key] = counts.get(key, 0) + 1
        return counts[key]

    return count_by


def create_total_counter():
    """Zwraca bezargumentową funkcję count_by(): jeden wspólny licznik.

    >>> count = create_total_counter()
    >>> count(), count()
    (1, 2)
    """
    total = 0

    def count_by():
        nonlocal total
        total += 1
        return total

    return count_by


def summarize(entries):
    """Słownik z liczbą wpisów, kategorii i różnych adresów; jeden przebieg.

    Działa także na generatorze, bo entries jest przechodzone tylko raz.
    """
    total, categories, addresses = 0, {}, set()
    for entry in entries:
        total += 1
        categories[entry[1]] = categories.get(entry[1], 0) + 1
        addresses.add(entry[3])
    return {"entries": total, "categories": categories,
            "addresses": len(addresses)}


def address_index(entries):
    """Słownik: adres źródłowy -> lista wpisów z tego adresu (kolejność wejścia)."""
    index = {}
    for entry in entries:
        index.setdefault(entry[3], []).append(entry)
    return index


def last_items(entries, n):
    """Lista n ostatnich wpisów strumienia entries (w pamięci najwyżej n)."""
    return list(deque(entries, maxlen=n))


def _graph(entries):
    users_of, addresses_of = {}, {}
    for _, _, user, address in entries:
        users_of.setdefault(address, set()).add(user)
        addresses_of.setdefault(user, set()).add(address)
    return users_of, addresses_of


def related(entries, address):
    """(posortowane adresy, posortowane konta) powiązane z address.

    Adres i konto są powiązane, gdy z adresu była próba logowania na konto.
    Przejście: jawny stos (append/pop), bez rekurencji.
    """
    users_of, addresses_of = _graph(entries)
    seen_addresses, seen_users = {address}, set()
    stack = [("address", address)]
    while stack:
        kind, value = stack.pop()
        if kind == "address":
            for user in users_of.get(value, ()):
                if user not in seen_users:
                    seen_users.add(user)
                    stack.append(("user", user))
        else:
            for other in addresses_of.get(value, ()):
                if other not in seen_addresses:
                    seen_addresses.add(other)
                    stack.append(("address", other))
    return sorted(seen_addresses), sorted(seen_users)


def layers(entries, address):
    """Słownik adres -> odległość od address (przejście wszerz, kolejka FIFO).

    Odległość 1 mają adresy, które próbowały tych samych kont co address.
    """
    users_of, addresses_of = _graph(entries)
    distance = {address: 0}
    queue = deque([address])
    while queue:
        current = queue.popleft()
        for user in users_of.get(current, ()):
            for other in addresses_of.get(user, ()):
                if other not in distance:
                    distance[other] = distance[current] + 1
                    queue.append(other)
    return distance
