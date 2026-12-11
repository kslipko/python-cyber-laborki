"""Tworzy katalog ćwiczeniowy tree/ do zadania 5 (odtworzony program)."""
import os
import shutil
import stat

ROOT = "tree"

FILES = {
    "documents/report.txt": 0o644,
    "documents/.grades_export.csv": 0o646,
    "public/notes.txt": 0o666,
    "public/readme.md": 0o644,
    "private/secret.txt": 0o600,
    "scripts/run.sh": 0o777,
    "scripts/check.sh": 0o755,
    "scripts/deep/a/b/config.ini": 0o662,
}
DIRS = {"shared": 0o777, "tmp": 0o1777}
LINKS = {
    "public/up": "..",                                 # pętla w drzewie
    "public/secret_link": "../private/secret.txt",
    "documents/world_writable_link": "../public/notes.txt",
}


def main():
    if os.path.lexists(ROOT):
        shutil.rmtree(ROOT)
    for path, mode in FILES.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as file:
            file.write(f"plik ćwiczeniowy {path}\n")
        os.chmod(full, mode)
    for path, mode in DIRS.items():
        full = os.path.join(ROOT, path)
        os.makedirs(full, exist_ok=True)
        os.chmod(full, mode)
    for path, target in LINKS.items():
        os.symlink(target, os.path.join(ROOT, path))
    with open(os.path.join(ROOT, "shared", "lista.txt"), "w") as file:
        file.write("lista\n")
    print(f"utworzono katalog {ROOT}/")


if __name__ == "__main__":
    main()
