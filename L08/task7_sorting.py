"""Zadanie 7: sortowanie wpisów z dwóch serwerów w jedną oś czasu."""
import sys

MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
          "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}


def time_key(line):
    """(miesiąc, dzień, godzina).

    >>> time_key("Oct  1 00:00:03 srv sshd[1]: ...")
    (10, 1, '00:00:03')
    """
    month, day, hour = line.split()[:3]
    return (MONTHS[month], int(day), hour)


def insertion_sort(entries, key):
    """Stabilne sortowanie przez wstawianie: (sorted_items, shifts)."""
    items = list(entries)
    shifts = 0
    for i in range(1, len(items)):
        current = items[i]
        current_key = key(current)
        j = i - 1
        while j >= 0 and key(items[j]) > current_key:
            items[j + 1] = items[j]
            shifts += 1
            j -= 1
        items[j + 1] = current
    return items, shifts


def merge_sort(entries, key):
    """Stabilne sortowanie przez scalanie: (sorted_items, comparisons)."""
    items = list(entries)
    if len(items) <= 1:
        return items, 0
    middle = len(items) // 2
    left, count_left = merge_sort(items[:middle], key)
    right, count_right = merge_sort(items[middle:], key)
    merged, comparisons = _merge(left, right, key)
    return merged, count_left + count_right + comparisons


def _merge(left, right, key):
    result, i, j, comparisons = [], 0, 0, 0
    while i < len(left) and j < len(right):
        comparisons += 1
        if key(right[j]) < key(left[i]):    # równe: najpierw lewy (stabilnie)
            result.append(right[j])
            j += 1
        else:
            result.append(left[i])
            i += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result, comparisons


def main(args):
    """Gotowa część (odtworzona)."""
    with open(args[0], encoding="utf-8") as file:
        entries = [row.rstrip("\n") for row in file if row.strip()]
    ordered, shifts = insertion_sort(entries, time_key)
    for row in ordered:
        print(row)
    print(f"przesunięć: {shifts}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["data/two_servers.log"])
