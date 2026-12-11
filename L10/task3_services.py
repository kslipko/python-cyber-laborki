"""Zadanie 3: pobieranie list adresów z wielu usług naraz (asyncio)."""
import asyncio
import json
import re
import time

HOST = "127.0.0.1"
PORTS = range(8101, 8121)


# --- części gotowe (odtworzone) ----------------------------------------------

def load_addresses(path="data/auth_l10.log"):
    """Posortowane adresy spoza sieci szkoły (10.0.0.0/8) z dziennika."""
    found = set()
    with open(path, encoding="utf-8") as file:
        for line in file:
            match = re.search(r" from (\d+\.\d+\.\d+\.\d+) port ", line)
            if match and not match[1].startswith("10."):
                found.add(match[1])
    return sorted(found)


def http_request(host, path):
    """Bajty zapytania HTTP/1.0 GET."""
    return (f"GET {path} HTTP/1.0\r\nHost: {host}\r\n"
            f"Connection: close\r\n\r\n").encode("ascii")


def http_response(data):
    """(status, obiekt JSON); dla statusu innego niż 200 obiekt to None.

    Odpowiedź, której nie da się rozebrać, to ValueError.
    """
    head, separator, body = data.partition(b"\r\n\r\n")
    if not separator:
        raise ValueError("odpowiedź bez nagłówków")
    status_line = head.split(b"\r\n", 1)[0].decode("ascii", "replace")
    parts = status_line.split()
    if len(parts) < 2 or not parts[0].startswith("HTTP/") \
            or not parts[1].isdigit():
        raise ValueError(f"zły wiersz statusu: {status_line!r}")
    status = int(parts[1])
    if status != 200:
        return status, None
    try:
        return status, json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise ValueError(f"treść nie jest JSON-em: {e}") from None


def comparison(found, addresses, total):
    """Wiersze "adres: k z N (listy)" dla adresów obecnych na listach."""
    rows = []
    for address in addresses:
        if address in found:
            names = found[address]
            rows.append(f"  {address}: {len(names)} z {total} "
                        f"({', '.join(names)})")
    return rows


# --- rozwiązanie --------------------------------------------------------------

async def fetch(host, port, path="/list"):
    """Pobiera path z usługi host:port; zwraca wynik http_response."""
    reader, writer = await asyncio.open_connection(host, port)
    try:
        writer.write(http_request(host, path))
        await writer.drain()
        data = await reader.read()
        return http_response(data)
    finally:
        writer.close()
        await writer.wait_closed()


async def fetch_limited(host, port, path="/list", maximum=65536):
    """Jak fetch, ale czyta kawałkami i przerywa po przekroczeniu maximum."""
    reader, writer = await asyncio.open_connection(host, port)
    try:
        writer.write(http_request(host, path))
        await writer.drain()
        chunks, size = [], 0
        while chunk := await reader.read(4096):
            size += len(chunk)
            if size > maximum:
                raise ValueError(f"odpowiedź większa niż {maximum} bajtów")
            chunks.append(chunk)
        return http_response(b"".join(chunks))
    finally:
        writer.close()
        await writer.wait_closed()


async def one_by_one(addresses):
    """Wyniki fetch dla adresów (host, port), jeden po drugim."""
    return [await fetch(host, port) for host, port in addresses]


async def parallel(addresses):
    """Wyniki fetch dla adresów naraz (asyncio.gather), w kolejności adresów."""
    return await asyncio.gather(*(fetch(host, port) for host, port in addresses))


def collect(results):
    """Słownik: adres -> posortowana lista nazw list; pomija status != 200."""
    found = {}
    for status, content in results:
        if status != 200:
            continue
        for address in content["addresses"]:
            found.setdefault(address, []).append(content["source"])
    return {address: sorted(names) for address, names in found.items()}


def main():
    """Gotowa część (odtworzona)."""
    addresses = [(HOST, port) for port in PORTS]
    start = time.perf_counter()
    results = asyncio.run(one_by_one(addresses))
    print(f"po kolei:   {time.perf_counter() - start:.2f} s, "
          f"odpowiedzi: {len(results)}")
    start = time.perf_counter()
    results = asyncio.run(parallel(addresses))
    print(f"równolegle: {time.perf_counter() - start:.2f} s, "
          f"odpowiedzi: {len(results)}")
    print("adresy z dziennika na listach:")
    for row in comparison(collect(results), load_addresses(), len(addresses)):
        print(row)


if __name__ == "__main__":
    main()
