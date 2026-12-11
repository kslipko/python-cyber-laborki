"""Zadanie 5: rekurencyjny audyt uprawnień, odporny na dowiązania."""
import os
import stat
import sys

OTHERS_WRITE = 0o002
STICKY = 0o1000


def search(directory):
    """Posortowane ścieżki zwykłych plików z bitem zapisu dla pozostałych.

    Funkcja rekurencyjna; dowiązania symboliczne pomija w całości.
    """
    found = []
    with os.scandir(directory) as entries:
        for entry in entries:
            if entry.is_symlink():
                continue
            if entry.is_dir(follow_symlinks=False):
                found.extend(search(entry.path))
            elif entry.is_file(follow_symlinks=False):
                if entry.stat(follow_symlinks=False).st_mode & OTHERS_WRITE:
                    found.append(entry.path)
    return sorted(found)


def search_with_stack(directory):
    """To samo co search, bez rekurencji: jawny stos katalogów."""
    found, stack = [], [directory]
    while stack:
        current = stack.pop()
        with os.scandir(current) as entries:
            for entry in entries:
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    stack.append(entry.path)
                elif entry.is_file(follow_symlinks=False):
                    if entry.stat(follow_symlinks=False).st_mode & OTHERS_WRITE:
                        found.append(entry.path)
    return sorted(found)


def open_dirs(directory):
    """Podkatalogi zapisywalne dla wszystkich bez bitu sticky (posortowane)."""
    found, stack = [], [directory]
    while stack:
        current = stack.pop()
        with os.scandir(current) as entries:
            for entry in entries:
                if entry.is_symlink() or not entry.is_dir(follow_symlinks=False):
                    continue
                mode = entry.stat(follow_symlinks=False).st_mode
                if mode & OTHERS_WRITE and not mode & STICKY:
                    found.append(entry.path)
                stack.append(entry.path)
    return sorted(found)


def report(directory):
    """Nagłówek z liczbą plików i wiersz z uprawnieniami ósemkowo na plik."""
    paths = search(directory)
    rows = [f"pliki zapisywalne dla wszystkich: {len(paths)}"]
    for path in paths:
        mode = stat.S_IMODE(os.lstat(path).st_mode)
        rows.append(f"  {mode:o} {path}")
    return rows


if __name__ == "__main__":
    top = sys.argv[1] if len(sys.argv) > 1 else "tree"
    for row in report(top):
        print(row)
    print("katalogi zapisywalne dla wszystkich bez bitu sticky:",
          open_dirs(top))
