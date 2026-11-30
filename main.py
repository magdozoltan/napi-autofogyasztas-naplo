import tkinter as tk
from math import isfinite
from tkinter import messagebox, ttk


class MZFogyasztasApp:
    def __init__(self, root):
        self.root = root
        root.title("Napi autófogyasztás-napló")
        root.geometry("880x530")

        tartalom = ttk.Frame(root, padding=16)
        tartalom.pack(fill="both", expand=True)

        urlap = ttk.LabelFrame(tartalom, text="Út adatai", padding=12)
        urlap.pack(fill="x")
        urlap.columnconfigure(1, weight=1)

        self.mezok = []
        for sor, cimke in enumerate((
            "Megtett út (km)",
            "Induló hatótáv (km)",
            "Érkezési hatótáv (km)",
        )):
            ttk.Label(urlap, text=cimke).grid(
                row=sor, column=0, sticky="w", padx=(0, 12), pady=4
            )
            mezo = ttk.Entry(urlap)
            mezo.grid(row=sor, column=1, sticky="ew", pady=4)
            self.mezok.append(mezo)

        gombok = ttk.Frame(tartalom)
        gombok.pack(anchor="w", pady=12)

        ttk.Button(gombok, text="Számítás", command=self.szamitas).pack(side="left")
        ttk.Button(gombok, text="Kilépés", command=root.destroy).pack(
            side="left", padx=(8, 0)
        )

        self.eredmeny = tk.StringVar()
        ttk.Label(tartalom, textvariable=self.eredmeny).pack(anchor="w")
        self.mezok[0].focus_set()

    def szamitas(self):
        self.eredmeny.set("")

        try:
            km, indulo, erkezesi = [
                float(mezo.get().strip().replace(",", ".")) for mezo in self.mezok
            ]

            if not all(isfinite(ertek) for ertek in (km, indulo, erkezesi)):
                raise ValueError
            if km <= 0 or indulo < 0 or erkezesi < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Érvénytelen adat",
                "A megtett út legyen pozitív szám. A két hatótávhoz nullát vagy pozitív számot adj meg.",
                parent=self.root,
            )
            return

        hatotavvaltozas = erkezesi - indulo
        ut_szoveg = f"{km:.2f}".replace(".", ",")
        valtozas_szoveg = f"{hatotavvaltozas:.2f}".replace(".", ",")
        self.eredmeny.set(
            f"Megtett út: {ut_szoveg} km | Hatótávváltozás: {valtozas_szoveg} km"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = MZFogyasztasApp(root)
    root.mainloop()