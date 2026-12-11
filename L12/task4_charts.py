"""Zadanie 4: rozkład godzinowy i mapa dzień tygodnia x godzina."""
import pandas as pd

from task1_load import load_auth


def hourly_distribution(auth, category):
    """Lista 24 liczb: wpisy kategorii category w godzinach 0-23."""
    hours = auth.loc[auth["category"] == category, "timestamp"].dt.hour
    counts = hours.value_counts().reindex(range(24), fill_value=0)
    return [int(n) for n in counts]


def heatmap(auth, category):
    """Tabela 7 x 24: wiersze dni tygodnia (0 = poniedziałek), kolumny
    godziny 0-23, wartości liczby wpisów kategorii category (puste = 0)."""
    stamps = auth.loc[auth["category"] == category, "timestamp"]
    table = pd.crosstab(stamps.dt.day_of_week, stamps.dt.hour)
    return (table.reindex(index=range(7), columns=range(24), fill_value=0)
                 .astype(int).rename_axis(index=None, columns=None))


def text_chart(values, width=40):
    """Gotowa część (odtworzona): wykres słupkowy w terminalu."""
    top = max(values) or 1
    return [f"{hour:02d} {'#' * round(v / top * width):<{width}} {v}"
            for hour, v in enumerate(values)]


def save_map(grid, file, title):
    """Zapisuje mapę grid (7 x 24) do pliku PNG file z tytułem title."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    days = ["pon", "wt", "śr", "czw", "pt", "sob", "nd"]
    figure, axes = plt.subplots(figsize=(12, 4))
    image = axes.imshow(grid.values, aspect="auto", cmap="Blues")
    axes.set_xticks(range(24), [f"{h:02d}" for h in range(24)])
    axes.set_yticks(range(7), days)
    axes.set_xlabel("godzina (czas lokalny serwera)")
    axes.set_title(title)
    for (row, column), value in pd.DataFrame(grid.values).stack().items():
        if value:
            axes.text(column, row, str(value), ha="center", va="center",
                      fontsize=7, color="white" if value > grid.values.max() / 2 else "black")
    figure.colorbar(image, ax=axes, label="liczba wpisów")
    figure.tight_layout()
    figure.savefig(file, dpi=120)
    plt.close(figure)


def main():
    """Gotowa część (odtworzona)."""
    auth = load_auth("data/auth.log", 2026)
    print("Nieudane logowania na istniejące konta w godzinach doby:")
    for row in text_chart(hourly_distribution(auth, "nieudane logowanie")):
        print(row)
    print()
    print("Udane logowania: dzień tygodnia (0 = pon) x godzina:")
    grid = heatmap(auth, "udane logowanie")
    print(grid.to_string())
    save_map(grid, "wyniki/mapa_udanych_logowan.png",
             "Udane logowania, 9-15 listopada 2026")
    print("zapisano wyniki/mapa_udanych_logowan.png")


if __name__ == "__main__":
    main()
