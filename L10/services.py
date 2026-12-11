"""Usługi testowe na 127.0.0.1 (odtworzony program; oryginału nie było).

8101-8120  listy adresów (JSON, odpowiedź po 0,2 s)
8121       zawieszona (nigdy nie odpowiada)
8122       błąd HTTP 500
8123       HTML zamiast JSON-u
8124       nic nie nasłuchuje
8125       odpowiedź 2 MB (do zadania dodatkowego fetch_limited)
"""
import asyncio
import json
import random

HOST = "127.0.0.1"
ON_LISTS = {
    "198.51.100.23": {3, 8, 14, 20},
    "203.0.113.77": {2, 5, 7, 11, 13, 17, 19},
}


def lists():
    rng = random.Random(10)
    result = {}
    for number in range(1, 21):
        addresses = {f"192.0.2.{rng.randint(1, 254)}" for _ in range(25)}
        addresses |= {f"203.0.113.{rng.randint(100, 254)}" for _ in range(5)}
        for address, where in ON_LISTS.items():
            if number in where:
                addresses.add(address)
        result[number] = {"source": f"lista-{number:02d}",
                          "addresses": sorted(addresses)}
    return result


def response(status, reason, body, kind="application/json"):
    data = body.encode("utf-8")
    head = (f"HTTP/1.0 {status} {reason}\r\nContent-Type: {kind}\r\n"
            f"Content-Length: {len(data)}\r\nConnection: close\r\n\r\n")
    return head.encode("ascii") + data


def handler(kind, payload=None):
    async def handle(reader, writer):
        try:
            await reader.readuntil(b"\r\n\r\n")
            if kind == "hang":
                await asyncio.sleep(3600)
            await asyncio.sleep(0.2)
            if kind == "list":
                writer.write(response(200, "OK", json.dumps(payload)))
            elif kind == "error":
                writer.write(response(500, "Internal Server Error",
                                      '{"error": "awaria"}'))
            elif kind == "html":
                writer.write(response(200, "OK", "<html><body>Strona "
                                      "w budowie</body></html>", "text/html"))
            elif kind == "big":
                writer.write(response(200, "OK", json.dumps(
                    {"source": "duza", "addresses": ["x" * 1000] * 2000})))
            await writer.drain()
        except (ConnectionError, asyncio.IncompleteReadError):
            pass
        finally:
            writer.close()
    return handle


async def main():
    servers = []
    for number, payload in lists().items():
        servers.append(await asyncio.start_server(
            handler("list", payload), HOST, 8100 + number))
    for port, kind in ((8121, "hang"), (8122, "error"), (8123, "html"),
                       (8125, "big")):
        servers.append(await asyncio.start_server(handler(kind), HOST, port))
    print("usługi działają na 127.0.0.1: 8101–8120 listy adresów, 8121 "
          "zawieszona, 8122 błąd HTTP 500, 8123 HTML zamiast JSON-u; "
          "8124 nie działa", flush=True)
    print("zatrzymanie: Ctrl+C", flush=True)
    await asyncio.gather(*(s.serve_forever() for s in servers))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
