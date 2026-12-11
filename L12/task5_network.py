"""Zadanie 5: biblioteki sieciowe i usługa reputacji - tylko 127.0.0.1."""
import ipaddress
import os
import socket
import sys
import time

import requests

import pcap_reader

SYN_ACK = 0x12
INTERNAL = [ipaddress.ip_network(n) for n in
            ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")]


def is_internal(address):
    """Gotowa część (odtworzona): adres z sieci prywatnej RFC 1918 lub pętli."""
    ip = ipaddress.ip_address(address)
    return any(ip in network for network in INTERNAL)


def local_only(host):
    """ValueError, jeśli host nie jest pętlą zwrotną (127.0.0.0/8, ::1)
    ani nazwą localhost. Inne nazwy (nie adresy) też są odrzucane."""
    if host == "localhost":
        return
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        raise ValueError(f"tylko adresy pętli zwrotnej, nie nazwy: {host!r}") from None
    if not ip.is_loopback:
        raise ValueError(f"adres spoza pętli zwrotnej: {host}")


def availability(ports, host="127.0.0.1", limit=0.5):
    """Słownik port -> czy usługa przyjmuje połączenie TCP (limit w s)."""
    local_only(host)
    result = {}
    for port in ports:
        try:
            with socket.create_connection((host, port), timeout=limit):
                result[port] = True
        except OSError:
            result[port] = False
    return result


def server_header(port, host="127.0.0.1"):
    """Wartość nagłówka Server z odpowiedzi na HEAD / (biblioteka requests)."""
    local_only(host)
    response = requests.head(f"http://{host}:{port}/", timeout=3)
    return response.headers.get("Server")


def pcap_responses(path, address):
    """Posortowane pary (adres serwera, port), z których przyszło SYN-ACK
    do address. Używa scapy, a bez niej czytnika pcap_reader."""
    found = set()
    try:
        from scapy.all import IP, TCP, rdpcap
    except ImportError:
        for p in pcap_reader.read(path):
            if p["dst"] == address and p["flags"] & 0x3F == SYN_ACK:
                found.add((p["src"], p["sport"]))
        pcap_responses.reader = "pcap_reader"
    else:
        for packet in rdpcap(path):
            if IP in packet and TCP in packet and packet[IP].dst == address \
                    and int(packet[TCP].flags) & 0x3F == SYN_ACK:
                found.add((packet[IP].src, int(packet[TCP].sport)))
        pcap_responses.reader = "scapy"
    return sorted(found)


def reputation(addresses, key, port=8765, host="127.0.0.1"):
    """Słownik adres -> ocena z usługi reputacji (klucz w X-API-Key).

    Adres wewnętrzny nie jest wysyłany ("wewnętrzny"); każdy adres jest
    sprawdzany raz; przy 429 czeka Retry-After sekund i ponawia; przy 401
    zgłasza PermissionError.
    """
    local_only(host)
    result = {}
    with requests.Session() as session:
        for address in addresses:
            if address in result:
                continue
            if is_internal(address):
                result[address] = "wewnętrzny"
                continue
            while True:
                response = session.get(f"http://{host}:{port}/v1/ip/{address}",
                                       headers={"X-API-Key": key}, timeout=5)
                if response.status_code == 429:
                    time.sleep(float(response.headers.get("Retry-After", 1)))
                    continue
                if response.status_code == 401:
                    raise PermissionError("usługa reputacji odrzuciła klucz API")
                response.raise_for_status()
                result[address] = response.json()["verdict"]
                break
    return result


ADDRESSES = ["203.0.113.77", "198.51.100.23", "192.168.4.17", "198.51.100.40",
             "192.0.2.10", "203.0.113.77", "203.0.113.20", "198.51.100.47"]


def main():
    """Gotowa część (odtworzona)."""
    print("GRANICA: wszystkie zapytania tylko do usług na 127.0.0.1 tej maszyny.")
    print("dostępność:", availability([8080, 8765, 8022]))
    print("nagłówek Server na 8080:", server_header(8080))
    print("porty, które odpowiedziały 203.0.113.77 w zrzucie:",
          pcap_responses("data/capture.pcap", "203.0.113.77"))
    print("czytnik:", pcap_responses.reader)
    key = os.environ.get("A34_API_KEY")
    if not key:
        sys.exit("brak zmiennej A34_API_KEY (export A34_API_KEY=...)")
    start = time.perf_counter()
    print("reputacja:", reputation(ADDRESSES, key))
    print(f"czas: {time.perf_counter() - start:.1f} s")


if __name__ == "__main__":
    main()
