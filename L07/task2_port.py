"""Zadanie 2: opis portu podanego przez użytkownika."""
import sys

SERVICES = {
    21: "ftp", 22: "ssh", 23: "telnet", 25: "smtp", 53: "dns", 80: "http",
    110: "pop3", 143: "imap", 443: "https", 445: "smb", 3306: "mysql",
    3389: "rdp", 5432: "postgresql",
}

ASCII_DIGITS = "0123456789"


def describe_port(text):
    """Zwraca opis portu wpisanego jako tekst.

    Liczbą jest wyłącznie niepusty ciąg cyfr ASCII 0-9 (odstępy na brzegach
    są pomijane). "²", "١٢", "4_43", "-22", "+22" nie są liczbami, chociaż
    część z nich przechodzi isdigit() albo int().

    >>> describe_port("22")
    'port 22: ssh'
    >>> describe_port(" 80 ")
    'port 80: http'
    >>> describe_port("8080")
    'port 8080: usługa nieznana'
    >>> describe_port("abc")
    'błąd: "abc" nie jest liczbą'
    >>> describe_port("70000")
    'błąd: port 70000 poza zakresem od 1 do 65535'
    >>> describe_port("0")
    'błąd: port 0 poza zakresem od 1 do 65535'
    >>> describe_port("²")
    'błąd: "²" nie jest liczbą'
    """
    value = text.strip()
    if not value or any(char not in ASCII_DIGITS for char in value):
        return f'błąd: "{value}" nie jest liczbą'
    port = int(value)
    if not 1 <= port <= 65535:
        return f"błąd: port {port} poza zakresem od 1 do 65535"
    return f"port {port}: {SERVICES.get(port, 'usługa nieznana')}"


def main():
    """Czyta porty wiersz po wierszu do pustego wiersza albo końca danych."""
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "":
            break
        print(describe_port(line))


if __name__ == "__main__":
    main()
