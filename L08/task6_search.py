"""Zadanie 6: wyszukiwanie liniowe i binarne z licznikiem porównań."""
import sys


def load(path):
    """Adresy z pliku, bez pustych wierszy i odstępów na brzegach."""
    with open(path, encoding="utf-8") as file:
        return [row.strip() for row in file if row.strip()]


def linear_search(items, target):
    """(found, comparisons); jedno porównanie = sprawdzenie jednego elementu."""
    comparisons = 0
    for item in items:
        comparisons += 1
        if item == target:
            return True, comparisons
    return False, comparisons


def binary_search(items, target):
    """(found, comparisons) na liście posortowanej.

    Środek: (low + high) // 2; każdy sprawdzony element to jedno porównanie.
    """
    low, high, comparisons = 0, len(items) - 1, 0
    while low <= high:
        middle = (low + high) // 2
        comparisons += 1
        if items[middle] == target:
            return True, comparisons
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return False, comparisons


def add(items, address):
    """Wstawia adres do listy posortowanej (miejsce z wyszukiwania binarnego)."""
    low, high = 0, len(items)
    while low < high:
        middle = (low + high) // 2
        if items[middle] < address:
            low = middle + 1
        else:
            high = middle
    items.insert(low, address)
    return items


def main(args):
    items = load(args[0])
    ordered = sorted(items)
    targets = args[1:] or [items[-1], "10.0.0.7"]
    print(f"adresów na liście: {len(items)}")
    for target in targets:
        found_l, count_l = linear_search(items, target)
        found_b, count_b = binary_search(ordered, target)
        print(f"{target}: liniowo {'tak' if found_l else 'nie'}, porównań: "
              f"{count_l}; binarnie {'tak' if found_b else 'nie'}, "
              f"porównań: {count_b}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["data/blocklist.txt"])
