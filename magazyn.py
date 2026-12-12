import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Tworzy początkowy stan magazynu części samochodowych."""
    rng = random.Random(seed)

    nazwy = [
        "Filtr oleju",
        "Filtr powietrza",
        "Klocki hamulcowe przód",
        "Tarcze hamulcowe tył",
        "Świeca zapłonowa",
        "Pasek rozrządu",
        "Akumulator 12V 60Ah",
        "Wycieraczka 600 mm",
    ]

    dane = [{"nazwa": nazwa, "liczba": rng.randint(2, 25)} for nazwa in nazwy]
    return pd.DataFrame(dane)


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dodaje nowy towar do magazynu."""
    nazwa = nazwa.strip()
    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość do przyjęcia musi wynosić co najmniej 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if maska.any():
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + n
    else:
        nowy_wiersz = pd.DataFrame([{"nazwa": nazwa, "liczba": n}])
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru. Zgłasza ValueError przy braku towaru lub zbyt małej ilości."""
    nazwa = nazwa.strip()
    if not nazwa:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Ilość do wydania musi wynosić co najmniej 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if not maska.any():
        raise ValueError(f"Towar '{nazwa}' nie znajduje się w magazynie.")

    aktualny_stan = int(nowy_df.loc[maska, "liczba"].iloc[0])
    if aktualny_stan < n:
        raise ValueError(
            f"Za mało towaru '{nazwa}'. Na stanie: {aktualny_stan}, próba wydania: {n}."
        )

    nowy_df.loc[maska, "liczba"] = aktualny_stan - n
    return nowy_df


def inwentaryzacja(
    df: pd.DataFrame, nazwa: str, stan_rzeczywisty: int
) -> tuple[pd.DataFrame, int]:
    """
    Aktualizuje stan towaru do wartości policzonej na półce.
    Zwraca krotkę: (nowy DataFrame, różnica inwentaryzacyjna).
    Różnica < 0 oznacza niedobór, > 0 nadwyżkę, 0 zgodność.
    """
    nazwa = nazwa.strip()
    if stan_rzeczywisty < 0:
        raise ValueError("Stan rzeczywisty nie może być ujemny.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa

    if not maska.any():
        raise ValueError(f"Towar '{nazwa}' nie znajduje się w magazynie.")

    stan_ksiegowy = int(nowy_df.loc[maska, "liczba"].iloc[0])
    roznica = stan_rzeczywisty - stan_ksiegowy

    nowy_df.loc[maska, "liczba"] = stan_rzeczywisty
    return nowy_df, roznica
