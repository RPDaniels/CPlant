# CPlant web

Versión web de CPlant: funciona en cualquier navegador (también en el móvil), sin instalar nada y sin servidor.

- **Catálogo** con búsqueda (español, inglés o latín) y filtro por grupo. Cuando hay un ecosistema, cada planta se colorea como *en el ecosistema*, *recomendada* o *amenaza*.
- **Grafo del ecosistema** con disposición automática por fuerzas: las plantas que se benefician se acercan y las que se perjudican se alejan. Se pueden arrastrar; doble clic para soltarlas. Flechas verdes (beneficia), rojas (perjudica), ámbar (el par tiene relaciones de ambos signos en la BD) y discontinuas (motivo no registrado).
- **Análisis**: conflictos dentro del ecosistema, plantas recomendadas ordenadas por cuántos miembros benefician (con aviso si algún miembro las perjudica, algo que la versión de escritorio no comprobaba) y amenazas.
- **Ficha de planta**: qué la beneficia, qué la perjudica y a quién beneficia o perjudica ella, con el motivo.
- **Plagas y enfermedades**: inventario con síntomas, prevención y tratamiento (ecológico primero, convencional marcado), cada dato con su fuente. Se enlaza con las relaciones: qué plantas repelen la plaga, atraen a sus enemigos o la favorecen. Aparece también en la ficha de planta y en el análisis del ecosistema. Ver [docs/plagas.md](../docs/plagas.md).
- **Guardar** ecosistemas en el navegador, **exportarlos/importarlos** en JSON y **compartirlos** con un enlace (`#p=ids`).
- Español / inglés y modo oscuro automático.

## Uso

Abre `web/index.html` directamente (doble clic) o sírvelo como web estática:

```bash
python -m http.server -d web 8000   # http://localhost:8000
```

Para publicarlo en GitHub Pages: *Settings → Pages → Source: GitHub Actions*. El flujo `.github/workflows/pages.yml` publica la carpeta `web/` en cada push a `main`.

## Datos

`data/cplant.js` y las miniaturas de `img/` se generan desde las bases SQLite del repositorio (las imágenes originales ocupan 20 MB; las miniaturas, 0,9 MB):

```bash
pip install pillow
python web/tools/export_data.py
```

El exportador descarta relaciones huérfanas (14 apuntan a plantas borradas y 1 a un tipo inexistente) y distingue los nombres en español repetidos (p. ej. «Menta» para Mint y Peppermint) añadiendo el nombre latino. Las descripciones en español salen de `CPlants.db_es.zip`.

El inventario de plagas se edita en `data/plagas.json` y se exporta con:

```bash
python web/tools/export_pests.py
```

## Tests

```bash
node --test web/tests/*.test.js
```

Las recomendaciones dan exactamente los mismos resultados que la versión de escritorio en los 29 ecosistemas de ejemplo.
