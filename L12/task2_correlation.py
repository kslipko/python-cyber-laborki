"""Zadanie 2: udane logowanie po serii nieudanych prób + dane zapory."""
import pandas as pd

from task1_load import load_auth, load_firewall

FAILED = ("nieudane logowanie", "nieistniejace konto")


def summary(auth):
    """Ranking adresów: address, failed, users, accepted.

    failed - liczba nieudanych prób, users - liczba różnych kont w tych
    próbach, accepted - czy z adresu było udane logowanie. Tylko adresy
    z co najmniej jedną nieudaną próbą; malejąco według failed, potem adres.
    """
    failed = auth[auth["category"].isin(FAILED)]
    accepted = set(auth.loc[auth["category"] == "udane logowanie", "address"])
    table = (failed.groupby("address")
                   .agg(failed=("user", "size"), users=("user", "nunique"))
                   .reset_index())
    table["accepted"] = table["address"].isin(accepted)
    return (table.sort_values(["failed", "address"], ascending=[False, True])
                 .reset_index(drop=True)[["address", "failed", "users", "accepted"]])


def series(auth, threshold=5, window="30min"):
    """Udane logowania poprzedzone w oknie window >= threshold nieudanymi
    próbami z tego samego adresu.

    Kolumny: address, user, timestamp (udanego logowania), attempts, first
    (czas pierwszej próby w oknie). Okno: [timestamp - window, timestamp).
    """
    span = pd.Timedelta(window)
    failed = auth[auth["category"].isin(FAILED)]
    rows = []
    for login in auth[auth["category"] == "udane logowanie"].itertuples():
        before = failed[(failed["address"] == login.address)
                        & (failed["timestamp"] >= login.timestamp - span)
                        & (failed["timestamp"] < login.timestamp)]
        if len(before) >= threshold:
            rows.append((login.address, login.user, login.timestamp,
                         len(before), before["timestamp"].min()))
    table = pd.DataFrame(rows, columns=["address", "user", "timestamp",
                                        "attempts", "first"])
    return table.sort_values("timestamp", kind="stable").reset_index(drop=True)


def with_firewall(candidates, firewall, window="1h"):
    """Kopia candidates z kolumnami connections i ports z zapory.

    connections - wpisy zapory z adresu kandydata w oknie window przed
    logowaniem, razem z chwilą logowania; ports - różne porty docelowe.
    """
    span = pd.Timedelta(window)
    result = candidates.copy()
    connections, ports = [], []
    for row in candidates.itertuples():
        rows = firewall[(firewall["source"] == row.address)
                        & (firewall["timestamp"] >= row.timestamp - span)
                        & (firewall["timestamp"] <= row.timestamp)]
        connections.append(len(rows))
        ports.append(rows["target_port"].nunique())
    result["connections"] = pd.Series(connections, index=result.index, dtype=int)
    result["ports"] = pd.Series(ports, index=result.index, dtype=int)
    return result


def main():
    """Gotowa część (odtworzona)."""
    auth = load_auth("data/auth.log", 2026)
    firewall = load_firewall("data/firewall.csv")
    candidates = series(auth)
    print("Udane logowania po serii nieudanych prób (próg 5, okno 30 min):")
    print(candidates.to_string(index=False))
    print("To samo z danymi zapory z godziny przed logowaniem:")
    print(with_firewall(candidates, firewall).to_string(index=False))
    ranking = summary(auth)
    print(f"Ranking nieudanych prób: {len(ranking)} adresów, najwięcej "
          f"{ranking['failed'].max()} z jednego adresu;")
    row = ranking[ranking["address"] == "203.0.113.77"].iloc[0]
    print(f"203.0.113.77: {row['failed']} prób na {row['users']} konta, "
          f"udane logowanie: {row['accepted']}; adresów z większą liczbą prób: "
          f"{(ranking['failed'] > row['failed']).sum()}")


if __name__ == "__main__":
    main()
