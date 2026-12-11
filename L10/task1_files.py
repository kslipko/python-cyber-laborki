"""Zadanie 1: odczyt i zapis plików odporny na błędy i kodowanie."""
import os


def read_back(path, encoding="utf-8"):
    """(rows, error): wiersze bez znaku końca wiersza i None albo [] i opis.

    Przechwytuje tylko błędy wynikające ze stanu danych; read_back(None)
    kończy się TypeError, bo to błąd w programie.
    """
    try:
        with open(path, encoding=encoding) as file:
            return file.read().splitlines(), None
    except FileNotFoundError:
        return [], "brak pliku"
    except PermissionError:
        return [], "brak uprawnień"
    except IsADirectoryError:
        return [], "to katalog, nie plik"
    except UnicodeDecodeError:
        return [], f"złe kodowanie: plik nie jest w {encoding}"


def file_encoding(path):
    """"utf-8", gdy cały plik jest poprawnym UTF-8, w przeciwnym razie "cp1250".

    Kolejność ma znaczenie: każdy ciąg bajtów da się odczytać w cp1250
    (prawie każdy bajt coś znaczy), a UTF-8 ma ścisłą budowę, więc
    poprawny UTF-8 rzadko jest przypadkiem.
    """
    with open(path, "rb") as file:
        data = file.read()
    try:
        data.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        return "cp1250"


def append(path, line):
    """Dopisuje line na końcu pliku (tryb a), nie kasując zawartości."""
    with open(path, "a", encoding="utf-8") as file:
        file.write(line + "\n")


def save_new(path, rows):
    """Zapisuje nowy plik (tryb x) i zwraca True; istniejący zostaje, False."""
    try:
        with open(path, "x", encoding="utf-8") as file:
            for row in rows:
                file.write(row + "\n")
    except FileExistsError:
        return False
    return True


def reencode(source, target, source_encoding="cp1250"):
    """Przepisuje source do nowego pliku target w UTF-8; zwraca liczbę wierszy.

    Oba pliki otwiera jedna instrukcja with. Gdy target istnieje, zgłasza
    FileExistsError; gdy source nie istnieje, target nie powstaje (source
    otwierany jest pierwszy).
    """
    count = 0
    with open(source, encoding=source_encoding, newline=None) as src, \
            open(target, "x", encoding="utf-8") as dst:
        for line in src:
            dst.write(line.rstrip("\r\n") + "\n")
            count += 1
    return count


def main():
    """Gotowa część (odtworzona)."""
    for path in ("data/new_system.log", "data/old_system.log",
                 "data/missing.log", "data/restricted.log", "data/archive"):
        try:
            encoding = file_encoding(path)
        except OSError:
            encoding = "utf-8"
        rows, error = read_back(path, encoding)
        if error:
            print(f"{path}: {error}")
        else:
            print(f"{path}: {encoding}, wierszy: {len(rows)}")
            print(f"  {rows[0]}")


if __name__ == "__main__":
    main()
