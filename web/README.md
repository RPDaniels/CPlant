# CPlant web: referencia técnica

Presentación con capturas: [LEEME.md](../LEEME.md) (español) · [README.md](../README.md) (English).

Versión web de CPlant: funciona en cualquier navegador (también en el móvil), sin instalar nada y sin servidor.

**Ábrela aquí: [rpdaniels.github.io/CPlant/web](https://rpdaniels.github.io/CPlant/web/)**

- **Catálogo** con búsqueda (español, inglés, francés o latín) y filtro por grupo. Cuando hay un ecosistema, cada planta se colorea como *en el ecosistema*, *recomendada* o *amenaza*.
- **Grafo del ecosistema** con disposición automática por fuerzas: las plantas que se benefician se acercan y las que se perjudican se alejan. Se pueden arrastrar; doble clic para soltarlas. Flechas verdes (beneficia), rojas (perjudica), ámbar (el par tiene relaciones de ambos signos en la BD) y discontinuas (motivo no registrado).
- **Análisis**: conflictos dentro del ecosistema, plantas recomendadas ordenadas por cuántos miembros benefician (con aviso si algún miembro las perjudica, algo que la antigua versión de escritorio no comprobaba) y amenazas.
- **Ficha de planta**: qué la beneficia, qué la perjudica y a quién beneficia o perjudica ella, con el motivo.
- **Plagas y enfermedades**: inventario con síntomas, prevención y tratamiento (ecológico primero, convencional marcado), cada dato con su fuente. Se enlaza con las relaciones: qué plantas repelen la plaga, atraen a sus enemigos o la favorecen. Aparece también en la ficha de planta y en el análisis del ecosistema. Ver [docs/plagas.md](../docs/plagas.md).
- **Guardar** ecosistemas en el navegador, **exportarlos/importarlos** en JSON y **compartirlos** con un enlace (`#p=ids`).
- Español, inglés y francés (selector arriba a la derecha) y modo oscuro automático.

### Herramienta de diseño

- **Editar el catálogo**: crear, modificar y borrar plantas y relaciones desde la ficha (*Editar planta*, *Nueva planta*). Los cambios se guardan en el navegador encima del catálogo original y no tocan `data/cplant.js`. La pestaña *Cambios* los resume, los exporta e importa en JSON y los descarta. `tools/apply_web_edits.py` los pasa a la BD de SQLite y a los CSV de `data/` del repositorio; después hay que regenerar los datos de la web (ver *Datos*) para que lleguen a la versión publicada.
- **Ficha de nicho** de cada planta: insolación, textura del suelo, humedad y riego, drenaje, pH y zonas USDA en rangos, más familia, ciclo, exigencia, tolerancia a la helada, marco y calendario. Cada dato lleva su fuente, y un dato que falta se deja vacío.
- **Sitio**: fechas medias de helada, zona USDA, sol, suelo, humedad, drenaje y pH del terreno. Con *Sólo plantas aptas para el sitio* el catálogo y las recomendaciones ocultan lo que no encaja. Una planta sin datos nunca se excluye.
- **Calendario**, en dos modos que se eligen en la propia vista:
  - *por meses (España)*: semillero, siembra, trasplante, cosecha y floración en quincenas fijas. Por orden de preferencia: lo puesto a mano, el calendario de huertos escolares de la Junta de Andalucía (2021), la estadística del MAPA 2014-2016 (Málaga y total de Andalucía), el de aromáticas de Plantea (sin zona climática) y, sólo para plantas sin fuente española, la tabla de siembra de UC para la costa del sur de California.
  - El calendario por meses se puede **completar o corregir a mano** en *Editar planta*: una rejilla de quincenas por tipo (semillero, siembra, trasplante, cosecha, floración), con fuente (por defecto `propia`) y nota. Lo puesto a mano pasa delante de las fuentes, se marca como «puesto a mano», viaja en la exportación de *Cambios* y `tools/apply_web_edits.py` lo escribe en `data/plant_calendar_manual.csv`. *Quitar mi calendario* vuelve al de las fuentes.
  - *por heladas del sitio*: semanas respecto a las fechas de helada (CSU, Colorado). Las plantas sin esos datos pasan al calendario por meses.
  Cada fila indica de qué fuente sale.
- **Plano** en metros con bancales y temporadas. Avisa de los vecinos que se perjudican según la distancia a la que actúa cada relación (o una *distancia de vecindad* que fijas tú si la relación no la tiene), de las plantas más juntas que su marco (si una no tiene marco documentado se suponen 30 cm, el círculo discontinuo, y el aviso lo dice) y de los problemas de rotación entre temporadas: misma familia antes de tiempo, sucesiones desaconsejadas y efectos sobre el cultivo siguiente.
  - **Volcar desde el grafo** coloca una planta de cada especie del ecosistema siguiendo la forma del grafo, dentro de los bancales si los hay. Centra el grupo en la zona (una planta suelta que el grafo dejó en una esquina no arrastra a las demás), respeta los marcos, separa las que se perjudican hasta la distancia a la que actúa la relación, si cabe, y deja a las que se benefician dentro de esa distancia, repartidas en vez de pegadas. Sustituye lo que haya en la temporada y se puede deshacer. Después se ajusta a mano.
- **Aviso de uso**: la app muestra al entrar, y siempre en el pie, que se usa por cuenta y riesgo del usuario.
- **Relaciones no binarias**: cada relación puede llevar la distancia a la que actúa, una distancia por debajo de la cual cambia de signo y el momento en que actúa (mientras conviven, sobre el cultivo siguiente o las dos cosas).

## Uso

Abre `web/index.html` directamente (doble clic) o sírvelo como web estática:

```bash
python -m http.server -d web 8000   # http://localhost:8000
```

Para **enviar la app a otra persona** (correo, WhatsApp, USB) en un solo archivo:

```bash
python web/tools/build_single_html.py   # crea dist/CPlant.html (~1,7 MB)
```

Lleva dentro los estilos, el código, los datos y las miniaturas, así que se abre con doble clic sin servidor ni internet. Hay que regenerarlo después de cada cambio de datos. Los ecosistemas y cambios que guarde quien lo reciba se quedan en su navegador; para pasarlos de vuelta, *Exportar* / *Importar* en JSON. *Copiar enlace* en esa copia da una ruta de su disco, que no sirve a otros.

La web pública ([rpdaniels.github.io/CPlant](https://rpdaniels.github.io/CPlant/)) sale de la rama `main`. El flujo `.github/workflows/pages.yml` pasa los tests en cada PR y, en cada push a `main`, publica el `index.html` de la raíz (que redirige a `web/`) y la carpeta `web/`. Es la misma estructura que da *Settings → Pages → Deploy from a branch*, así que las direcciones son las mismas con cualquiera de los dos modos de Pages.

## Datos

`data/cplant.js` y las miniaturas de `img/` se generan desde las bases SQLite del repositorio (las imágenes originales ocupan 20 MB; las miniaturas, 0,9 MB):

```bash
pip install pillow
python web/tools/export_data.py
```

El exportador descarta relaciones huérfanas (14 apuntan a plantas borradas y 1 a un tipo inexistente) y distingue los nombres en español repetidos (p. ej. «Menta» para Mint y Peppermint) añadiendo el nombre latino. Las descripciones en español salen de `CPlants.db_es.zip`.

### Francés

Las BD no tienen columnas en francés: la traducción vive en `data/fr/` y la añaden los exportadores.

- `data/fr/plantes.csv`: nombre francés de cada planta (por `ND_ID`) y su fuente: `dlr-rlp-145` (lista de 145 hortalizas en 9 idiomas del DLR Rheinpfalz, [PDF](https://www.dlr-rheinpfalz.rlp.de/Internet/global/Themen.nsf/b81d6f06b181d7e7c1256e920051ac19/23bf05d9bc8d13dcc1257050002152bd/$FILE/145-Gemuesenarten%20mit%20Bild%20in%209%20Sprachen.pdf)), `eppo-gd` ([EPPO Global Database](https://gd.eppo.int/)) o `uso-comun` (nombre corriente sin fuente que lo respalde). Las columnas `eppo` (código del taxón consultado, p. ej. [PEBAM](https://gd.eppo.int/taxon/PEBAM)) y `nota` dicen qué se comprobó y por qué se cambió o no un nombre. Quedan 21 `uso-comun`: géneros (EPPO no da nombre francés a los géneros), grupos de cultivares («chou pommé», «fenouil de Florence»), el cerezo y la retama. Con EPPO, los frutales pasan a nombrar la planta y no el fruto (*Pommier*, *Abricotier*, *Vigne*…). `export_data.py` los mete en `plants[].fr`, con la fuente en `plants[].frSrc` y el código en `plants[].frCode`.
- `data/fr/motifs.json`: texto inglés del motivo → francés. `export_data.py` lo pone como cuarto elemento de cada tipo: `[en, es, clase, fr]`.
- `data/fr/plagas.json`: memoria de traducción de las fichas (texto español → francés). `export_pests.py` añade `fr` a cada texto `{es, en}`.

Si se añade o cambia un texto sin traducirlo, el exportador lo avisa y la app muestra el inglés (plantas y motivos) o el español (fichas). `web/tests/i18n.test.js` falla mientras falte algo. Las notas de procedencia de los datos de cultivo y del calendario siguen en español en todos los idiomas, como ya pasaba en inglés.

Los nombres y motivos en francés que se crean desde la web viajan en la exportación de cambios, pero `tools/apply_web_edits.py` no los escribe en la BD: hay que copiarlos a `data/fr/`.

### Origen de los datos

`data/fuentes_tipo.csv` clasifica todas las fuentes del proyecto (las de la BD, las de los CSV, las de `data/plagas.json` y las de los nombres franceses) por **tipo** e **idioma**:

| tipo | qué es |
|---|---|
| `oficial` | administración pública u organismo intergubernamental: MAPA, Junta de Andalucía (RAIF, IFAPA, BOJA), Generalitat Valenciana, Diputación de Cádiz, MITECO, EPPO, FAO, DLR Rheinpfalz |
| `academica` | universidad, servicio de extensión universitario o artículo científico |
| `divulgacion` | sociedad hortícola, enciclopedia, revista o asociación: RHS, Wikipedia, Plantea, Master Gardeners, Cajamar |
| `sin-fuente` | sin documento que lo respalde: el dataset original de CPlant y el «uso común» |

`export_design_data.py` lo exporta a `CPLANT_DESIGN.sourceMeta` y falla si alguna fuente no está clasificada. En la app (`web/origin.js`), cada enlace a una fuente lleva un punto del color de su tipo, y cada texto de las fichas de plagas que no está en el idioma de ninguna de sus fuentes lleva la marca **traducido por Claude**: todo el francés, el español que resume fuentes inglesas y el inglés que resume fuentes españolas. La ficha de planta dice de dónde sale el nombre francés, y en francés avisa de que los motivos de las relaciones son traducción de Claude. Los textos de las fichas son resúmenes de las fuentes, no citas literales, y la propia ficha lo dice.

### Datos de diseño

Están en CSV en `data/` (raíz del repositorio), un dato por fila y cada uno con su fuente:

| Fichero | Contenido |
|---|---|
| `plant_traits.csv` | rasgos de cada planta (`plant,field,value,source,note`) |
| `plant_calendar.csv` | calendario por meses y región (`plant,region,kind,months,source,note`; quincenas como `sep1-oct2`). Se genera con `tools/calendarios/a_csv.py` desde `data/fuentes/junta_huerto_2021.json` y `plantea_aromaticas.json`, leídos de los PDF con los scripts de `tools/calendarios/` |
| `plant_calendar_manual.csv` | calendario puesto a mano (mismas columnas; la región se ignora y se toma como `manual`). Lo escribe `tools/apply_web_edits.py`; se puede editar a mano. Pasa delante de `plant_calendar.csv` |
| `relation_context.csv` | distancia y momento de las relaciones, por planta, por par o por motivo |
| `rotation_rules.csv` | años entre cultivos de la misma familia, sucesiones desaconsejadas, secuencia por exigencia |
| `design_sources.csv` | fuentes citadas |

```bash
python web/tools/export_design_data.py   # escribe web/data/design.js
```

Los rangos se escriben `a..b`; `a..` y `..b` son rangos abiertos. Las semanas son relativas a la helada (negativo = antes).

El inventario de plagas se edita en `data/plagas.json` y se exporta con:

```bash
python web/tools/export_pests.py
```

## Tests

```bash
node --test web/tests/*.test.js
```

Las recomendaciones dan exactamente los mismos resultados que la antigua versión de escritorio en los 29 ecosistemas de ejemplo.

## Capturas de los README

Las imágenes de `docs/img/` se toman de la app real con Playwright:

```bash
npm i -D playwright && npx playwright install chromium
node web/tools/capturas.mjs
```

Conviene repetirlo cuando cambie la interfaz, para que los README no muestren pantallas antiguas.
