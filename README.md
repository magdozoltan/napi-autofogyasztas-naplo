# Napi autófogyasztás-napló

**Készítette:** Magdó Zoltán (HHFYMV)

## Miért ezt a témát választottam?

Az ötletet a Daciánk adta. Az autó kijelzi, hogy a maradék üzemanyaggal várhatóan hány kilométert lehet még megtenni. Arra voltam kíváncsi, mennyit változik ez az érték egy út alatt, és hogyan lehet az utak fogyasztását naponta összesíteni.

## Mit tud a program?

Egy úthoz megadom a dátumot, a megtett kilométert, valamint az induláskor és érkezéskor kijelzett hatótávot. Az **Út mentése** gombbal rögzítem az adatokat, és a program kiírja, mennyit változott a hatótáv.

A kijelzett hatótáv egy becslés, ezért a változásából önmagában nem lehet megmondani, hány liter fogyott. Ha megadom az autó által kijelzett átlagfogyasztást is, a program abból már tud becsült üzemanyag-felhasználást számolni. Például 60 km és 6,5 l/100 km esetén ez 3,9 liter.

A **Napi összesítés** fülön látszik az összes megtett kilométer és az is, hogy ebből mennyihez adtam meg fogyasztási adatot. A napi átlagot az ezekhez az utakhoz tartozó literekből és kilométerekből számolom ki, így egy hosszabb út nagyobb súlyt kap. A fül alján a napi átlagok átlaga, mediánja és szórása is megjelenik.

A program az adatokat a saját mappájában lévő `fogyasztas.sqlite3` fájlba menti. Ez indításkor automatikusan létrejön, és a rögzített utak a következő indításkor is elérhetők.

## Indítás

A futtatáshoz Python 3.10 vagy újabb verzió és Tkinter kell. PyCharmban a `main.py` fájlt indítom el. Windows alatt terminálból is futtatható a projektmappában.

```powershell
py main.py
```

macOS és Linux alatt a parancs `python3 main.py`. A Tkinter meglétét a `python3 -m tkinter` paranccsal lehet ellenőrizni.

## Használt modulok és függvények

| Modul | Mire használtam? |
| --- | --- |
| `tkinter` – tanult modul | A `Tk()` hozza létre a `root` főablakot, a `mainloop()` kezeli az eseményeket, a `StringVar()` pedig a felületen megjelenő szövegeket tárolja. |
| `tkinter.ttk`, `tkinter.messagebox` | A `ttk` elemeiből építettem fel az űrlapot, a gombot, a füleket és a táblázatokat. Az **Út mentése** gomb a `mentes()` metódust hívja meg. A `showwarning()` és a `showerror()` jelzi a hibákat. |
| `statistics` – bemutatandó modul | A `mean()` a napi értékek átlagát, a `median()` a mediánját, a `pstdev()` pedig a teljes sokaság szórását számolja ki. |
| `sqlite3`, `contextlib` | A `connect()`, `execute()` és `fetchall()` segítségével mentem és olvasom vissza az utakat. A `closing()` bezárja az adatbázis-kapcsolatot. |
| `datetime`, `pathlib` | A `date.today()`, a `date.fromisoformat()` és az `isoformat()` kezeli a dátumot. A `Path(__file__).with_name()` jelöli ki az adatbázis helyét. |
| `itertools`, `math` | A `groupby()` dátum szerint csoportosítja az utakat, az `isfinite()` pedig a bevitt számok ellenőrzésében segít. |
| `mz_fogyasztas.py` – saját modul | Az `mz_napi_atlag()` számolja az adott nap fogyasztását. Az `mz_statisztika()` hívja meg a `statistics` modul három függvényét. |

A `main.py`-ban két további saját függvényt használok. Az `mz_szam()` beolvassa a számmezőket, az `mz_formaz()` pedig két tizedesjeggyel és tizedesvesszővel jeleníti meg az eredményeket.

## Saját osztályok

- A `MZFogyasztasNaplo` kezeli az adatbázist, ellenőrzi és elmenti a bevitt adatokat, valamint előállítja a napi összesítést.
- A `MZFogyasztasApp` építi fel a felületet, kezeli a mentés gombot és frissíti a táblázatokat. A példányát a `main.py` végén `app` néven hozom létre.

## Bemutatópélda

Ha ugyanarra a napra rögzítek egy 60 km-es utat 6,5 l/100 km átlaggal és egy 40 km-es utat 8,0 l/100 km átlaggal, a napi összesítésben 100 km, 7,1 liter és 7,1 l/100 km jelenik meg.

Ha egy másik napra rögzítek egy 50 km-es utat 5,0 l/100 km átlaggal, a két napi érték átlaga és mediánja 6,05 l/100 km, a szórás pedig 1,05 l/100 km.