import tkinter as tk
from tkinter import ttk

class MZfogyasztasApp:
    def __init__(self,root):
        root.title("Napi autófogyasztás-napló")
        root.geometry("880x530")

        tartalom = ttk.Frame(root)
        tartalom.pack(side="top",fill="x")

        ttk.Label(tartalom, text="Napi autófogyasztás-napló ").pack(anchor="w")
        ttk.Button(tartalom, text="Kilépés", command=root.destroy).pack(anchor="w", pady=(12,0)

        )

if __name__ == "__main__":
    root = tk.Tk()
    app = MZfogyasztasApp(root)
    root.mainloop()
