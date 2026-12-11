"""Raport z dziennika złożony z funkcji modułów log, analysis i events."""
import sys

import analysis
import events
import log

CATEGORIES = ("nieudane logowanie", "nieistniejace konto", "udane logowanie")


def report(entries):
    """Raport jako lista wierszy; entries to lista albo generator wpisów."""
    entries = list(entries)
    summary = analysis.summarize(entries)
    rows = [f"wpisów o logowaniu: {summary['entries']}"]
    for category in CATEGORIES:
        rows.append(f"{category}: {summary['categories'].get(category, 0)}")

    external = analysis.CRITERIA["external"]
    failed_outside = analysis.filter_events(
        entries, analysis.and_also(analysis.CRITERIA["failed"], external))
    index = analysis.address_index(failed_outside)
    ranking = sorted(index.items(), key=lambda item: (-len(item[1]), item[0]))
    rows.append("adresy spoza szkoły z nieudanymi próbami:")
    for address, attempts in ranking:
        users = ", ".join(sorted({entry[2] for entry in attempts}))
        rows.append(f"  {address}: {len(attempts)} (konta: {users})")

    rows.append("udane logowania spoza szkoły:")
    accepted_outside = analysis.filter_events(
        entries, analysis.and_also(analysis.CRITERIA["accepted"], external))
    for entry in accepted_outside:
        rows.append("  " + events.create(entry).description())
    return rows


def main(args):
    """Gotowa część (odtworzona): plik albo "-" (wejście standardowe)."""
    path = args[0] if args else "data/auth_l9.log"
    if path == "-":
        source = log.entries_from(line.rstrip("\n") for line in sys.stdin)
    else:
        source = log.entries(path)
    for row in report(source):
        print(row)


if __name__ == "__main__":
    main(sys.argv[1:])
