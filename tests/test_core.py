"""Tests de la capa de datos, recomendaciones e idioma (sin interfaz gráfica).

Se ejecutan sobre una copia temporal de CPlants.db, así que no modifican la BD real.
    python -m pytest
"""
import os
import shutil
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import sqlcplants  # noqa: E402
import recommendations  # noqa: E402
from langmgr import Language  # noqa: E402


@pytest.fixture(autouse=True)
def db(tmp_path):
    path = tmp_path / "CPlants.db"
    shutil.copy(os.path.join(ROOT, "CPlants.db"), path)
    sqlcplants.set_database(str(path))
    yield path
    sqlcplants.set_database(sqlcplants.dbname)


EN = Language("en")


def ids_of(*names):
    return [sqlcplants.getNodeByName(n).id for n in names]


# ---------- SQL seguro ----------

def test_names_with_quotes_do_not_break_queries():
    name = "Lamb's lettuce"
    assert sqlcplants.getNodeByName(name).id == 0
    sqlcplants.savenode(["Herbs", "Species", name, "Valerianella locusta", "Canónigo"])
    assert sqlcplants.getNodeByName(name).id > 0
    sqlcplants.saveEcosystem("O'Brien's garden", [sqlcplants.getNodeByName(name)])
    assert [n.name for n in sqlcplants.getEcosystemNodes("O'Brien's garden")] == [name]
    assert sqlcplants.removeEcosystem("O'Brien's garden")


def test_injection_is_inert():
    before = sqlcplants.getnodecount()
    sqlcplants.getNodeByName("x' OR '1'='1")
    sqlcplants.deletenode("x' OR '1'='1")
    assert sqlcplants.getnodecount() == before


# ---------- Nodos ----------

def test_rename_plant_updates_instead_of_duplicating():
    n = sqlcplants.getNodeByName("Basil")
    count = sqlcplants.getnodecount()
    sqlcplants.savenode([n.parent, n.type, "Sweet basil", n.name_lat, n.name_es], n.id)
    assert sqlcplants.getnodecount() == count
    assert sqlcplants.getNodeByName("Sweet basil").id == n.id
    assert sqlcplants.getNodeByName("Basil").id == 0


def test_delete_node_removes_links_and_ecosystem_membership():
    basil = sqlcplants.getNodeByName("Basil").id
    assert sqlcplants.select("SELECT COUNT(*) FROM ECONODES WHERE EN_NODE=?", (basil,))[0][0] > 0
    assert sqlcplants.deletenode("Basil")
    for q in ("SELECT COUNT(*) FROM ECONODES WHERE EN_NODE=?",
              "SELECT COUNT(*) FROM LINK WHERE LK_PRIM=? OR LK_COMPANION=?"):
        assert sqlcplants.select(q, (basil,) * q.count("?"))[0][0] == 0
    assert not sqlcplants.deletenode("Basil")  # borrar algo inexistente no falla


def test_companions_carry_link_strength():
    for n in sqlcplants.getCompanions("Tomato"):
        assert n.strength == sqlcplants.getLinkByIds(sqlcplants.getNodeByName("Tomato").id, n.id).strength
    for n in sqlcplants.getAffectedBy("Tomato"):
        assert n.strength == sqlcplants.getLinkByIds(n.id, sqlcplants.getNodeByName("Tomato").id).strength


# ---------- Enlaces ----------

def test_savelink_creates_updates_and_deletes():
    sqlcplants.savelink(["Basil", "Okra", 2, "A brand new test reason"])
    lk = sqlcplants.getLinkByIds(*ids_of("Basil", "Okra"))
    assert (lk.strength, lk.description) == (2, "A brand new test reason")
    sqlcplants.savelink(["Basil", "Okra", -1, "A brand new test reason"])
    assert sqlcplants.getLinkByIds(*ids_of("Basil", "Okra")).strength == -1
    sqlcplants.deleteLinkByNodeNames("Basil", "Okra")
    assert sqlcplants.getLinkByIds(*ids_of("Basil", "Okra")).id == 0


def test_savelink_rejects_unknown_plants():
    with pytest.raises(ValueError):
        sqlcplants.savelink(["Albahaca", "Okra", 1, "x"])  # nombre en español: antes guardaba id 0


# ---------- Ecosistemas ----------

def test_save_update_remove_ecosystem():
    nodes = [sqlcplants.getNodeByName(n) for n in ("Tomato", "Basil", "Carrot")]
    sqlcplants.saveEcosystem("Test eco", nodes)
    sqlcplants.saveEcosystem("Test eco", nodes[:2])  # actualizar
    assert sorted(n.name for n in sqlcplants.getEcosystemNodes("Test eco")) == ["Basil", "Tomato"]
    assert sqlcplants.removeEcosystem("Test eco")
    assert not sqlcplants.removeEcosystem("(Select a ecosystem)")  # antes: IndexError


def test_ecosystem_links_only_between_members():
    nodes = sqlcplants.getEcosystemNodes("Tomato friends")
    ids = {n.id for n in nodes}
    links = sqlcplants.getEcosystemLinksBynodeList(nodes)
    assert links and all(lk.primary in ids and lk.companion in ids for lk in links)
    assert sqlcplants.getEcosystemLinksBynodeList([]) == []


# ---------- Recomendaciones ----------

def _effects(eco_ids, candidate):
    return [s for p, c, s in sqlcplants.getLinkMatrix() if p in eco_ids and c == candidate]


def test_recommendations_semantics():
    eco = ids_of("Tomato", "Carrot")
    good = recommendations.getRecommendationIds(eco, "positive")
    bad = recommendations.getRecommendationIds(eco, "negative")
    assert good and bad
    assert not set(good) & set(eco)
    for c in good:
        assert all(s >= 0 for s in _effects(eco, c)) and any(s > 0 for s in _effects(eco, c))
    for c in bad:
        assert any(s < 0 for s in _effects(eco, c))


def test_recommendations_do_not_mutate_input():
    eco = ids_of("Tomato", "Carrot")
    copy = list(eco)
    recommendations.getEcosystemCompanionsHash(EN, eco)
    assert eco == copy  # la versión original insertaba un 0 en la lista


def test_companions_hash_marks_members():
    eco = ids_of("Tomato", "Carrot")
    h = recommendations.getEcosystemCompanionsHash(EN, eco)
    assert h["Tomato"] == h["Carrot"] == "in"
    assert set(h.values()) <= {"in", "positive", "negative"}


# ---------- Idioma ----------

def test_language_round_trip():
    es = Language("es")
    assert es.get("Tomato") == "Tomate"
    assert es.rget("Tomate") == "Tomato"
    assert es.get("No existe") == "*No existe"
    assert EN.get("Tomato") == EN.rget("Tomato") == "Tomato"


# ---------- Utilidades de canvas (sin display) ----------

def test_image_lookup_is_case_insensitive_with_fallback():
    import canvasutils
    assert canvasutils._image_path("Mexican Marigold").endswith("Mexican marigold.png")
    assert canvasutils._image_path("Planta inexistente").endswith("Frame_icon.png")


def test_split_text():
    import canvasutils
    assert canvasutils.getSplittedList("Unknown advantage", 15) == ["Unknown", "advantage"]
    assert canvasutils.getSplittedList("Tomato", 15) == ["Tomato"]
