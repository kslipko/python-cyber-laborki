"""Zdarzenia logowania z dziennika sshd jako obiekty tylko do odczytu.

Hierarchia klas::

    Event                  WEIGHT = 1
    └── LoginEvent         (dochodzi konto)
        ├── FailedLogin        WEIGHT = 3
        │   └── InvalidUserLogin   WEIGHT = 5
        └── AcceptedLogin      WEIGHT = 1

Obiekty tworzy się z wpisów modułu log funkcją create albo hurtem z pliku
generatorem from_file. Czas ma postać jak w dzienniku: "Sep 12 08:14:22".

>>> e = create(("Sep 12 08:41:57", "nieistniejace konto", "test",
...             "198.51.100.23"))
>>> e.description()
'Sep 12 08:41:57 198.51.100.23 InvalidUserLogin (waga 5) user=test'
"""
import log

__all__ = ["Event", "LoginEvent", "FailedLogin", "InvalidUserLogin",
           "AcceptedLogin", "create", "from_file"]

MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
          "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}


class Event:
    """Zdarzenie z dziennika: kiedy i z jakiego adresu.

    Pola timestamp i address są tylko do odczytu: przypisanie do nich
    kończy się błędem AttributeError. Obiekty można porównywać operatorem <
    (według czasu), więc sorted() układa je chronologicznie.

    >>> e = Event("Sep 12 08:14:22", "10.0.0.55")
    >>> e.description()
    'Sep 12 08:14:22 10.0.0.55 Event (waga 1)'
    >>> e.timestamp = "Sep 12 09:00:00"
    Traceback (most recent call last):
    ...
    AttributeError: property 'timestamp' of 'Event' object has no setter
    """

    WEIGHT = 1

    def __init__(self, timestamp, address):
        """Tworzy zdarzenie.

        timestamp -- czas z dziennika jako tekst, np. "Sep 12 08:14:22"
        address -- adres źródłowy jako tekst, np. "10.0.0.55"
        """
        self._timestamp = timestamp
        self._address = address

    @property
    def timestamp(self):
        """Czas zdarzenia (tekst, tylko do odczytu)."""
        return self._timestamp

    @property
    def address(self):
        """Adres źródłowy (tekst, tylko do odczytu)."""
        return self._address

    def description(self):
        """Opis "czas adres NazwaKlasy (waga W)"; nazwa klasy obiektu.

        >>> FailedLogin("Sep 12 08:14:22", "10.0.0.55", "admin").description()
        'Sep 12 08:14:22 10.0.0.55 FailedLogin (waga 3) user=admin'
        """
        return (f"{self.timestamp} {self.address} "
                f"{type(self).__name__} (waga {self.WEIGHT})")

    def _key(self):
        month, day, hour = self.timestamp.split()
        return (MONTHS[month], int(day), hour)

    def __lt__(self, other):
        """Porównanie według czasu (miesiąc, dzień, godzina) z other.

        >>> Event("Sep 30 23:59:59", "a") < Event("Oct  1 00:00:00", "a")
        True
        """
        return self._key() < other._key()


class LoginEvent(Event):
    """Próba logowania: zdarzenie z kontem (user, tylko do odczytu)."""

    def __init__(self, timestamp, address, user):
        """Tworzy próbę logowania.

        timestamp -- czas z dziennika, np. "Sep 12 08:14:22"
        address -- adres źródłowy, np. "10.0.0.55"
        user -- nazwa konta, np. "admin"
        """
        super().__init__(timestamp, address)
        self._user = user

    @property
    def user(self):
        """Nazwa konta (tekst, tylko do odczytu)."""
        return self._user

    def description(self):
        """Opis jak w Event, z dopiskiem " user=konto" na końcu."""
        return super().description() + f" user={self.user}"


class FailedLogin(LoginEvent):
    """Nieudane logowanie na istniejące konto (waga 3).

    Argumenty jak w LoginEvent: FailedLogin(timestamp, address, user).
    """

    WEIGHT = 3


class InvalidUserLogin(FailedLogin):
    """Próba logowania na nieistniejące konto (waga 5).

    Argumenty jak w LoginEvent: InvalidUserLogin(timestamp, address, user).
    """

    WEIGHT = 5


class AcceptedLogin(LoginEvent):
    """Udane logowanie (waga 1).

    Argumenty jak w LoginEvent: AcceptedLogin(timestamp, address, user).
    """

    WEIGHT = 1


_CLASSES = {
    "nieudane logowanie": FailedLogin,
    "nieistniejace konto": InvalidUserLogin,
    "udane logowanie": AcceptedLogin,
}


def create(entry):
    """Tworzy obiekt zdarzenia z wpisu entry = (czas, kategoria, konto, adres).

    Nieznana kategoria to błąd KeyError.

    >>> create(("Sep 12 12:01:02", "udane logowanie", "admin",
    ...         "203.0.113.77")).description()
    'Sep 12 12:01:02 203.0.113.77 AcceptedLogin (waga 1) user=admin'
    """
    timestamp, category, user, address = entry
    return _CLASSES[category](timestamp, address, user)


def from_file(path):
    """Generator zdarzeń z pliku dziennika path (korzysta z log.entries)."""
    for entry in log.entries(path):
        yield create(entry)
