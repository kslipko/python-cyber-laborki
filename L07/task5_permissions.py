"""Zadanie 5: uprawnienia ósemkowo <-> słownie."""

LETTERS = "rwx"
OCTAL_DIGITS = "01234567"


def to_symbolic(octal):
    """Zamienia trzy cyfry ósemkowe na zapis rwx.

    >>> to_symbolic("755"), to_symbolic("640"), to_symbolic("421")
    ('rwxr-xr-x', 'rw-r-----', 'r---w---x')
    """
    if (not isinstance(octal, str) or len(octal) != 3
            or any(c not in OCTAL_DIGITS for c in octal)):
        raise ValueError(f"niepoprawny zapis ósemkowy: {octal!r}")
    result = ""
    for digit in octal:
        value = int(digit)
        for bit, letter in zip((4, 2, 1), LETTERS):
            result += letter if value & bit else "-"
    return result


def to_octal(symbolic):
    """Zamienia zapis rwx (9 znaków) na trzy cyfry ósemkowe.

    >>> to_octal("rwxr-xr-x"), to_octal("rw-r-----")
    ('755', '640')
    """
    if not isinstance(symbolic, str) or len(symbolic) != 9:
        raise ValueError(f"niepoprawny zapis słowny: {symbolic!r}")
    digits = ""
    for start in range(0, 9, 3):
        value = 0
        for offset, (bit, letter) in enumerate(zip((4, 2, 1), LETTERS)):
            char = symbolic[start + offset]
            if char == letter:
                value += bit
            elif char != "-":
                raise ValueError(f"niepoprawny znak {char!r} w {symbolic!r}")
        digits += str(value)
    return digits


def to_symbolic_special(octal):
    """Zapis czterocyfrowy z bitami setuid (4), setgid (2) i sticky (1).

    >>> [to_symbolic_special(x) for x in ("4755", "2750", "1777", "4644")]
    ['rwsr-xr-x', 'rwxr-s---', 'rwxrwxrwt', 'rwSr--r--']
    """
    if (not isinstance(octal, str) or len(octal) != 4
            or any(c not in OCTAL_DIGITS for c in octal)):
        raise ValueError(f"niepoprawny zapis ósemkowy: {octal!r}")
    special = int(octal[0])
    chars = list(to_symbolic(octal[1:]))
    for bit, position, lower in ((4, 2, "s"), (2, 5, "s"), (1, 8, "t")):
        if special & bit:
            chars[position] = lower if chars[position] == "x" else lower.upper()
    return "".join(chars)
