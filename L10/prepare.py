"""Przygotowuje dane do L10 (odtworzony program; oryginału nie było)."""
import os
import shutil
import stat

LINES = [
    "2026-09-15 08:14:22 Nieudane logowanie: użytkownik łukasz z sekretariatu",
    "2026-09-15 08:15:03 Udane logowanie: użytkownik łukasz z sekretariatu",
    "2026-09-15 09:02:47 Zmiana hasła: użytkownik żaneta (pracownia ćwiczeń)",
]
MONITOR = ["12.5", "13.0", "brak danych", "97.5", "14.2"]

os.makedirs("data", exist_ok=True)
with open("data/new_system.log", "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")
with open("data/old_system.log", "w", encoding="cp1250") as f:
    f.write("\r\n".join(LINES) + "\r\n")
restricted = "data/restricted.log"
if os.path.exists(restricted):
    os.chmod(restricted, 0o600)
with open(restricted, "w", encoding="utf-8") as f:
    f.write("tajne\n")
os.chmod(restricted, 0)                      # brak prawa odczytu
os.makedirs("data/archive", exist_ok=True)
with open("data/archive/2026-08.log", "w", encoding="utf-8") as f:
    f.write("archiwum\n")
with open("data/monitor.log", "w", encoding="utf-8") as f:
    f.write("\n".join(MONITOR) + "\n")
for name in ("data/missing.log",):
    if os.path.exists(name):
        os.remove(name)
print("dane L10 przygotowane w data/")
