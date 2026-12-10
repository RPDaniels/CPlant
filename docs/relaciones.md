# Revisión de las relaciones entre plantas

Esta revisión se aplica con `tools/review_relations.py` a las dos bases de datos (`CPlants.db` y la española dentro de `CPlants.db_es.zip`) y después se exporta a la web con `web/tools/export_data.py`. El script es reproducible: si se ejecuta sobre la BD original da exactamente el resultado incluido aquí, y si se ejecuta dos veces no repite cambios (deja una marca en la tabla `META`).

```
python tools/review_relations.py CPlants.db --report docs/relaciones_cambios.csv
python tools/review_relations.py <CPlants.db español> --lang es
python web/tools/export_data.py
```

Cada cambio queda registrado, con su fuente y su confianza, en [`relaciones_cambios.csv`](relaciones_cambios.csv).

## Qué es "confianza"

Cada relación tiene ahora dos campos nuevos: `LK_CONFIDENCE` y `LK_SOURCE`. Las fuentes están en la tabla `SOURCE`.

| Nivel | Significado | Relaciones |
|---|---|---|
| `research` | Hay ensayos de campo citados por un servicio de extensión agraria universitario | 41 |
| `extension` | El mecanismo y el par concreto aparecen en una guía de extensión (UMN, RHS, Penn State, Wisconsin) | 57 |
| `traditional` | Lo recogen listas de horticultura tradicional (Wikipedia, tablas de servicios de extensión), o el dataset original con un motivo concreto | 1032 |
| `unverified` | Sólo está en el dataset original, sin motivo ni fuente localizada | 274 |

Una regla genérica, como "las caléndulas reducen nematodos" aplicada a cualquier planta, nunca pasa de `traditional`. La fuente respalda el mecanismo, no ese par concreto. Sólo los pares que la fuente nombra suben a `extension` o `research`.

## Fuentes

