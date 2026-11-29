"""Acceso a datos de CPlant (SQLite).

Cambios respecto a la versión original:
- Una única conexión reutilizada en lugar de abrir/cerrar una por consulta.
- Todas las consultas usan parámetros (?) en vez de concatenar texto: los nombres
  con apóstrofes ya no rompen la aplicación y se elimina la inyección SQL.
- La ruta de la base de datos se resuelve respecto a este fichero (o a la variable
  de entorno CPLANT_DB), así que el programa funciona desde cualquier directorio.
- Se crean índices (si no existen) para las búsquedas por planta y ecosistema.
"""
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
dbname = os.environ.get("CPLANT_DB", os.path.join(BASE_DIR, "CPlants.db"))

_conn = None

NODE_COLUMNS = "ND_ID, ND_NAME, ND_NAME_LAT, ND_NAME_ES, ND_PARENT, ND_TYPE"
LINK_COLUMNS = "LK_ID, LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE, LT_DESCRIPTION"


def get_connection():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect(dbname)
        _conn.execute("PRAGMA foreign_keys = OFF")  # el esquema actual no las define
        _ensure_indexes(_conn)
    return _conn


def set_database(path):
    """Cambia la base de datos activa (útil para tests o para la BD en español)."""
    global dbname, _conn
    if _conn is not None:
        _conn.close()
        _conn = None
    dbname = path


def _ensure_indexes(conn):
    try:
        conn.executescript(
            "CREATE INDEX IF NOT EXISTS IX_LINK_PRIM ON LINK (LK_PRIM, LK_COMPANION);"
            "CREATE INDEX IF NOT EXISTS IX_LINK_COMP ON LINK (LK_COMPANION);"
            "CREATE INDEX IF NOT EXISTS IX_NODE_NAME ON NODE (ND_NAME);"
            "CREATE INDEX IF NOT EXISTS IX_ECONODES_ECO ON ECONODES (EN_ECOSYS);"
        )
        conn.commit()
    except sqlite3.DatabaseError:
        pass  # BD de solo lectura: los índices son una optimización, no un requisito


def select(query, params=()):
    return get_connection().execute(query, params).fetchall()


def insert(query, params=()):
    conn = get_connection()
    with conn:
        cur = conn.execute(query, params)
    return cur.lastrowid


def _in_clause(ids):
    return ",".join("?" * len(ids))


class link:
    def __init__(self, row):
        self.id = row[0]
        self.primary = row[1]
        self.companion = row[2]
        self.strength = row[3]
        self.type = row[4]
        self.description = row[5]


class node:
    def __init__(self, row):
        self.id = row[0]
        self.name = row[1]
        self.name_lat = row[2]
        self.name_es = row[3]
        self.parent = row[4]
        self.type = row[5]
        # Presentes sólo cuando la consulta incluye datos del enlace
        self.strength = row[6] if len(row) > 6 else None
        self.description = row[7] if len(row) > 7 else None


EMPTY_NODE = (0, "", "", "", "", "")
EMPTY_LINK = (0, "", "", "", "", "")


############# NODES ################################

def getAllNodes():
    return [node(r) for r in select(f"SELECT {NODE_COLUMNS} FROM NODE")]


def getDictionary():
    return dict(select("SELECT ND_NAME, ND_NAME_ES FROM NODE ORDER BY ND_NAME"))


def getnodecount():
    return select("SELECT COUNT(*) FROM NODE")[0][0]


def getmaxnode():
    return select("SELECT MAX(ND_ID) FROM NODE")[0][0] or 0


def savenode(row, node_id=None):
    """row = [padre, tipo, nombre, nombre_latin, nombre_es].

    Si se pasa node_id se actualiza ese nodo (permite renombrar una planta sin
    crear un duplicado). Si no, se busca por nombre.
    """
    if node_id is None:
        node_id = getNodeByName(row[2]).id
    if not node_id:
        return insert(
            "INSERT INTO NODE (ND_PARENT, ND_TYPE, ND_NAME, ND_NAME_LAT, ND_NAME_ES) VALUES (?,?,?,?,?)",
            tuple(row[:5]))
    updatenode(row, node_id)
    return node_id


