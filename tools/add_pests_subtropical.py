"""Añade a data/plagas.json las plagas y enfermedades del aguacate y del mango.

    python tools/add_pests_subtropical.py

Se aplica después de tools/add_pests_mediterranean.py. Es idempotente, como aquel: una ficha
nueva sólo se añade si su id no existe, y un hospedante, una fuente o una medida sólo se añaden
si no están ya. Cada dato cita el documento de donde sale. Fuentes andaluzas: boletines y
recomendaciones de la RAIF, una jornada técnica y un ensayo del IFAPA, y un artículo del
Boletín de Sanidad Vegetal. No se usan medidas químicas.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from add_pests_mediterranean import PATH, m, t  # noqa: E402

RAIF = "https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/"
SOURCES = {
    "raif-acaro-cristalino": {
        "title": "Junta de Andalucía, RAIF: Recomendaciones para el ácaro cristalino en el cultivo de aguacate (2025)",
        "url": RAIF + "2023/09/Recomendaciones-para-el-acaro-cristalino-en-el-cultivo-de-aguacate-18-07-2025.pdf"},
    "boja-rep-aguacate-2023": {
        "title": "Junta de Andalucía. Orden de 29 de marzo de 2023 por la que se aprueba el Reglamento Específico de Producción Integrada de Aguacate (BOJA n.º 74, 20 de abril de 2023), cuadro 5",
        "url": "https://juntadeandalucia.es/boja/2023/74/BOJA23-074-00024-6993-01_00282030.pdf"},
    "raif-aguacate-cadiz": {
        "title": "Junta de Andalucía, RAIF: Boletín fitosanitario de aguacate, provincia de Cádiz (abril de 2025)",
        "url": RAIF + "2025/02/Informe_EspecialInteres_Aguacate_0217_0223.pdf"},
    "raif-tropicales-malaga": {
        "title": "Junta de Andalucía, RAIF: Boletín fitosanitario de tropicales (aguacate), provincia de Málaga",
        "url": RAIF + "2024/03/Informe_EspecialInteres_Tropicales_0603_0609.pdf"},
    "raif-tropicales-granada": {
        "title": "Junta de Andalucía, RAIF: Boletín fitosanitario de tropicales, provincia de Granada (21-25 de abril de 2025)",
        "url": RAIF + "2023/04/Informe_EspecialInteres_Tropicales_0424_0430.pdf"},
    "ifapa-subtropicales-2015": {
        "title": "Bohórquez, J. M., Gavilán, P., Boyero, J. R., Vela, J. M. y Campos, M. B. Jornada técnica sobre cultivos subtropicales: aguacate y mango. IFAPA, Málaga (2015)",
        "url": "https://core.ac.uk/download/48516056.pdf"},
    "ifapa-embolsado-mango": {
        "title": "del Pino, M. et al. Influence of Pre-Harvest Bagging on the Incidence of Aulacaspis tubercularis and Fruit Quality in Mango. Insects 12(6): 500 (2021), IFAPA Málaga",
        "url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC8228295/"},
    "bsvp-neuropteros-aguacate": {
        "title": "Vela, J. M., Boyero, J. R., Wong, M. E. y Monserrat, V. J. Neuropteroides en plantaciones de aguacate en el sur de España. Boletín de Sanidad Vegetal. Plagas 38: 213-221 (2012)",
        "url": "https://www.mapa.gob.es/ministerio/pags/biblioteca/revistas/pdf_Plagas/BSVP_38_02_213_221.pdf"},
}

NEW = [
    {
        "id": "persea-mite", "kind": "pest", "latin": "Oligonychus perseae",
        "name": {"es": "Ácaro cristalino del aguacate", "en": "Persea mite"},
        "hosts": ["Avocado"], "hosts_src": ["raif-acaro-cristalino", "raif-aguacate-cadiz"],
        "enemies": t("Ácaros fitoseidos: Neoseiulus californicus, Euseius stipulatus y, en zonas más cálidas y secas, Euseius scutalis. También neurópteros, mariquitas y antocóridos. En Málaga, el neuróptero Conwentzia psociformis parece regularlo más que la crisopa Chrysoperla carnea, aunque ninguno basta en los picos de población.",
                     "Phytoseiid mites: Neoseiulus californicus, Euseius stipulatus and, in hotter and drier areas, Euseius scutalis; also lacewings, ladybirds and anthocorid bugs. In Málaga the dustywing Conwentzia psociformis seems to regulate it more than Chrysoperla carnea, though neither is enough during outbreaks.",
                     "raif-acaro-cristalino", "bsvp-neuropteros-aguacate"),
        "prevention": [
            m("biological", True, "Mantener una cubierta vegetal con Oxalis corniculata (vinagreta), Galium aparine (amor de hortelano) y gramíneas, que favorece a los fitoseidos.",
              "Keep a ground cover with Oxalis corniculata, Galium aparine and grasses, which favours phytoseiid mites.", "raif-acaro-cristalino", "raif-aguacate-cadiz"),
            m("biological", True, "Sembrar maíz en las calles o en los bordes de la parcela: su polen alimenta a los fitoseidos cuando escasea la presa.",
              "Sow maize in the alleys or along the plot edges: its pollen feeds the phytoseiids when prey is scarce.", "raif-acaro-cristalino", "raif-aguacate-cadiz"),
            m("cultural", True, "Podar y quemar las ramas y hojas dañadas; si se dejan en el suelo, los ácaros pasan a otros árboles.",
              "Prune and burn damaged branches and leaves; left on the ground, the mites move to other trees.", "raif-acaro-cristalino"),
            m("cultural", True, "Limpiar herramientas y maquinaria para no llevar el ácaro de una parcela a otra.",
              "Clean tools and machinery so the mite is not carried between plots.", "raif-acaro-cristalino"),
            m("cultural", True, "Evitar el estrés hídrico y nutricional del árbol.",
              "Avoid water and nutritional stress.", "raif-tropicales-malaga"),
            m("physical", True, "Lavados con agua a presión; de dudoso interés en plantaciones adultas.",
              "Washing with pressurised water; of doubtful value in mature orchards.", "raif-acaro-cristalino"),
        ],
        "notes": t("Los acaricidas sólo se recomiendan si la defoliación llega a quemar los frutos. El Reglamento Específico de Producción Integrada de Aguacate de Andalucía (2023) fija el umbral de intervención en más del 91 % de hojas de primavera con formas móviles (larvas, ninfas o adultos) y con defoliación, de final de primavera a noviembre.",
                   "Acaricides are only advised when defoliation leads to sunburnt fruit. Andalusia's Integrated Production rules for avocado (2023) set the action threshold at over 91% of spring leaves with mobile stages (larvae, nymphs or adults) and defoliation, from late spring to November.",
                   "raif-acaro-cristalino", "boja-rep-aguacate-2023"),
        "links": [{"type": 197, "role": "enemies", "match": "phytoseiid"}],
    },
    {
        "id": "avocado-brown-mite", "kind": "pest", "latin": "Oligonychus punicae",
        "name": {"es": "Ácaro marrón o araña parda del aguacate", "en": "Avocado brown mite"},
        "hosts": ["Avocado", "Mango", "Grape", "Pomegranate"], "hosts_src": ["ifapa-subtropicales-2015"],
        "enemies": t("Fitoseidos (Euseius stipulatus, E. scutalis, Neoseiulus californicus), el neuróptero Conwentzia psociformis y la mariquita Stethorus.",
                     "Phytoseiids (Euseius stipulatus, E. scutalis, Neoseiulus californicus), the dustywing Conwentzia psociformis and the ladybird Stethorus.",
                     "ifapa-subtropicales-2015"),
        "prevention": [
            m("cultural", True, "Poda que favorezca la circulación de aire.", "Prune to improve air circulation.", "raif-aguacate-cadiz"),
        ],
        "notes": t("Se considera plaga secundaria del aguacate en Andalucía.", "Considered a secondary avocado pest in Andalusia.", "raif-aguacate-cadiz"),
        "links": [],
    },
    {
        "id": "avocado-branch-dieback", "kind": "disease", "latin": "Botryosphaeriaceae (Neofusicoccum, Lasiodiplodia, etc.)",
        "name": {"es": "Seca de ramas del aguacate", "en": "Avocado branch dieback"},
        "hosts": ["Avocado"], "hosts_src": ["raif-aguacate-cadiz", "raif-tropicales-malaga"],
        "prevention": [
            m("cultural", True, "Cortar las ramas afectadas sobre madera sana y destruirlas; no triturarlas ni incorporarlas al suelo.",
              "Cut affected branches back to healthy wood and destroy them; do not chip them or work them into the soil.",
              "raif-aguacate-cadiz", "raif-tropicales-malaga", "raif-tropicales-granada"),
            m("cultural", True, "Desinfectar las herramientas de poda.", "Disinfect pruning tools.", "raif-tropicales-malaga"),
        ],
        "notes": t("Es más fácil prevenirla que curarla. Los mismos hongos afectan a otras especies leñosas.",
                   "It is easier to prevent than to cure; the same fungi attack other woody species.", "raif-aguacate-cadiz"),
        "links": [],
    },
    {
        "id": "avocado-scab", "kind": "disease", "latin": "Sphaceloma perseae",
        "name": {"es": "Roña del aguacate", "en": "Avocado scab"},
        "hosts": ["Avocado"], "hosts_src": ["raif-aguacate-cadiz", "raif-tropicales-malaga"],
        "prevention": [
            m("cultural", True, "Quitar los frutos afectados antes de que caigan y retirar los restos.",
              "Remove affected fruit before it drops and clear the debris.", "raif-aguacate-cadiz", "raif-tropicales-malaga"),
            m("cultural", True, "Podar para airear la copa y no regar en exceso.", "Prune to open the canopy and avoid overwatering.",
              "raif-aguacate-cadiz", "raif-tropicales-malaga"),
            m("cultural", True, "Controlar los trips: sus heridas facilitan la entrada del hongo.", "Control thrips: their wounds let the fungus in.",
              "raif-aguacate-cadiz"),
        ],
        "links": [],
    },
    {
        "id": "white-root-rot", "kind": "disease", "latin": "Rosellinia necatrix",
        "name": {"es": "Podredumbre blanca radicular", "en": "White root rot"},
        "hosts": ["Avocado", "Mango", "Almond", "Apple", "Fig", "Grape", "Olive", "Pear", "Cherry", "Strawberry", "Potato", "Alfalfa", "Rose"],
        "hosts_src": ["raif-aguacate-cadiz"],
        "prevention": [
            m("physical", True, "Barreras secas alrededor de los árboles sospechosos.", "Dry barriers around suspect trees.", "raif-aguacate-cadiz"),
            m("physical", True, "Solarizar cada dos años las parcelas con historial de ataque.", "Solarise plots with a history of attack every two years.",
              "raif-aguacate-cadiz"),
        ],
        "links": [],
    },
    {
        "id": "mango-white-scale", "kind": "pest", "latin": "Aulacaspis tubercularis",
        "name": {"es": "Cochinilla blanca del mango", "en": "White mango scale"},
        "hosts": ["Mango", "Avocado"], "hosts_src": ["ifapa-subtropicales-2015"],
        "symptoms": t("Manchas rosadas en el fruto: cuatro o cinco cochinillas bastan para que no sea comercial.",
                      "Pink spots on the fruit: four or five scales are enough to make it unmarketable.",
                      "raif-tropicales-granada", "ifapa-embolsado-mango"),
        "enemies": t("En Vélez-Málaga, las mariquitas Scymnus y Stethorus y el escarabajo Cybocephalus ejercen un control natural importante.",
                     "In Vélez-Málaga the ladybirds Scymnus and Stethorus and the beetle Cybocephalus give substantial natural control.",
                     "ifapa-subtropicales-2015"),
        "prevention": [
            m("physical", True, "Embolsar el fruto unos 45 días tras el cuajado: en un ensayo del IFAPA en Málaga, la bolsa de muselina bajó la fruta dañada del 65 % al 21 %.",
              "Bag the fruit about 45 days after fruit set: in an IFAPA trial in Málaga, muslin bags cut damaged fruit from 65% to 21%.",
              "ifapa-embolsado-mango"),
            m("cultural", True, "Podar y aclarar la copa para airearla: reduce las poblaciones.", "Prune and thin the canopy for air: it lowers populations.",
              "ifapa-subtropicales-2015", "raif-tropicales-granada"),
        ],
        "links": [],
    },
    {
        "id": "seychelles-scale", "kind": "pest", "latin": "Icerya seychellarum",
        "name": {"es": "Cochinilla de las Seychelles", "en": "Seychelles fluted scale"},
        "hosts": ["Mango", "Avocado"], "hosts_src": ["raif-aguacate-cadiz", "raif-tropicales-granada"],
        "prevention": [
            m("cultural", True, "Podar para airear el árbol y destruir el material afectado.", "Prune to open the tree and destroy infested material.",
              "raif-aguacate-cadiz", "raif-tropicales-granada"),
            m("physical", True, "Barreras-cebo en los troncos para que no suban las hormigas.", "Bait barriers on trunks to keep ants out.",
              "raif-aguacate-cadiz", "raif-tropicales-granada"),
            m("cultural", True, "No abusar del abonado nitrogenado, que da un vigor excesivo.", "Avoid excess nitrogen, which causes too much vigour.",
              "raif-aguacate-cadiz", "raif-tropicales-granada"),
            m("biological", True, "Favorecer la fauna auxiliar con cubiertas vegetales.", "Encourage natural enemies with ground covers.",
              "raif-aguacate-cadiz", "raif-tropicales-granada"),
        ],
        "notes": t("Se detectó en la península en 2015, en plantaciones de mango.", "First found in mainland Spain in 2015, in mango orchards.",
                   "raif-aguacate-cadiz"),
        "links": [],
    },
    {
        "id": "green-shield-scale", "kind": "pest", "latin": "Pulvinaria psidii",
        "name": {"es": "Cochinilla de escudo verde", "en": "Green shield scale"},
        "hosts": ["Mango", "Avocado"], "hosts_src": ["raif-aguacate-cadiz", "raif-tropicales-granada"],
        "prevention": [
            m("physical", True, "Impedir que las hormigas suban a los árboles afectados, porque estorban el control biológico.",
              "Keep ants off affected trees, as they hinder biological control.", "raif-aguacate-cadiz", "raif-tropicales-granada"),
        ],
        "notes": t("Suele tener poca incidencia y no se recomienda tratarla; si hace falta, sólo por focos. Se detectó en la península en 2017, en mango.",
                   "Usually of little importance and not worth treating; if needed, only spot-treat. First found in mainland Spain in 2017, on mango.",
                   "raif-aguacate-cadiz"),
        "links": [],
    },
]

EXTEND = {
    "phytophthora-root-rot": (["Avocado"], ["raif-aguacate-cadiz"], {"prevention": [
        m("cultural", True, "Plantar material sano de vivero y patrones tolerantes (Duke 7, Dusa).",
          "Plant healthy nursery stock on tolerant rootstocks (Duke 7, Dusa).", "raif-aguacate-cadiz"),
        m("physical", True, "Aislar los focos con barreras secas y no regar con agua que venga de zonas infestadas.",
          "Isolate outbreaks with dry barriers and do not irrigate with water from infested areas.", "raif-aguacate-cadiz"),
        m("physical", True, "Solarizar el suelo con plástico transparente al menos seis semanas en verano.",
          "Solarise the soil under clear plastic for at least six weeks in summer.", "raif-aguacate-cadiz"),
        m("cultural", True, "Arrancar de raíz los árboles muertos y quemarlos allí mismo.", "Uproot dead trees and burn them on the spot.",
          "raif-aguacate-cadiz"),
    ]}),
    "medfly": (["Mango"], ["ifapa-subtropicales-2015"], {"prevention": [
        m("cultural", True, "En mango, retirar los frutos afectados y los que queden en el árbol, y adelantar la cosecha si se puede.",
          "In mango, remove affected and leftover fruit and harvest early where possible.", "ifapa-subtropicales-2015"),
        m("biological", True, "Las cubiertas vegetales en las calles aumentan los depredadores de las pupas (arañas, carábidos, estafilínidos).",
          "Ground covers in the alleys increase predators of the pupae (spiders, ground and rove beetles).", "ifapa-subtropicales-2015"),
    ]}),
    "mealybugs": (["Avocado"], ["raif-aguacate-cadiz"], {"prevention": [
        m("biological", True, "En aguacate, la mariquita Cryptolaemus montrouzieri y parasitoides específicos contra Pseudococcus longispinus.",
          "In avocado, the ladybird Cryptolaemus montrouzieri and specific parasitoids against Pseudococcus longispinus.", "raif-aguacate-cadiz"),
        m("cultural", True, "Podar las ramas afectadas, retirar restos y reducir las hormigas, que protegen a las cochinillas.",
          "Prune affected branches, clear debris and reduce ants, which protect the mealybugs.", "raif-aguacate-cadiz"),
    ]}),
}


def main():
    with open(PATH, encoding="utf-8") as f:
        data = json.load(f)
    for k, v in SOURCES.items():
        data["sources"].setdefault(k, v)
    for p in NEW:
        if p["id"] not in {x["id"] for x in data["pests"]}:
            data["pests"].append(p)
    pests = {p["id"]: p for p in data["pests"]}
    for pid, (hosts, srcs, fields) in EXTEND.items():
        p = pests[pid]
        p["hosts"] += [h for h in hosts if h not in p["hosts"]]
        p["hosts_src"] += [s for s in srcs if s not in p["hosts_src"]]
        for item in fields.get("prevention", []):
            if all(x["es"] != item["es"] for x in p.setdefault("prevention", [])):
                p["prevention"].append(item)
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{len(data['pests'])} fichas")


if __name__ == "__main__":
    main()
