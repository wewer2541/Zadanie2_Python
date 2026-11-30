# Zadanie 2 – Python: elektrický výkon P = U · I

Aplikácia vygeneruje pole náhodných napätí, zoradí ho, vypočíta štatistiku
a pre každú hodnotu vypočíta výkon. Vzorec je rovnaký ako v Zadaní 1 (Mendix).

| Bod zadania | Riešenie |
|---|---|
| 1. Pole vstupných hodnôt | 50 až 500 náhodných napätí U od 1 do 24 V |
| 2. Práca s poľom | zoradenie (vzostupne, zostupne), minimum, maximum, priemer, medián |
| 3. Výpočet | P = U · I pre každú hodnotu poľa |
| 4. Graf a GUI | Tkinter + matplotlib: pôvodné aj vypočítané hodnoty v jednom grafe, výpočet pre ľubovoľné číslo |

## Súbory

- `main.py` – grafické rozhranie a graf
- `vypocty.py` – generovanie poľa, zoradenie, štatistika, vzorec, kontrola vstupov

## Spustenie

Potrebný je Python 3.11 alebo novší s podporou Tkinter.

```bash
pip install -r requirements.txt
python main.py
```

## Spustenie bez Pythonu (.exe)

Hotový súbor `Vykon.exe` pre Windows je na stránke repozitára v časti **Releases**.
Zostavuje ho automaticky GitHub Actions (`.github/workflows/build-exe.yml`).

Ručné zostavenie na počítači s Windows:

```bash
pip install -r requirements.txt pyinstaller
pyinstaller --noconfirm --clean --onefile --windowed --name Vykon main.py
```