def updatenode(row, id):
    insert("UPDATE NODE SET ND_PARENT=?, ND_TYPE=?, ND_NAME=?, ND_NAME_LAT=?, ND_NAME_ES=? WHERE ND_ID=?",
           (*row[:5], id))


def deletenode(name):
    n = getNodeByName(name)
    if not n.id:
        return False
    conn = get_connection()
    with conn:  # transacción: o se borra todo o nada
        conn.execute("DELETE FROM LINK WHERE LK_PRIM = ? OR LK_COMPANION = ?", (n.id, n.id))
        conn.execute("DELETE FROM ECONODES WHERE EN_NODE = ?", (n.id,))
        conn.execute("DELETE FROM NODE WHERE ND_ID = ?", (n.id,))
    return True


def getSpeciesList(l):
    if l.lang == "es":
        return getSpeciesList_ES()
    return getSpeciesList_EN()


def getSpeciesList_EN():
    return [r[0] for r in select("SELECT ND_NAME FROM NODE ORDER BY ND_NAME")]


def getSpeciesList_ES():
    return [r[0] for r in select("SELECT ND_NAME_ES FROM NODE ORDER BY ND_NAME_ES")]


def getAllSpecies():
    return [node(r) for r in select(f"SELECT {NODE_COLUMNS} FROM NODE ORDER BY ND_NAME")]


def getNodeByName(name):
    records = select(f"SELECT {NODE_COLUMNS} FROM NODE WHERE ND_NAME = ?", (name,))
    return node(records[0] if records else EMPTY_NODE)


def getNodeNamesFromIds(l, idlist, order=True):
    ids = [int(i) for i in idlist]
    if not ids:
        return []
    col = "ND_NAME_ES" if l.lang == "es" else "ND_NAME"
    query = f"SELECT {col} FROM NODE WHERE ND_ID IN ({_in_clause(ids)})"
    if order:
        query += f" ORDER BY {col}"
    return [r[0] for r in select(query, ids)]


################# LINK #############################################
def getLink(node1, node2):
    return getLinkByIds(node1.id, node2.id)


def getLinkByIds(primary, companion):
    records = select(
        f"SELECT {LINK_COLUMNS} FROM LINK JOIN LINK_TYPES ON LK_TYPE = LT_ID "
        "WHERE LK_PRIM = ? AND LK_COMPANION = ? ORDER BY LK_ID",
        (primary, companion))
    return link(records[0] if records else EMPTY_LINK)


def deleteLinkByNodeNames(primaryName, companionName):
    p = getNodeByName(primaryName)
    c = getNodeByName(companionName)
    insert("DELETE FROM LINK WHERE LK_PRIM = ? AND LK_COMPANION = ?", (p.id, c.id))


def getLinkMatrix():
    return [list(r) for r in select("SELECT LK_PRIM, LK_COMPANION, LK_STRENGTH FROM LINK")]


def savelink(row):
    """row = [nombre_primaria, nombre_compañera, fuerza, descripción] (nombres en inglés)."""
    primary_name, companion_name, strength, description = row[0], row[1], int(row[2]), row[3]

    primary_node = getNodeByName(primary_name)
    companion_node = getNodeByName(companion_name)
    if not primary_node.id or not companion_node.id:
        raise ValueError(f"Planta desconocida: {primary_name!r} / {companion_name!r}")

    records = select("SELECT LT_ID FROM LINK_TYPES WHERE LT_DESCRIPTION = ?", (description,))
    if records:
        linktypeid = records[0][0]
    else:
        linktypeid = insert("INSERT INTO LINK_TYPES (LT_TYPE, LT_DESCRIPTION) VALUES (?, ?)",
                            ("Good" if strength > 0 else "Bad", description))

    if getLink(primary_node, companion_node).id:
        insert("UPDATE LINK SET LK_STRENGTH = ?, LK_TYPE = ? WHERE LK_PRIM = ? AND LK_COMPANION = ?",
               (strength, linktypeid, primary_node.id, companion_node.id))
    else:
        insert("INSERT INTO LINK (LK_PRIM, LK_COMPANION, LK_STRENGTH, LK_TYPE) VALUES (?,?,?,?)",
               (primary_node.id, companion_node.id, strength, linktypeid))


