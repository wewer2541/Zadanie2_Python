"""Zadanie 2 – Python: grafické rozhranie (Tkinter) a graf (matplotlib).

Spustenie:  python main.py
"""

import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import vypocty as v

FARBA_U = "#2a78d6"      # pôvodné hodnoty (napätie)
FARBA_P = "#eb6834"      # vypočítané hodnoty (výkon)
POZADIE = "#f4f4f2"
PLOCHA = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_SEDY = "#52514e"
MRIEZKA = "#e1e0d9"


class Aplikacia(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Elektrický výkon P = U · I – Zadanie 2 (Python)")
        self.geometry("1120x720")
        self.configure(bg=POZADIE)

        self.napatia = []        # pole v poradí, v akom bolo vygenerované
        self.zobrazene = []      # to isté pole tak, ako je práve zobrazené
        self.vykony = []         # vypočítané hodnoty k poľu zobrazene
        self.poradie = "povodne"  # povodne / vzostupne / zostupne
        self.prud = 2.5

        self._nastav_styl()
        self._vytvor_panel()
        self._vytvor_vystup()
        self.generuj()

        # okno sa nedá zmenšiť tak, aby sa ľavý panel orezal
        self.update_idletasks()
        self.minsize(980, self.winfo_reqheight())

    # ------------------------------------------------------------ vzhľad

    def _nastav_styl(self):
        styl = ttk.Style(self)
        styl.theme_use("clam")   # rovnaký vzhľad na Windows aj macOS
        styl.configure(".", background=POZADIE, foreground=TEXT)
        styl.configure("TLabelframe.Label", font=("TkDefaultFont", 12, "bold"))
        styl.configure("Vysledok.TLabel", font=("TkDefaultFont", 15, "bold"))
        styl.configure("Sedy.TLabel", foreground=TEXT_SEDY)
        styl.configure("TEntry", fieldbackground="white")
        styl.configure("Treeview", background="white",
                       fieldbackground="white", foreground=TEXT)

    def _vytvor_panel(self):
        panel = ttk.Frame(self, padding=12)
        panel.pack(side="left", fill="y")

        # --- 1. vstupné hodnoty
        ram = ttk.LabelFrame(panel, text="1. Vstupné hodnoty", padding=10)
        ram.pack(fill="x", pady=(0, 10))
        ram.columnconfigure(1, weight=1)
        self.vstup_pocet = self._pole(
            ram, 0, f"Počet hodnôt (min. {v.MIN_POCET})", str(v.MIN_POCET))
        ttk.Button(ram, text="Generovať hodnoty", command=self.generuj).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))

        # --- 2. práca s poľom
        ram = ttk.LabelFrame(panel, text="2. Zoradenie a štatistika poľa", padding=10)
        ram.pack(fill="x", pady=(0, 10))
        tlacidla = ttk.Frame(ram)
        tlacidla.pack(fill="x")
        tlacidla.columnconfigure((0, 1), weight=1, uniform="tlacidla")
        ttk.Button(tlacidla, text="Vzostupne",
                   command=lambda: self.zmen_poradie("vzostupne")
                   ).grid(row=0, column=0, sticky="ew", padx=(0, 2))
        ttk.Button(tlacidla, text="Zostupne",
                   command=lambda: self.zmen_poradie("zostupne")
                   ).grid(row=0, column=1, sticky="ew", padx=(2, 0))
        ttk.Button(tlacidla, text="Pôvodné poradie",
                   command=lambda: self.zmen_poradie("povodne")
                   ).grid(row=1, column=0, columnspan=2, sticky="ew", pady=(3, 0))

        tabulka = ttk.Frame(ram)
        tabulka.pack(fill="x", pady=(8, 0))
        for stlpec, text in enumerate(("", "U (V)", "P (W)")):
            tabulka.columnconfigure(stlpec, weight=1)
            ttk.Label(tabulka, text=text, style="Sedy.TLabel").grid(
                row=0, column=stlpec, sticky="w" if stlpec == 0 else "e")
        self.popisy_stat = {}
        for riadok, nazov in enumerate(
                ("Minimum", "Maximum", "Priemer", "Medián"), start=1):
            ttk.Label(tabulka, text=nazov).grid(row=riadok, column=0, sticky="w")
            popis_u = ttk.Label(tabulka)
            popis_u.grid(row=riadok, column=1, sticky="e")
            popis_p = ttk.Label(tabulka)
            popis_p.grid(row=riadok, column=2, sticky="e")
            self.popisy_stat[nazov] = (popis_u, popis_p)

        # --- 3. výpočet nad celým poľom
        ram = ttk.LabelFrame(panel, text="3. Výpočet poľa: P = U · I", padding=10)
        ram.pack(fill="x", pady=(0, 10))
        ram.columnconfigure(1, weight=1)
        self.vstup_prud = self._pole(
            ram, 0, "Prúd I (A)", v.format_cisla(self.prud))
        self.vstup_prud.bind("<Return>", lambda _: self.prepocitaj())
        ttk.Button(ram, text="Prepočítať pole", command=self.prepocitaj).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(6, 0))

        # --- 4. výpočet pre ľubovoľné číslo
        ram = ttk.LabelFrame(
            panel, text="4. Výpočet pre ľubovoľné číslo", padding=10)
        ram.pack(fill="x")
        ram.columnconfigure(1, weight=1)
        self.vstup_u = self._pole(ram, 0, "Napätie U (V)", "")
        self.vstup_i = self._pole(ram, 1, "Prúd I (A)", "")
        for pole in (self.vstup_u, self.vstup_i):
            pole.bind("<Return>", lambda _: self.vypocitaj_jedno())
        ttk.Button(ram, text="Vypočítať", command=self.vypocitaj_jedno).grid(
            row=2, column=0, columnspan=2, sticky="ew", pady=(6, 6))
        self.popis_vysledok = ttk.Label(
            ram, text="P = –", style="Vysledok.TLabel")
        self.popis_vysledok.grid(row=3, column=0, columnspan=2, sticky="w")

    @staticmethod
    def _pole(rodic, riadok, popis, hodnota):
        """Vytvorí dvojicu popis (label) + vstupné pole (entry)."""
        ttk.Label(rodic, text=popis).grid(
            row=riadok, column=0, sticky="w", pady=2)
        pole = ttk.Entry(rodic, width=10, justify="right")
        pole.insert(0, hodnota)
        pole.grid(row=riadok, column=1, sticky="e", padx=(10, 0), pady=2)
        return pole

    def _vytvor_vystup(self):
        zalozky = ttk.Notebook(self)
        zalozky.pack(side="right", fill="both", expand=True,
                     padx=(0, 12), pady=12)

        # záložka s grafom
        self.obrazok = Figure(facecolor=PLOCHA, layout="constrained")
        self.osi = self.obrazok.add_subplot()
        self.platno = FigureCanvasTkAgg(self.obrazok, master=zalozky)
        self.platno.mpl_connect("motion_notify_event", self._ukaz_hodnotu)
        self.platno.mpl_connect("axes_leave_event", self._skry_hodnotu)
        zalozky.add(self.platno.get_tk_widget(), text="Graf")

        # záložka s tabuľkou hodnôt
        ram = ttk.Frame(zalozky)
        self.tabulka = ttk.Treeview(
            ram, columns=("n", "u", "p"), show="headings")
        for stlpec, text in (("n", "Č."), ("u", "Napätie U (V)"),
                             ("p", "Výkon P (W)")):
            self.tabulka.heading(stlpec, text=text, anchor="e")
            self.tabulka.column(stlpec, anchor="e", width=120)
        posuvnik = ttk.Scrollbar(ram, command=self.tabulka.yview)
        self.tabulka.configure(yscrollcommand=posuvnik.set)
        posuvnik.pack(side="right", fill="y")
        self.tabulka.pack(side="left", fill="both", expand=True)
        zalozky.add(ram, text="Tabuľka hodnôt")

    # ------------------------------------------------------------ akcie

    def generuj(self):
        try:
            pocet = v.nacitaj_pocet(self.vstup_pocet.get())
            self.napatia = v.generuj_napatia(pocet)
        except ValueError as chyba:
            messagebox.showerror("Chybný vstup", str(chyba))
            return
        self.poradie = "povodne"
        self.obnov()

    def zmen_poradie(self, poradie):
        self.poradie = poradie
        self.obnov()

    def prepocitaj(self):
        try:
            prud = v.nacitaj_kladne(self.vstup_prud.get(), "Prúd I")
            v.vykon_pola(self.napatia, prud)   # overí, či sa dá vypočítať
        except ValueError as chyba:
            messagebox.showerror("Chybný vstup", str(chyba))
            return
        self.prud = prud
        self.obnov()

    def vypocitaj_jedno(self):
        try:
            napatie = v.nacitaj_cislo(self.vstup_u.get(), "Napätie U")
            prud = v.nacitaj_cislo(self.vstup_i.get(), "Prúd I")
            vysledok = v.vykon(napatie, prud)
        except ValueError as chyba:
            self.popis_vysledok.config(text="P = –")
            messagebox.showerror("Chybný vstup", str(chyba))
            return
        self.popis_vysledok.config(text=f"P = {v.format_cisla(vysledok)} W")

    # ------------------------------------------------------------ výstup

    def obnov(self):
        """Prepočíta pole a obnoví štatistiku, graf aj tabuľku."""
        if self.poradie == "povodne":
            self.zobrazene = list(self.napatia)
        else:
            self.zobrazene = v.zorad(
                self.napatia, zostupne=self.poradie == "zostupne")
        self.vykony = v.vykon_pola(self.zobrazene, self.prud)

        stat_u = v.statistika(self.zobrazene)
        stat_p = v.statistika(self.vykony)
        for nazov, (popis_u, popis_p) in self.popisy_stat.items():
            popis_u.config(text=v.format_cisla(stat_u[nazov]))
            popis_p.config(text=v.format_cisla(stat_p[nazov]))

        self._kresli_graf()

        self.tabulka.delete(*self.tabulka.get_children())
        for n, (u, p) in enumerate(zip(self.zobrazene, self.vykony), start=1):
            self.tabulka.insert("", "end", values=(
                n, v.format_cisla(u), v.format_cisla(p)))

    def _kresli_graf(self):
        osi = self.osi
        osi.clear()
        osi.set_facecolor(PLOCHA)
        x = range(1, len(self.zobrazene) + 1)
        for hodnoty, farba, znacka, popis in (
                (self.zobrazene, FARBA_U, "o", "Pôvodné hodnoty: napätie U (V)"),
                (self.vykony, FARBA_P, "s", "Vypočítané hodnoty: výkon P (W)")):
            osi.plot(x, hodnoty, color=farba, linewidth=1.5, marker=znacka,
                     markersize=5, markeredgecolor=PLOCHA,
                     markeredgewidth=0.7, label=popis)

        osi.set_title(
            f"Napätie a výkon pri prúde I = {v.format_cisla(self.prud)} A",
            loc="left", color=TEXT, fontsize=13, fontweight="bold", pad=36)
        osi.set_xlabel("Poradie hodnoty v poli", color=TEXT_SEDY)
        osi.set_ylabel("Hodnota – U (V), P (W)", color=TEXT_SEDY)
        osi.set_ylim(bottom=0)
        osi.grid(axis="y", color=MRIEZKA, linewidth=0.8)
        osi.set_axisbelow(True)
        osi.tick_params(colors=TEXT_SEDY, length=0)
        for strana in ("top", "right", "left"):
            osi.spines[strana].set_visible(False)
        osi.spines["bottom"].set_color("#c3c2b7")
        osi.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncols=2,
                   frameon=False, labelcolor=TEXT, borderaxespad=0.3,
                   handletextpad=0.6)

        # zvislá čiara a bublina, ktoré sa zobrazia pri pohybe myšou
        self.ciara = osi.axvline(1, color="#898781", linewidth=0.8,
                                 visible=False)
        self.bublina = osi.annotate(
            "", xy=(0, 0), xytext=(10, 0), textcoords="offset points",
            va="top", color=TEXT, fontsize=10, visible=False, zorder=10,
            bbox={"boxstyle": "round,pad=0.5", "fc": "white",
                  "ec": "#c3c2b7"})
        self.bublina.set_in_layout(False)
        self.platno.draw_idle()

    def _ukaz_hodnotu(self, udalost):
        if udalost.inaxes is not self.osi:
            return
        n = min(max(round(udalost.xdata), 1), len(self.zobrazene))
        self.ciara.set_xdata([n, n])
        self.ciara.set_visible(True)
        vpravo = n > len(self.zobrazene) * 0.7
        self.bublina.xy = (n, self.osi.get_ylim()[1])
        self.bublina.set_position((-10 if vpravo else 10, -6))
        self.bublina.set_ha("right" if vpravo else "left")
        self.bublina.set_text(
            f"Hodnota č. {n}\n"
            f"U = {v.format_cisla(self.zobrazene[n - 1])} V\n"
            f"P = {v.format_cisla(self.vykony[n - 1])} W")
        self.bublina.set_visible(True)
        self.platno.draw_idle()

    def _skry_hodnotu(self, _udalost):
        self.ciara.set_visible(False)
        self.bublina.set_visible(False)
        self.platno.draw_idle()


if __name__ == "__main__":
    Aplikacia().mainloop()
