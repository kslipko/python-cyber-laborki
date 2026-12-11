"""Tworzy katalog lab/ do zadania 6 (odtworzony program)."""
import os
import shutil

ENTRIES = {               # ścieżka: (tryb, katalog?)
    "config": (0o755, True),
    "config/.env": (0o640, False),
    "config/app.conf": (0o644, False),
    "projects": (0o755, True),
    "projects/3a": (0o755, True),
    "projects/3a/results.csv": (0o666, False),
    "projects/3a/notes.txt": (0o644, False),
    "scripts": (0o755, True),
    "scripts/backup.key": (0o644, False),
    "scripts/backup.sh": (0o777, False),
    "scripts/help": (0o4755, False),
    "scripts/deploy.pem": (0o600, False),
    "shared": (0o777, True),
    "tmp": (0o1777, True),
    "tmp/upload.part": (0o644, False),
}


def main():
    if os.path.lexists("lab"):
        for root, dirs, files in os.walk("lab"):
            for name in dirs:
                os.chmod(os.path.join(root, name), 0o755)
        shutil.rmtree("lab")
    os.mkdir("lab")
    for path, (mode, is_dir) in ENTRIES.items():
        full = os.path.join("lab", path)
        if is_dir:
            os.makedirs(full, exist_ok=True)
        else:
            with open(full, "w", encoding="utf-8") as file:
                file.write(f"plik ćwiczeniowy {path}\n")
    for path, (mode, _) in sorted(ENTRIES.items(), key=lambda e: -len(e[0])):
        os.chmod(os.path.join("lab", path), mode)
    os.symlink("../config/.env", "lab/shared/env_link")
    print("utworzono katalog lab/")


if __name__ == "__main__":
    main()