- Dataset original de CPlant. Su origen no está documentado; la redacción coincide con tablas británicas de asociaciones, no con Wikipedia.
- [Wikipedia, List of companion plants](https://en.wikipedia.org/wiki/List_of_companion_plants)
- [University of Minnesota Extension, Companion planting in home gardens](https://extension.umn.edu/planting-and-growing-guides/companion-planting-home-gardens)
- [RHS, Tomato blight](https://www.rhs.org.uk/disease/tomato-blight)
- [UW–Madison Extension, Black walnut toxicity](https://hort.extension.wisc.edu/articles/black-walnut-toxicity/)
- [UF/IFAS NG045, Marigolds for nematode management](https://edis.ifas.ufl.edu/publication/NG045)
- [Penn State Extension, Verticillium wilt in strawberry](https://extension.psu.edu/strawberry-disease-verticillium-wilt)
- [WVU Extension, Companion planting](https://extension.wvu.edu/lawn-gardening-pests/gardening/garden-management/companion-planting) (Harris y Streets, revisado 2022)
- [UC Master Gardeners de Tulare y Kings, tabla de asociaciones](https://ucanr.edu/node/170737)
- [UA Master Gardeners / Yavapai County Extension, The Art of Companion Planting](https://extension.arizona.edu/sites/default/files/attachment/CompanionPlantingApr2023.pdf) (2023)

Las tres últimas son tablas publicadas por servicios de extensión, pero recogen tradición, no ensayos. La de Arizona lo dice expresamente: el asociacionismo "no es una ciencia probada". Por eso lo que confirman queda en `traditional`.

## Qué ha cambiado

| Acción | Nº |
|---|---|
| Motivo real añadido a relaciones "Unknown advantage" | 365 |
| Relaciones nuevas | 184 |
| Relaciones existentes confirmadas por una fuente (sube la confianza) | 82 |
| Contradicciones +1/−1 resueltas | 22 |
| Dirección corregida (estaba invertida) | 11 |
| Signo corregido por una fuente de extensión | 2 |
| Sin fuente → verificadas con las tablas de asociaciones | 152 |
| Sin fuente → signo corregido porque una tabla dice lo contrario | 35 |
| Conflictos entre el dataset y Wikipedia resueltos porque las tablas de extensión desempatan | 7 |
| Borradas por conflicto entre el dataset y Wikipedia sin fuente que desempate | 9 |
| Borradas por ser sólo la copia inversa de una relación documentada | 204 |
| Borradas por no fiables ("favorece el mildiu" en plantas que no son solanáceas) | 11 |
| Relaciones huérfanas borradas (plantas o tipos inexistentes) | 15 |
| Duplicado invertido borrado | 1 |
| Descripción incoherente retirada | 1 |

Antes había 1482 relaciones. 1110 de ellas, también las perjudiciales, tenían el motivo "Unknown advantage". Ahora hay 1404. A las 274 que siguen sin fuente ya no se les llama "ventaja": se muestran como "beneficio citado / perjuicio citado; motivo no registrado".

### Las 22 contradicciones

| Planta que afecta → afectada | Decisión | Por qué |
|---|---|---|
| Abrótano → 9 brasicáceas | +1 | Ahuyenta plagas de la col. El perjuicio ("reduce cosecha") sólo ocurre si se planta muy cerca, y se deja en el texto. |
| Tomate → coles de Bruselas, col, colinabo | −1 | Las listas lo dan como vecino a evitar. Las hojas esparcidas ahuyentan altica y mariposa de la col, y eso también queda en el texto. |
| Judía trepadora y judía enana → colinabo | −1 | Las judías se citan como malas vecinas del colinabo. |
| Brócoli, coles de Bruselas, col, coliflor → judía escarlata | −1 | El original decía "opiniones mezcladas". La mayoría de listas separan judías trepadoras y brasicáceas. |
| Perejil → tomate | +1 | Wikipedia lo lista como compañero del tomate. |
| Eneldo → zanahoria | −1 | Es de la misma familia: compite con ella y puede cruzarse. |
| Nogal → menta | +1 | El texto original ("una de las pocas plantas que crece bajo nogales") describe tolerancia a la juglona, no un perjuicio. |
| Cebolla → fresa | +1 | Coincide con Wikipedia. El "inhibe el crecimiento" no tenía respaldo. |

### Correcciones notables

- **Patata → fresa**: pasa de +1 a −1. La patata hospeda *Verticillium*, que también ataca a la fresa (Penn State).
- **Maíz → judía escarlata**: pasa de −1 a +2. Es el sistema de las "tres hermanas": el maíz sirve de tutor (UMN).
- **Ruibarbo → brasicáceas, berenjena; chalota → manzano, fresa**: el sentido estaba invertido. Es el ruibarbo el que se usa contra la hernia de la col, no al revés.
- **Nombres**: se corrigen algunos nombres españoles duplicados o erróneos (Chalota, Calabaza larga, Hierbabuena, Hisopillo, Zarzamora, Morera, Tagete mexicano), latines y grupos.

## Verificación de las relaciones sin fuente

Las 665 relaciones que sólo estaban en el dataset original se han contrastado, par a par, con cuatro tablas: Wikipedia, WVU, UC Master Gardeners y Arizona. Las tablas están transcritas a los nombres de la BD en [`tools/companion_sources.py`](../tools/companion_sources.py), para que se puedan revisar. El criterio:

- **Wikipedia indica el sentido** ("ayuda a" / "le ayuda"), así que una relación sólo se verifica si coincide en el sentido.
- **Las tablas de extensión no indican el sentido** ("compañeras" / "no plantar al lado"). Se aceptan en los dos sentidos, pero el motivo lo dice: "citadas como buenas compañeras; no se indica cuál beneficia a cuál".
- **"Evitar" se trata como incompatibilidad mutua.**
- **Las filas de familia ceden ante las de planta concreta.** Por ejemplo, en Wikipedia la fila "Nightshades" dice que se eviten las brasicáceas, pero la fila "Potato" dice que la patata las ayuda, y gana la fila concreta.
- **Las frases vagas no cuentan**, como "la mayoría de hortalizas" o "hierbas aromáticas". Tampoco se asimilan especies distintas: la veza vellosa no es la veza del dataset, el boniato no es el ñame y la caléndula no es el tagete.

| Resultado | Nº |
|---|---|
| Una fuente dice lo mismo: pasa a `traditional` con esa fuente | 152 |
| Una fuente dice lo contrario y ninguna respalda el original: se cambia el signo | 35 |
| Las fuentes no se ponen de acuerdo: sin cambios | 9 |
| Sólo era la copia inversa de una relación documentada: borrada | 204 |
| Ninguna fuente habla del par: se queda como `unverified` | 274 |

Sobre las **copias inversas**: el dataset original guardaba muchas relaciones en los dos sentidos. Por ejemplo, como "el cebollino ayuda al tomate" está documentado, también aparecía "el tomate ayuda al cebollino", y eso ninguna fuente lo dice. Eran 204 (171 beneficios y 33 perjuicios) y se han borrado por decisión de Rafa. Cada una está en el CSV como `borrada (sólo copia inversa)`.

Las **274 que siguen sin fuente** (198 beneficios y 76 perjuicios) son sobre todo de frutales, aromáticas y plantas silvestres que las tablas no cubren. Se mantienen, y en la web se pueden ocultar con el filtro.

Las 9 sin cambios por desacuerdo son: patata → guisante (Wikipedia y WVU a favor, UC en contra), las brasicáceas → eneldo (la propia tabla de WVU dice las dos cosas), tomate → eneldo y pimiento → judía escarlata (Wikipedia se contradice entre filas).

## Relaciones borradas por no fiables (decisión de Rafa, 29-11-2026)

**16 conflictos entre el dataset original y Wikipedia.**

- **7 se resuelven con la fuente**, porque las tablas de extensión coinciden con Wikipedia y ninguna con el dataset:
  - espinaca → brócoli, coles de Bruselas, col, coliflor y colinabo pasan a +1 (compañeras según WVU y UC);
  - pepino → tomate pasa a +1 (compañeras según UC);
  - perejil → lechuga pasa a −1 (a evitar según UC).
- **Los otros 9 se borran**, porque nada desempata: chirivía y rábano → zanahoria; brócoli y apio → lechuga; lechuga y tomate → brócoli; calabaza y romero → tomate; capuchina → coliflor.

**13 relaciones "Encourages blight" (favorece el mildiu)** de cucurbitáceas y frambuesa hacia tomate y patata. El mildiu de tomate y patata (*Phytophthora infestans*) sólo ataca solanáceas ([RHS](https://www.rhs.org.uk/disease/tomato-blight)). Dos de ellas (pepino y calabaza → tomate) ya estaban entre los conflictos, así que el CSV registra 11 aquí.

Cada cambio está en el CSV con la acción `conflicto resuelto por fuentes`, `borrada (conflicto entre fuentes)` o `borrada (no fiable)`.

**Pendiente:**

- El nogal de la BD es *Juglans regia*, que produce bastante menos juglona que el nogal negro (*J. nigra*), al que se refiere la fuente de Wisconsin. Los perjuicios del nogal probablemente están exagerados para el nogal común.
- Quedan 274 relaciones `unverified` (ver arriba). En la web se ven con línea discontinua y se pueden ocultar con el filtro "Mostrar relaciones".

## En la web

- Cada relación muestra su confianza y un enlace a la fuente. Aparece en la lista del ecosistema, en la ficha de la planta y en el tooltip del grafo.
- Hay un filtro de confianza mínima, que se guarda en el navegador. Las recomendaciones y amenazas se recalculan sólo con las relaciones que pasan el filtro.

## Limitación conocida

La antigua versión de escritorio (Tkinter, retirada en diciembre de 2026) no rellenaba la confianza ni la fuente al crear o editar relaciones: lo que se creó con ella quedó como `unverified`, y una relación con fuente editada allí conservó la confianza antigua aunque cambiara su fuerza. La web sí pide confianza y fuente al editar, y `tools/apply_web_edits.py` las escribe en la BD.

## Plantas añadidas después

Las 31 plantas mediterráneas y subtropicales, con sus relaciones y fuentes, están en [`plantas_mediterraneas.md`](plantas_mediterraneas.md).
