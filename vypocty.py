"""Výpočtová časť aplikácie (bez grafického rozhrania).

Vzorec je rovnaký ako v Zadaní 1 (Mendix):  P = U · I
    U – napätie [V], I – prúd [A], P – výkon [W]
"""

import math
import random
import statistics

MIN_POCET = 50      # zadanie vyžaduje minimálne 50 hodnôt
MAX_POCET = 500     # viac bodov by už v grafe nebolo čitateľných
U_MIN = 1.0         # rozsah náhodného napätia [V]
U_MAX = 24.0


def generuj_napatia(pocet):
    """Bod 1: vráti pole náhodných napätí (minimálne 50 hodnôt)."""
    if not MIN_POCET <= pocet <= MAX_POCET:
        raise ValueError(
            f"Počet hodnôt musí byť od {MIN_POCET} do {MAX_POCET}.")
    return [round(random.uniform(U_MIN, U_MAX), 2) for _ in range(pocet)]


def zorad(hodnoty, zostupne=False):
    """Bod 2: vráti nové zoradené pole, pôvodné pole sa nezmení."""
    return sorted(hodnoty, reverse=zostupne)


def statistika(hodnoty):
    """Bod 2: vráti minimum, maximum, priemer a medián poľa."""
    return {
        "Minimum": min(hodnoty),
        "Maximum": max(hodnoty),
        "Priemer": statistics.mean(hodnoty),
        "Medián": statistics.median(hodnoty),
    }


def vykon(napatie, prud):
    """Bod 3: vzorec P = U · I pre jednu hodnotu."""
    vysledok = napatie * prud
    if not math.isfinite(vysledok):
        raise ValueError("Výsledok je príliš veľké číslo.")
    return vysledok


def vykon_pola(napatia, prud):
    """Bod 3: použije vzorec na každú hodnotu v poli."""
    return [vykon(u, prud) for u in napatia]


def nacitaj_cislo(text, nazov):
    """Prevedie text zo vstupného poľa na číslo (povolí čiarku aj bodku)."""
    text = text.strip().replace(",", ".")
    if not text:
        raise ValueError(f"Pole „{nazov}“ je prázdne.")
    try:
        cislo = float(text)
    except ValueError:
        raise ValueError(f"Pole „{nazov}“ musí obsahovať číslo.") from None
    # float() prijme aj texty „nan“ a „inf“, tie však nie sú použiteľné
    if not math.isfinite(cislo):
        raise ValueError(f"Pole „{nazov}“ musí obsahovať číslo.")
    return cislo


def nacitaj_kladne(text, nazov):
    """Ako nacitaj_cislo, ale číslo musí byť väčšie ako 0."""
    cislo = nacitaj_cislo(text, nazov)
    if cislo <= 0:
        raise ValueError(f"Pole „{nazov}“ musí byť väčšie ako 0.")
    return cislo


def nacitaj_pocet(text):
    """Prečíta počet hodnôt – musí to byť celé číslo."""
    cislo = nacitaj_cislo(text, "Počet hodnôt")
    if cislo != int(cislo):
        raise ValueError("Počet hodnôt musí byť celé číslo.")
    return int(cislo)


def format_cisla(cislo):
    """Číslo so slovenskou desatinnou čiarkou, max. 2 desatinné miesta."""
    if cislo != 0 and (abs(cislo) < 0.01 or abs(cislo) >= 1e9):
        return f"{cislo:.4g}".replace(".", ",")
    return f"{cislo:.2f}".rstrip("0").rstrip(".").replace(".", ",")
