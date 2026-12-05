"""Corrige nombres de plantas y motivos de relación mal traducidos al español.

    python tools/fix_spanish.py CPlants.db
    python tools/fix_spanish.py CPlants.db_es.zip

Se aplica después de review_relations.py y add_plants.py. Es idempotente.

En CPlants.db cambia NODE.ND_NAME_ES; en la BD española, además, LINK_TYPES.LT_DESCRIPTION.
Los textos originales eran traducciones automáticas: «Achicoria» para Vicia hirsuta, «mildiú
polvoriento» para downy mildew (eso es el oídio), «papa» y «frijoles» en lugar de patata y
judía, «escarabajo de la pulga» para las altisas, «mosca negra» para el pulgón negro…

Criterio:
- Nombres de plantas: nombre español de la EPPO Global Database (https://gd.eppo.int/taxon/<código>).
- Plagas y enfermedades de los motivos: el mismo nombre que su ficha en data/plagas.json,
  que sigue las guías de gestión integrada del MAPA (mosca de la col, altisa, pulgón ceniciento,
  escarabajo de la patata, criocero del espárrago, pulgón lanígero, tentredo, mosquito verde…).
"""
import argparse
import os
import shutil
import sqlite3
import tempfile
import zipfile

# ND_ID: (nombre actual, nombre corregido, código EPPO)
NAMES = {
    26: ("Habichuelas", "Judía escarlata", "PHSCO"),
    92: ("Githago", "Neguillón", "AGOGI"),
    122: ("Enredadera", "Correhuela", "CONAR"),
    124: ("Gramilla", "Grama del norte", "AGRRE"),
    125: ("Aegopodium", "Hierba de San Gerardo", "AEOPO"),
    138: ("Achicoria", "Veza velluda", "VICHI"),
    144: ("Atriplex", "Armuelle", "ATXHO"),
    171: ("Aliso marítimo", "Mastuerzo marítimo", "LOUMA"),
}

