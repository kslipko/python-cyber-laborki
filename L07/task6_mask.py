"""Zadanie 6: maska podsieci."""

ASCII_DIGITS = "0123456789"


def _octets(mask):
    parts = mask.split(".") if isinstance(mask, str) else []
    if len(parts) != 4:
        raise ValueError(f"maska musi mieć cztery oktety: {mask!r}")
    values = []
    for part in parts:
        if not part or any(c not in ASCII_DIGITS for c in part):
            raise ValueError(f"oktet nie jest liczbą: {part!r}")
        value = int(part)
        if value > 255:
            raise ValueError(f"oktet poza zakresem 0-255: {value}")
        values.append(value)
    return values


def to_binary(mask):
    """Zapis dwójkowy maski, oktety rozdzielone kropkami.

    >>> to_binary("255.255.255.192")
    '11111111.11111111.11111111.11000000'
    """
    return ".".join(format(value, "08b") for value in _octets(mask))


def prefix_length(mask):
    """Długość prefiksu; maska nieciągła to ValueError.

    >>> prefix_length("255.255.255.0"), prefix_length("255.255.255.192")
    (24, 26)
    >>> prefix_length("0.0.0.0")
    0
    """
    bits = to_binary(mask).replace(".", "")
    if "01" in bits:
        raise ValueError(f"maska nieciągła: {mask}")
    return bits.count("1")


def mask_from_prefix(length):
    """Maska dla prefiksu 0-32.

    >>> mask_from_prefix(26)
    '255.255.255.192'
    """
    if isinstance(length, bool) or not isinstance(length, int) \
            or not 0 <= length <= 32:
        raise ValueError(f"prefiks poza zakresem 0-32: {length!r}")
    bits = "1" * length + "0" * (32 - length)
    return ".".join(str(int(bits[i:i + 8], 2)) for i in range(0, 32, 8))
