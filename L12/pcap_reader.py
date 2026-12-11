"""Minimalny czytnik plików pcap (Ethernet, IPv4, TCP) bez zewnętrznych bibliotek.

Odtworzony program pomocniczy (oryginału nie było).
"""
import struct

ETHERNET = 1


def read(path):
    """Lista pakietów TCP z pliku pcap path.

    Każdy pakiet to słownik: time (float), src, dst (adresy IPv4 jako tekst),
    sport, dport (porty), flags (bajt flag TCP: 0x02 SYN, 0x10 ACK, 0x04 RST).
    """
    packets = []
    with open(path, "rb") as file:
        header = file.read(24)
        magic = struct.unpack("<I", header[:4])[0]
        order = "<" if magic == 0xA1B2C3D4 else ">"
        linktype = struct.unpack(order + "I", header[20:24])[0]
        if linktype != ETHERNET:
            raise ValueError(f"nieobsługiwany typ łącza: {linktype}")
        while record := file.read(16):
            seconds, micro, length, _ = struct.unpack(order + "IIII", record)
            data = file.read(length)
            if len(data) < 14 + 20 or data[12:14] != b"\x08\x00":
                continue
            ip = data[14:]
            ihl = (ip[0] & 0x0F) * 4
            if ip[9] != 6:                       # tylko TCP
                continue
            tcp = ip[ihl:]
            sport, dport = struct.unpack("!HH", tcp[:4])
            packets.append({
                "time": seconds + micro / 1e6,
                "src": ".".join(str(b) for b in ip[12:16]),
                "dst": ".".join(str(b) for b in ip[16:20]),
                "sport": sport, "dport": dport, "flags": tcp[13],
            })
    return packets
