"""Zadanie 3: upraszczanie warunków prawami De Morgana.

Pięć reguł "tak, jak przyszło do głowy" (odtworzone; oryginału nie było)
oraz ich wersje uproszczone: jeden return, not tylko przed nazwą zmiennej.
"""


# --- reguły pierwotne (gotowe, nie zmieniać) ---------------------------------

def deny(logged_in, owner):
    """Odmowa dostępu do konta: każdy poza zalogowanym właścicielem."""
    if logged_in and owner:
        return False
    else:
        return True


def allow(vpn, internal, blocked):
    """Dostęp z VPN albo z sieci wewnętrznej, o ile adres nie jest zablokowany."""
    return not (not (vpn or internal) or blocked)


def block(many_failures, external, whitelisted):
    """Blokada adresu: wiele błędów z zewnątrz, chyba że adres jest na białej liście."""
    return not (not (many_failures and external or whitelisted)) and not whitelisted


def alert(root, external, night):
    """Alarm: logowanie na root albo z zewnątrz, w nocy."""
    return not (not root and not external) and not (not night)


def warning(account_active, password_old, mfa_enabled):
    """Ostrzeżenie: aktywne konto ze starym hasłem albo bez MFA."""
    return not (not account_active or not password_old) or \
        not (not account_active or mfa_enabled)


# --- wersje uproszczone -------------------------------------------------------

def simple_deny(logged_in, owner):
    return not logged_in or not owner


def simple_allow(vpn, internal, blocked):
    return (vpn or internal) and not blocked


def simple_block(many_failures, external, whitelisted):
    return many_failures and external and not whitelisted


def simple_alert(root, external, night):
    return (root or external) and night


def simple_warning(account_active, password_old, mfa_enabled):
    # (a and p) or (a and not m)  ->  a and (p or not m): każda zmienna raz
    return account_active and (password_old or not mfa_enabled)