# LT_ID: motivo corregido (texto inglés original en el comentario)
MOTIFS = {
    2: "Puede matar a la mosca de la col",  # May kill cabbage root fly
    3: "Reduce el daño de la mosca de la col y del pulgón ceniciento de la col",
    5: "Atrae hacia sí a la mariposa de la col y aleja a las altisas; beneficia a la col temprana",
    6: "Ahuyenta a la mariposa de la col",
    7: "Le gusta el refugio y la sombra tamizada",
    9: "Atrae hacia sí a las altisas (planta trampa)",
    10: "Le gusta y ahuyenta al crisomélido del pepino",
    13: "Ahuyenta a la mariposa de la col, a las altisas y a las hormigas y, por tanto, a los pulgones",
    14: "Aleja a las altisas",
    15: "Ahuyenta al crisomélido del pepino",
    16: "Ahuyenta a la mariposa de la col y a la mosca blanca",
    20: "Las ortigas y su purín protegen de la mosca y la polilla del puerro",
    22: "Pulverizar cebollino reduce el mildiu",
    24: "Protege del escarabajo de la patata",
    25: "Reduce el daño de los mosquitos verdes (cicadélidos) en las judías",
    26: "Los exudados de la raíz inhiben las fusariosis",
    27: "Atrae hacia sí al escarabajo de la patata y lo aparta de las patatas",
    28: "Le gusta mucho: las raíces del espárrago matan al nematodo Trichodorus",
    29: "Protege del pulgón negro y de los escarabajos",
    30: "Ahuyenta al pulgón negro",
    31: "Destruye los nematodos y actúa contra el escarabajo de la patata",
    33: "Aleja el mildiu",
    35: "Ahuyenta al escarabajo de la patata",
    36: "Ahuyenta a las hormigas y, por tanto, a los pulgones",
    37: "Ahuyenta al pulgón negro",  # Discourages black aphid
    41: "Aleja a los nematodos",
    43: "Atrae hacia sí a los pulgones (planta trampa)",
    44: "Adelanta la cosecha",  # Advances cropping
    45: "Pulverizada, aleja el mildiu",
    46: "Pulverizar decocción de cola de caballo y purín de ortiga evita la roya del apio",
    48: "Pulverizar purín de ortiga ayuda a prevenir la mosca del apio y las manchas foliares",
    49: "Le gustan las condiciones bajo la vid",
    50: "Desorienta a la mosca de la zanahoria",
    51: "Repele a la mosca de la zanahoria",
    52: "Ahuyenta las plagas de la zanahoria",
    53: "Repele a los pulgones y las babosas",
    54: "Le gusta; hace que los rábanos piquen más",
    57: "Las tomateras y la pulverización de sus hojas controlan el criocero del espárrago",
    58: "A la chirivía le gusta el guisante si no le da demasiada sombra",
    59: "Cultivado antes, evita la rizoctonia; pulverizado, aleja el mildiu",
    60: "Cultivado como abono verde antes de las patatas, mata a los nematodos",
    61: "Como compañero, aleja al escarabajo de la patata; cultivado antes, evita la rizoctonia; pulverizado, aleja el mildiu",
    62: "Como compañero, reduce los pulgones; cultivado antes, reduce los nematodos",
    63: "Como compañero, aleja a la mosca de la zanahoria; a la zanahoria también le gusta ir después de la cebolla",
    64: "Mejora la producción de aceite esencial",
    65: "Repele al pulgón del rosal",
    70: "Pulverizar decocción de hojas de ruibarbo protege de la mancha negra",
    73: "Alberga avispillas Trichogramma, que combaten al gusano de la mazorca y al taladro del maíz",
    74: "Enterrado antes de las fresas, evita la podredumbre de las raíces",
    75: "Pulverizar cebollino cura la mancha negra al cabo de 3 años",
    76: "Pulverizar cebollino controla el moteado al cabo de 3 años",
    77: "Pulverizar cebollino reduce el mildiu",
    78: "Ahuyenta a los tentredos",  # Discourages sawfly
    80: "Protege del enrollado de las hojas",  # Protects from curlicues
    82: "Ahuyenta al pulgón lanígero",
    83: "Una barrera de tagete mexicano frena las malas hierbas",
    84: "Oculta su olor a las moscas",  # Hides smell from flies
    87: "Ahuyenta a los pulgones verdes",
    89: "Se beneficia de los restos de raíz de las cebollas maduras",
    90: "Le gustan las condiciones del entorno",
    109: "Hospeda al nematodo de la patata",
    112: "Impide la germinación",
    114: "Inhibe a las plántulas",
    115: "Atrae hacia sí los pulgones de su compañera: malo para ella y bueno para la compañera",
}


def apply(path):
    conn = sqlite3.connect(path)
    n_names = n_motifs = 0
    for nid, (_old, new, _code) in NAMES.items():
        n_names += conn.execute("UPDATE NODE SET ND_NAME_ES = ? WHERE ND_ID = ? AND ND_NAME_ES IS NOT ?",
                                (new, nid, new)).rowcount
    # Sólo la BD española tiene los motivos en español (la inglesa tiene el texto original)
    sample = conn.execute("SELECT LT_DESCRIPTION FROM LINK_TYPES WHERE LT_ID = 6").fetchone()
    if sample and not sample[0].startswith("Repels"):
        for tid, new in MOTIFS.items():
            n_motifs += conn.execute("UPDATE LINK_TYPES SET LT_DESCRIPTION = ? WHERE LT_ID = ? AND LT_DESCRIPTION IS NOT ?",
                                     (new, tid, new)).rowcount
    conn.commit()
    conn.close()
    print(f"{path}: {n_names} nombres y {n_motifs} motivos corregidos")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("db", help="CPlants.db o el zip español")
    args = ap.parse_args()
    if args.db.endswith(".zip"):
        tmp = tempfile.mkdtemp()
        try:
            with zipfile.ZipFile(args.db) as z:
                name = z.namelist()[0]
                z.extract(name, tmp)
            apply(os.path.join(tmp, name))
            with zipfile.ZipFile(args.db, "w", zipfile.ZIP_DEFLATED) as z:
                z.write(os.path.join(tmp, name), name)
        finally:
            shutil.rmtree(tmp)
    else:
        apply(args.db)


if __name__ == "__main__":
    main()
