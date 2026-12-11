"""Zadanie 4: test równoważności dwóch funkcji logicznych."""
import inspect
import itertools

import task3_conditions as rules


def _arity(function):
    return len(inspect.signature(function).parameters)


def diffs(f, g, n=None):
    """Kombinacje wejść (kolejność itertools.product), dla których f != g.

    Gdy n nie jest podane, liczba argumentów pochodzi z sygnatury f;
    funkcje o różnej liczbie argumentów to ValueError.

    >>> diffs(lambda a, b: a and b, lambda a, b: b and a, 2)
    []
    >>> diffs(lambda a, b: not (a and b), lambda a, b: not a and not b, 2)
    [(True, False), (False, True)]
    """
    if n is None:
        n = _arity(f)
        if _arity(g) != n:
            raise ValueError("funkcje mają różną liczbę argumentów")
    return [combination
            for combination in itertools.product([True, False], repeat=n)
            if bool(f(*combination)) != bool(g(*combination))]


def description(name, f, g, n=None):
    """Jeden wiersz wyniku porównania."""
    found = diffs(f, g, n)
    total = 2 ** (n if n is not None else _arity(f))
    if not found:
        return f"{name}: równoważne we wszystkich {total} kombinacjach"
    listing = ", ".join(str(c) for c in found)
    return f"{name}: RÓŻNE w {len(found)} z {total} kombinacji: {listing}"


def colleague_deny(logged_in, owner):
    """Uproszczenie kolegi: sprawdzone tylko na (True, True) i (False, False)."""
    return not logged_in and not owner


def main():
    """Gotowa część (odtworzona)."""
    for name in ("deny", "allow", "block", "alert", "warning"):
        original = getattr(rules, name)
        simple = getattr(rules, "simple_" + name)
        print(description(name, original, simple, _arity(original)))
    print(description("colleague_deny", rules.deny, colleague_deny, 2))


if __name__ == "__main__":
    main()
