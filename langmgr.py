import csv
import os
import sqlcplants

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Language:
    def __init__(self, lang):
        self.lang = lang
        self.dict = {}
        self.reverse = {}
        if self.lang != "en":
            self.read_dict_from_csv()
            self.read_dict_from_db()
            # Índice inverso para rget(): antes era una búsqueda lineal en cada llamada.
            # setdefault conserva el comportamiento original si hay traducciones repetidas
            # (gana la primera).
            for k, v in self.dict.items():
                self.reverse.setdefault(v, k)

    def read_dict_from_csv(self):
        path = os.path.join(BASE_DIR, f"{self.lang}.csv")
        with open(path, newline='', encoding='utf-8') as csvfile:
            for row in csv.reader(csvfile, delimiter=';'):
                if len(row) >= 2:
                    self.dict[row[0]] = row[1]

    def read_dict_from_db(self):
        self.dict.update(sqlcplants.getDictionary())

    def get(self, key):
        if self.lang == "en":
            return key
        val = self.dict.get(key)
        return "*" + key if val is None else val

    def rget(self, value):
        if self.lang == "en":
            return value
        return self.reverse.get(value, "*" + value)
