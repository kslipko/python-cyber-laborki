"""Zadanie 7: raport końcowy z osią czasu w kilku formatach."""
import csv
import html
import json
import os
import sys

import pandas as pd

TIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def time_axis(address, auth, scans_table):
    """Oś czasu adresu: [(czas "RRRR-MM-DD GG:MM:SS", źródło, opis)].

    Jeden wiersz "zapora" na każdy skan adresu (opis "skanowanie: N portów
    w S s", czas początku skanu) i jeden wiersz "auth" na każdy wpis adresu
    (opis "kategoria: konto"); posortowane według czasu.
    """
    axis = []
    for row in scans_table[scans_table["source"] == address].itertuples():
        seconds = int((row.end - row.beginning).total_seconds())
        axis.append((row.beginning.strftime(TIME_FORMAT), "zapora",
                     f"skanowanie: {row.ports} portów w {seconds} s"))
    for row in auth[auth["address"] == address].itertuples():
        axis.append((row.timestamp.strftime(TIME_FORMAT), "auth",
                     f"{row.category}: {row.user}"))
    return sorted(axis, key=lambda item: item[0])


def save_json(results, file):
    """results jako JSON, polskie znaki bez zamiany na \\u."""
    with open(file, "w", encoding="utf-8") as handle:
        json.dump(results, handle, ensure_ascii=False, indent=2, default=str)


def save_csv(axis_c, file):
    """Oś czasu w CSV z nagłówkiem timestamp,source,description (moduł csv)."""
    with open(file, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["timestamp", "source", "description"])
        writer.writerows(axis_c)


def save_html(results, file):
    """Raport HTML; każdy tekst z danych przechodzi przez html.escape."""
    e = lambda value: html.escape(str(value))   # noqa: E731
    rows = "\n".join(f"<tr><td>{e(t)}</td><td>{e(s)}</td><td>{e(d)}</td></tr>"
                     for t, s, d in results["axis"])
    ports = ", ".join(f"{e(h)}:{e(p)}" for h, p in results["open_ports"])
    page = f"""<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8">
<title>Raport incydentu – tydzień 9–15 listopada 2026</title>
<style>body{{font-family:sans-serif;max-width:60rem;margin:2rem auto;line-height:1.4}}
table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ccc;padding:.25rem .5rem;text-align:left}}
th{{background:#eee}}</style></head><body>
<h1>Czy doszło do incydentu?</h1>
<p><strong>{e(results["answer"])}</strong></p>
<p>Otwarte porty widoczne dla atakującego: {ports}. Odstępstwa od polityki uprawnień: {e(results["deviations"])}.</p>
<h2>Oś czasu ({len(results["axis"])} zdarzeń)</h2>
<table><tr><th>czas lokalny</th><th>źródło</th><th>opis</th></tr>
{rows}
</table></body></html>
"""
    with open(file, "w", encoding="utf-8") as handle:
        handle.write(page)


def _md(value):
    text = html.escape(str(value), quote=False)
    return text.replace("|", "\\|")


def save_md(results, file):
    """Raport w Markdown z tabelą osi czasu (& < > jak w HTML, | -> \\|)."""
    lines = ["# Raport incydentu – tydzień 9–15 listopada 2026", "",
             f"**{_md(results['answer'])}**", "",
             "Otwarte porty: " + ", ".join(f"{_md(h)}:{_md(p)}"
                                           for h, p in results["open_ports"]),
             f"Odstępstwa od polityki uprawnień: {_md(results['deviations'])}", "",
             "| czas lokalny | źródło | opis |", "|---|---|---|"]
    lines += [f"| {_md(t)} | {_md(s)} | {_md(d)} |" for t, s, d in results["axis"]]
    with open(file, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")


def collect():
    """Gotowa część (odtworzona): wyniki zadań 1-6."""
    from task1_load import load_auth, load_firewall
    from task2_correlation import series, with_firewall
    from task3_scanning import incidents, scans
    from task5_network import pcap_responses
    from task6_audit import audit

    auth = load_auth("data/auth.log", 2026)
    firewall = load_firewall("data/firewall.csv")
    candidates = with_firewall(series(auth), firewall)
    scans_table = scans(firewall)
    found = incidents(candidates, scans_table)
    if not found:
        return {"answer": "nie: brak adresu ze skanem i serią zakończoną logowaniem",
                "axis": [], "open_ports": [], "deviations": 0}
    address = found[0]
    row = candidates[candidates["address"] == address].iloc[0]
    scan = scans_table[scans_table["source"] == address].iloc[0]
    try:
        with open("data/policy.json", encoding="utf-8") as handle:
            deviations = len(audit("lab", json.load(handle)))
    except OSError:
        deviations = 0
    return {
        "answer": (f"tak: {address} zalogował się na konto {row['user']} "
                   f"{row['timestamp']:%Y-%m-%d %H:%M:%S} po {row['attempts']} "
                   f"nieudanych próbach i skanowaniu {scan['ports']} portów"),
        "axis": time_axis(address, auth, scans_table),
        "open_ports": [list(p) for p in pcap_responses("data/capture.pcap", address)],
        "deviations": deviations,
    }


def main():
    """Gotowa część (odtworzona)."""
    results = collect()
    os.makedirs("reports", exist_ok=True)
    save_json(results, "reports/report.json")
    save_csv(results["axis"], "reports/report.csv")
    save_html(results, "reports/report.html")
    save_md(results, "reports/report.md")
    print(results["answer"])
    print(f"oś czasu: {len(results['axis'])} zdarzeń; otwarte porty: "
          f"{results['open_ports']}; odstępstwa: {results['deviations']}")
    print("zapisano w katalogu reports/: " + ", ".join(sorted(os.listdir("reports"))))


if __name__ == "__main__":
    main()
