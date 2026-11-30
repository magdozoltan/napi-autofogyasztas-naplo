import sqlite3
import statistics
from contextlib import closing
from itertools import groupby
from math import isfinite


class MZFogyasztasNaplo:
    def __init__(self, adatbazis):
        self.adatbazis = adatbazis
        with closing(sqlite3.connect(self.adatbazis)) as kapcsolat, kapcsolat:
            kapcsolat.execute("""
                CREATE TABLE IF NOT EXISTS utak (
                    id INTEGER PRIMARY KEY,
                    nap TEXT NOT NULL,
                    km REAL NOT NULL CHECK (km > 0),
                    indulo REAL NOT NULL CHECK (indulo >= 0),
                    erkezesi REAL NOT NULL CHECK (erkezesi >= 0),
                    atlag REAL CHECK (atlag >= 0)
                )
            """)

    def rogzit(self, nap, km, indulo, erkezesi, atlag):
        if not isfinite(km) or km <= 0:
            raise ValueError("A megtett távolság legyen pozitív szám.")
        if any(not isfinite(ertek) or ertek < 0 for ertek in (indulo, erkezesi)):
            raise ValueError("A hatótávokhoz nullát vagy pozitív számot adj meg.")
        if atlag is not None and (not isfinite(atlag) or atlag < 0):
            raise ValueError("A fedélzeti átlaghoz nullát vagy pozitív számot adj meg.")

        with closing(sqlite3.connect(self.adatbazis)) as kapcsolat, kapcsolat:
            kapcsolat.execute(
                "INSERT INTO utak (nap, km, indulo, erkezesi, atlag) VALUES (?, ?, ?, ?, ?)",
                (nap.isoformat(), km, indulo, erkezesi, atlag),
            )

    def utak(self):
        with closing(sqlite3.connect(self.adatbazis)) as kapcsolat:
            return kapcsolat.execute(
                "SELECT nap, km, indulo, erkezesi, atlag FROM utak ORDER BY nap DESC, id DESC"
            ).fetchall()