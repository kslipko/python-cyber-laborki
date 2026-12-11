"""Zadanie 4: raport z dziennika, łącznie z wierszami nieprzetworzonymi."""
import sys

from task3_parse import parse_line


def report(path):
    """Czyta dziennik i zwraca listę wierszy raportu."""
    with open(path, encoding="utf-8") as file:
        rows = file.read().splitlines()

    entries, rejected = [], []
    for number, row in enumerate(rows, start=1):
        entry = parse_line(row)
        if entry is None:
            rejected.append(number)
        else:
            entries.append(entry)

    failed = [e for e in entries if e["result"] == "Failed"]
    accepted = [e for e in entries if e["result"] == "Accepted"]

    failed_by_user = {}          # słownik zachowuje kolejność wstawienia
    nonexistent = set()
    for entry in failed:
        user = entry["user"]
        failed_by_user[user] = failed_by_user.get(user, 0) + 1
        if entry["invalid_user"]:
            nonexistent.add(user)

    if rejected:
        numbers = ", ".join(str(n) for n in rejected)
        rejected_row = f"odrzucone wiersze: {len(rejected)} (numery: {numbers})"
    else:
        rejected_row = "odrzucone wiersze: 0"

    result = [
        f"wierszy w pliku: {len(rows)}",
        f"wpisy o logowaniu: {len(entries)} "
        f"(nieudane: {len(failed)}, udane: {len(accepted)})",
        rejected_row,
        "nieudane logowania według konta:",
    ]
    for user, count in failed_by_user.items():
        note = " (konto nie istnieje)" if user in nonexistent else ""
        result.append(f"  {user}: {count}{note}")
    result.append("udane logowania:")
    for entry in accepted:
        result.append(f"  {entry['time']} {entry['user']} z "
                      f"{entry['address']} ({entry['method']})")
    return result


if __name__ == "__main__":
    for row in report(sys.argv[1] if len(sys.argv) > 1 else "data/auth_l7.log"):
        print(row)