############# LINK TYPES #############################################
def getLinkTypesDescriptions():
    return [r[0] for r in select("SELECT LT_DESCRIPTION FROM LINK_TYPES ORDER BY LT_DESCRIPTION")]


############## ECOSYSTEMS #############################################
def getEcosystemIdByName(ecoName):
    records = select("SELECT ES_ID FROM ECOSYSTEM WHERE ES_NAME = ?", (ecoName,))
    return str(records[0][0]) if records else ''


def getEcosystemsList():
    return [r[0] for r in select("SELECT ES_NAME FROM ECOSYSTEM ORDER BY ES_NAME")]


def getEcosystemNodes(ecoName):
    records = select(
        f"SELECT {NODE_COLUMNS} FROM NODE WHERE ND_ID IN "
        "(SELECT EN_NODE FROM ECONODES JOIN ECOSYSTEM ON EN_ECOSYS = ES_ID WHERE ES_NAME = ?) "
        "ORDER BY ND_NAME", (ecoName,))
    return [node(r) for r in records]


def _related(name, this_side, other_side):
    # Devuelve los nodos del "otro lado" del enlace, con la fuerza y la descripción
    # del enlace: evita una consulta getLink() por cada compañera (N+1).
    records = select(
        f"SELECT {NODE_COLUMNS}, LK_STRENGTH, LT_DESCRIPTION "
        "FROM LINK JOIN NODE ON ND_ID = " + other_side + " JOIN LINK_TYPES ON LT_ID = LK_TYPE "
        "WHERE " + this_side + " = (SELECT ND_ID FROM NODE WHERE ND_NAME = ?) ORDER BY ND_NAME, LK_ID",
        (name,))
    seen, out = set(), []
    for r in records:  # hay pares duplicados en la BD: nos quedamos con el primero
        if r[0] not in seen:
            seen.add(r[0])
            out.append(node(r))
    return out


def getCompanions(name):
    """Plantas que afectan a `name` (name es la primaria del enlace)."""
    return _related(name, "LK_PRIM", "LK_COMPANION")


def getAffectedBy(name):
    """Plantas afectadas por `name` (name es la compañera del enlace)."""
    return _related(name, "LK_COMPANION", "LK_PRIM")


def getEcosystemLinks(ecoName):
    return getEcosystemLinksBynodeList(getEcosystemNodes(ecoName))


def getEcosystemLinksBynodeList(nodeIds):
    ids = [n.id for n in nodeIds]
    if not ids:
        return []
    marks = _in_clause(ids)
    records = select(
        f"SELECT {LINK_COLUMNS} FROM LINK JOIN LINK_TYPES ON LK_TYPE = LT_ID "
        f"WHERE LK_PRIM IN ({marks}) AND LK_COMPANION IN ({marks}) ORDER BY LK_ID",
        ids + ids)
    return [link(r) for r in records]


def saveEcosystem(ecoName, nodeList):
    conn = get_connection()
    with conn:
        ecoId = getEcosystemIdByName(ecoName)
        if ecoId == '':
            ecoId = conn.execute("INSERT INTO ECOSYSTEM (ES_NAME) VALUES (?)", (ecoName,)).lastrowid
        else:
            conn.execute("DELETE FROM ECONODES WHERE EN_ECOSYS = ?", (ecoId,))
        conn.executemany("INSERT INTO ECONODES (EN_ECOSYS, EN_NODE) VALUES (?, ?)",
                         [(ecoId, n.id) for n in nodeList])


def removeEcosystem(ecoName):
    ecoId = getEcosystemIdByName(ecoName)
    if ecoId == '':
        return False
    conn = get_connection()
    with conn:
        conn.execute("DELETE FROM ECONODES WHERE EN_ECOSYS = ?", (ecoId,))
        conn.execute("DELETE FROM ECOSYSTEM WHERE ES_ID = ?", (ecoId,))
    return True
