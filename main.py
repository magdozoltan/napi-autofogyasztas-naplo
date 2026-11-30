import sqlite3
import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import messagebox, ttk

from mz_fogyasztas import MZFogyasztasNaplo, mz_statisztika


def mz_szam(mezo, nev):
    try:
        return float(mezo.get().strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"A(z) „{nev}” mezőbe írj be egy számot.") from None


def mz_formaz(ertek):
    if ertek is None:
        return "–"
    return f"{ertek:.2f}".replace(".", ",")


class MZFogyasztasApp:
    def __init__(self, root, naplo):
        self.root = root
        self.naplo = naplo
        self.root.title("Napi autófogyasztás-napló")
        self.root.geometry("880x530")
        self.root.minsize(720, 440)

        tartalom = ttk.Frame(root, padding=16)
        tartalom.pack(fill="both", expand=True)

        urlap = ttk.LabelFrame(tartalom, text="Út rögzítése", padding=12)
        urlap.pack(fill="x", pady=(0, 12))

        mezok = (
            ("Dátum (ÉÉÉÉ-HH-NN)", date.today().isoformat()),
            ("Megtett út (km)", ""),
            ("Induló hatótáv (km)", ""),
            ("Érkezési hatótáv (km)", ""),
            ("Fedélzeti átlag (l/100 km)", ""),
        )
        self.mezok = []
        for oszlop, (cim, alapertelmezes) in enumerate(mezok):
            urlap.columnconfigure(oszlop, weight=1)
            ttk.Label(urlap, text=cim).grid(row=0, column=oszlop, sticky="w", padx=4)
            mezo = ttk.Entry(urlap, width=15)
            mezo.insert(0, alapertelmezes)
            mezo.grid(row=1, column=oszlop, sticky="ew", padx=4, pady=(4, 8))
            self.mezok.append(mezo)

        ttk.Label(urlap, text="A fedélzeti átlag megadása opcionális.").grid(
            row=2, column=0, columnspan=4, sticky="w", padx=4
        )
        ttk.Button(urlap, text="Út mentése", command=self.mentes).grid(
            row=2, column=4, sticky="e", padx=4
        )

        lapok = ttk.Notebook(tartalom)
        lapok.pack(fill="both", expand=True)
        utak_lap = ttk.Frame(lapok, padding=8)
        napok_lap = ttk.Frame(lapok, padding=8)
        lapok.add(utak_lap, text="Rögzített utak")
        lapok.add(napok_lap, text="Napi összesítés")

        self.utak_tabla = self.tabla(utak_lap, (
            "Dátum", "Út (km)", "Kezdő hatótáv (km)", "Záró hatótáv (km)",
            "Változás (km)", "Átlag (l/100 km)", "Becsült liter",
        ))

        ttk.Label(
            napok_lap,
            text="A becsült liter és a napi átlag a fedélzeti átlaggal rögzített utakból készül.",
        ).pack(anchor="w", pady=(0, 8))
        self.statisztika = tk.StringVar()
        ttk.Label(napok_lap, textvariable=self.statisztika).pack(
            side="bottom", anchor="w", pady=(8, 0)
        )
        self.napok_tabla = self.tabla(napok_lap, (
            "Dátum", "Összes út (km)", "Átlagba számított km", "Becsült liter", "Napi átlag (l/100 km)",
        ))

        self.allapot = tk.StringVar()
        ttk.Label(tartalom, textvariable=self.allapot).pack(anchor="w", pady=(8, 0))
        self.frissit()
        self.mezok[1].focus_set()

    def tabla(self, szulo, fejlecek):
        keret = ttk.Frame(szulo)
        keret.pack(fill="both", expand=True)
        oszlopok = tuple(range(len(fejlecek)))
        tabla = ttk.Treeview(keret, columns=oszlopok, show="headings")
        fuggoleges = ttk.Scrollbar(keret, orient="vertical", command=tabla.yview)
        vizszintes = ttk.Scrollbar(keret, orient="horizontal", command=tabla.xview)
        tabla.configure(yscrollcommand=fuggoleges.set, xscrollcommand=vizszintes.set)
        keret.rowconfigure(0, weight=1)
        keret.columnconfigure(0, weight=1)
        tabla.grid(row=0, column=0, sticky="nsew")
        fuggoleges.grid(row=0, column=1, sticky="ns")
        vizszintes.grid(row=1, column=0, sticky="ew")
        for oszlop, fejlec in zip(oszlopok, fejlecek):
            tabla.heading(oszlop, text=fejlec)
            szelesseg = max(90, len(fejlec) * 7 + 12)
            tabla.column(oszlop, anchor="center", width=szelesseg, minwidth=szelesseg)
        return tabla

    def mentes(self):
        datum_mezo, km_mezo, indulo_mezo, erkezesi_mezo, atlag_mezo = self.mezok
        try:
            datum = date.fromisoformat(datum_mezo.get().strip())
        except ValueError:
            messagebox.showwarning("Érvénytelen dátum", "A dátum formátuma például 2026-11-30.", parent=self.root)
            return

        try:
            km = mz_szam(km_mezo, "Megtett út")
            indulo = mz_szam(indulo_mezo, "Induló hatótáv")
            erkezesi = mz_szam(erkezesi_mezo, "Érkezési hatótáv")
            atlag = mz_szam(atlag_mezo, "Fedélzeti átlag") if atlag_mezo.get().strip() else None
            self.naplo.rogzit(datum, km, indulo, erkezesi, atlag)
        except ValueError as hiba:
            messagebox.showwarning("Ellenőrizd a megadott adatokat", str(hiba), parent=self.root)
            return
        except sqlite3.Error as hiba:
            messagebox.showerror("Mentési hiba", str(hiba), parent=self.root)
            return

        for mezo in self.mezok[1:]:
            mezo.delete(0, tk.END)
        self.mezok[1].focus_set()
        self.allapot.set(f"Az út mentve. Hatótávváltozás {mz_formaz(erkezesi - indulo)} km.")
        try:
            self.frissit()
        except sqlite3.Error as hiba:
            messagebox.showerror("A mentés sikerült, a lista frissítése sikertelen", str(hiba), parent=self.root)

    def frissit(self):
        utak = self.naplo.utak()
        napok = self.naplo.napi_osszesites(utak)
        self.utak_tabla.delete(*self.utak_tabla.get_children())
        self.napok_tabla.delete(*self.napok_tabla.get_children())

        for nap, km, indulo, erkezesi, atlag in utak:
            liter = km * (atlag / 100) if atlag is not None else None
            self.utak_tabla.insert("", "end", values=(
                nap, mz_formaz(km), mz_formaz(indulo), mz_formaz(erkezesi),
                mz_formaz(erkezesi - indulo), mz_formaz(atlag), mz_formaz(liter),
            ))

        for nap, km, ismert_km, liter, atlag in napok:
            self.napok_tabla.insert("", "end", values=(
                nap, mz_formaz(km), mz_formaz(ismert_km),
                mz_formaz(liter if atlag is not None else None), mz_formaz(atlag),
            ))

        mutatok = mz_statisztika([nap[4] for nap in napok if nap[4] is not None])
        if mutatok is None:
            self.statisztika.set("A statisztikához legalább egy úthoz adj meg fedélzeti átlagot.")
            return
        atlag, median, szoras = mutatok
        self.statisztika.set(
            f"Napi átlagok (l/100 km)    Átlag {mz_formaz(atlag)}"
            f"    Medián {mz_formaz(median)}    Szórás {mz_formaz(szoras)}"
        )


if __name__ == "__main__":
    root = tk.Tk()
    try:
        naplo = MZFogyasztasNaplo(Path(__file__).with_name("fogyasztas.sqlite3"))
        app = MZFogyasztasApp(root, naplo)
    except sqlite3.Error as hiba:
        root.withdraw()
        messagebox.showerror("Adatbázishiba", str(hiba), parent=root)
        root.destroy()
    else:
        root.mainloop()
