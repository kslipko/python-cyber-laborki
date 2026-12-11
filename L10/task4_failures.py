"""Zadanie 4: limit czasu, usługi zawieszone i niedostępne."""
import asyncio
import time

from task3_services import fetch

HOST = "127.0.0.1"


async def check(host, port, time_limit=1.0):
    """(state, content) dla jednej usługi; content tylko dla stanu "OK".

    TimeoutError musi być przechwycony przed OSError, bo od Pythona 3.11
    TimeoutError jest podklasą OSError.
    """
    try:
        status, content = await asyncio.wait_for(fetch(host, port), time_limit)
    except TimeoutError:
        return "brak odpowiedzi", None
    except OSError:
        return "niedostępna", None
    except ValueError:
        return "zła odpowiedź", None
    if status != 200:
        return f"błąd HTTP {status}", None
    return "OK", content


async def query(addresses, time_limit=1.0, concurrently=None):
    """[(address, state, content)] dla adresów "host:port", wszystkie naraz.

    concurrently -- największa liczba usług odpytywanych naraz (None: bez
    ograniczenia).
    """
    limit = asyncio.Semaphore(concurrently) if concurrently else None

    async def one(address):
        host, port = address.rsplit(":", 1)
        if limit is None:
            state, content = await check(host, int(port), time_limit)
        else:
            async with limit:
                state, content = await check(host, int(port), time_limit)
        return address, state, content

    return await asyncio.gather(*(one(address) for address in addresses))


def main():
    """Gotowa część (odtworzona)."""
    addresses = [f"{HOST}:{port}" for port in range(8101, 8125)]
    start = time.perf_counter()
    results = asyncio.run(query(addresses, 1.0))
    seconds = time.perf_counter() - start
    good = sum(1 for _, state, _ in results if state == "OK")
    print(f"usług: {len(results)}, czas: {seconds:.2f} s (limit 1.0 s), "
          f"odpowiedziało poprawnie: {good}")
    for address, state, _ in results:
        if state != "OK":
            print(f"  {address}: {state}")


if __name__ == "__main__":
    main()
