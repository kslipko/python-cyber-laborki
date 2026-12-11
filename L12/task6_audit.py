"""Zadanie 6: audyt uprawnień plików według polityki (plan, potem zmiany)."""
import fnmatch
import json
import os
import stat
import sys

WORLD_WRITABLE = "zapis dla innych"
SECRET = "sekret czytelny dla innych"
SUID = "bit SUID"


def evaluate(name, mode, policy):
    """Lista problemów jednego wpisu (kolejność jak w tabeli polityki).

    name - nazwa pliku lub katalogu, mode - pełny st_mode, policy - słownik
    z listą wzorców "secrets".
    """
    problems = []
    is_dir = stat.S_ISDIR(mode)
    if mode & stat.S_IWOTH and not (is_dir and mode & stat.S_ISVTX):
        problems.append(WORLD_WRITABLE)
    if not is_dir and mode & 0o077 and any(
            fnmatch.fnmatch(name, pattern) for pattern in policy["secrets"]):
        problems.append(SECRET)
    if not is_dir and mode & stat.S_ISUID:
        problems.append(SUID)
    return problems


def _entries(directory):
    for root, dirs, files in os.walk(directory):
        for name in dirs + files:
            path = os.path.join(root, name)
            info = os.lstat(path)
            if stat.S_ISLNK(info.st_mode):
                continue
            relative = os.path.relpath(path, directory).replace(os.sep, "/")
            yield relative, name, info.st_mode


def audit(directory, policy):
    """Posortowana lista (ścieżka względna, oct(tryb), problem); bez dowiązań."""
    found = []
    for relative, name, mode in _entries(directory):
        for problem in evaluate(name, mode, policy):
            found.append((relative, oct(stat.S_IMODE(mode)), problem))
    return sorted(found)


def fix(directory, policy, execute=False):
    """Plan zmian [(ścieżka, stary tryb, nowy tryb)]; zmienia tylko z execute=True."""
    changes = []
    for relative, name, mode in sorted(_entries(directory)):
        problems = evaluate(name, mode, policy)
        if not problems:
            continue
        old = stat.S_IMODE(mode)
        new = old
        if WORLD_WRITABLE in problems:
            new &= ~stat.S_IWOTH
        if SECRET in problems:
            new &= ~0o077
        if SUID in problems:
            new &= ~stat.S_ISUID
        changes.append((relative, oct(old), oct(new)))
        if execute:
            os.chmod(os.path.join(directory, relative), new)
    return changes


def main(args):
    """Gotowa część (odtworzona). Argument fix wykonuje zmiany."""
    with open("data/policy.json", encoding="utf-8") as file:
        policy = json.load(file)
    found = audit("lab", policy)
    print(f"Odstępstwa od polityki: {len(found)}")
    for path, mode, problem in found:
        print(f"  {path:32s} {mode:8s} {problem}")
    plan = fix("lab", policy, execute="fix" in args)
    print("Plan zmian" + (" (WYKONANO):" if "fix" in args else
                          " (nic nie zmieniono; wykonanie: python3 task6_audit.py fix):"))
    for path, old, new in plan:
        print(f"  {path:32s} {old} -> {new}")
    if "fix" in args:
        print(f"Odstępstwa po zmianach: {len(audit('lab', policy))}")


if __name__ == "__main__":
    main(sys.argv[1:])
