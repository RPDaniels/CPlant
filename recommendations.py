"""Recomendaciones de plantas para un ecosistema.

Misma lógica que la versión original basada en una matriz numpy de
(max_id+1)² celdas, pero recorriendo sólo los enlaces que existen. No necesita
numpy y no modifica la lista de ids que recibe (la versión original le
insertaba un 0 al principio en cada llamada).

Convención de la BD: un enlace (primaria P, compañera C, fuerza F) significa
"C afecta a P con fuerza F".
"""
import sqlcplants


def _effects_on(itemIds):
    """{candidato: [fuerzas con las que afecta a miembros del ecosistema]}."""
    members = set(itemIds)
    strengths = {}
    # Igual que la matriz original: si un par está duplicado, gana el último enlace.
    for prim, comp, strength in sqlcplants.getLinkMatrix():
        if prim in members:
            strengths[(prim, comp)] = strength
    effects = {}
    for (_, comp), strength in strengths.items():
        effects.setdefault(comp, []).append(strength)
    return effects


def getRecommendationIds(itemIdList, type="positive"):
    members = set(itemIdList)
    result = []
    for candidate, values in _effects_on(members).items():
        if candidate in members:
            continue
        if type == "positive":
            # beneficia al menos a uno y no perjudica a ninguno
            if all(v >= 0 for v in values) and any(v != 0 for v in values):
                result.append(candidate)
        elif any(v < 0 for v in values):  # perjudica al menos a uno
            result.append(candidate)
    return result


def getRecommendationsList(l, itemIdList, type="positive"):
    """Nombres (en el idioma de `l`) recomendados o amenazantes para el ecosistema."""
    ids = getRecommendationIds(itemIdList, type)
    return sqlcplants.getNodeNamesFromIds(l, ids) if ids else []


def getEcosystemCompanionsHash(l, itemIdList):
    res = {}
    for name in getRecommendationsList(l, itemIdList, type="positive"):
        res[name] = "positive"
    for name in getRecommendationsList(l, itemIdList, type="negative"):
        res[name] = "negative"
    for name in sqlcplants.getNodeNamesFromIds(l, itemIdList):
        res[name] = "in"
    return res
