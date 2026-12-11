"""Zadanie 7: weryfikacja skrótów SHA-256 (format sha256sum)."""
import hashlib
import sys

HEX = "0123456789abcdef"


def file_hash(path):
    """Skrót SHA-256 pliku: 64 znaki szesnastkowe, małe litery."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def verify_checksums(list_path):
    """Sprawdza pliki z listy i zwraca listę werdyktów (tekstów).

    Werdykty: OK, NIEZGODNY, BRAK PLIKU, BŁĘDNY WPIS (z numerem wiersza).
    Puste wiersze są pomijane; gwiazdka przed nazwą (tryb binarny
    sha256sum) jest usuwana. Skrót porównywany jest bez względu na
    wielkość liter.
    """
    verdicts = []
    with open(list_path, encoding="utf-8") as file:
        rows = file.read().splitlines()
    for number, row in enumerate(rows, start=1):
        if not row.strip():
            continue
        parts = row.split(maxsplit=1)
        expected = parts[0].lower()
        if (len(parts) != 2 or len(expected) != 64
                or any(c not in HEX for c in expected)):
            verdicts.append(f"BŁĘDNY WPIS  wiersz {number}")
            continue
        name = parts[1].lstrip()
        if name.startswith("*"):
            name = name[1:]
        try:
            actual = file_hash(name)
        except FileNotFoundError:
            verdicts.append(f"BRAK PLIKU  {name}")
            continue
        verdict = "OK" if actual == expected else "NIEZGODNY"
        verdicts.append(f"{verdict}  {name}")
    return verdicts


if __name__ == "__main__":
    for verdict in verify_checksums(
            sys.argv[1] if len(sys.argv) > 1 else "data/SHA256SUMS"):
        print(verdict)
