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
| `traditional` | Lo recogen listas de horticultura tradicional, o el dataset original con un motivo concreto | 838 |
| `unverified` | Sólo está en el dataset original, sin motivo ni fuente localizada | 665 |

Una regla genérica, como "las caléndulas reducen nematodos" aplicada a cualquier planta, nunca pasa de `traditional`. La fuente respalda el mecanismo, no ese par concreto. Sólo los pares que la fuente nombra suben a `extension` o `research`.

## Fuentes

- Dataset original de CPlant. Su origen no está documentado; la redacción coincide con tablas británicas de asociaciones, no con Wikipedia.
- [Wikipedia, List of companion plants](https://en.wikipedia.org/wiki/List_of_companion_plants)
- [University of Minnesota Extension, Companion planting in home gardens](https://extension.umn.edu/planting-and-growing-guides/companion-planting-home-gardens)
- [RHS, Tomato blight](https://www.rhs.org.uk/disease/tomato-blight)
- [UW–Madison Extension, Black walnut toxicity](https://hort.extension.wisc.edu/articles/black-walnut-toxicity/)
- [UF/IFAS NG045, Marigolds for nematode management](https://edis.ifas.ufl.edu/publication/NG045)
- [Penn State Extension, Verticillium wilt in strawberry](https://extension.psu.edu/strawberry-disease-verticillium-wilt)

## Qué ha cambiado

| Acción | Nº |
|---|---|
| Motivo real añadido a relaciones "Unknown advantage" | 365 |
| Relaciones nuevas | 184 |
| Relaciones existentes confirmadas por una fuente (sube la confianza) | 82 |
| Contradicciones +1/−1 resueltas | 22 |
| Dirección corregida (estaba invertida) | 11 |
| Signo corregido por una fuente de extensión | 2 |
| Borradas por conflicto entre el dataset y Wikipedia sin fuente que desempate | 16 |
| Borradas por no fiables ("favorece el mildiu" en plantas que no son solanáceas) | 11 |
| Relaciones huérfanas borradas (plantas o tipos inexistentes) | 15 |
| Duplicado invertido borrado | 1 |
| Descripción incoherente retirada | 1 |

Antes había 1482 relaciones. 1110 de ellas, también las perjudiciales, tenían el motivo "Unknown advantage". Ahora hay 1601. A las 665 que siguen sin fuente ya no se les llama "ventaja": se muestran como "beneficio citado / perjuicio citado; motivo no registrado".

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

## Relaciones borradas por no fiables (decisión de Rafa, 29-11-2026)

**16 conflictos.** El dataset original y Wikipedia decían lo contrario, y ninguna fuente de extensión desempataba. Se han borrado las dos versiones, así que el par queda sin relación. Son:

- chirivía y rábano → zanahoria;
- brócoli, apio y perejil → lechuga;
- lechuga, espinaca y tomate → brócoli;
- espinaca → coles de Bruselas, col, coliflor y colinabo;
- pepino, calabaza y romero → tomate;
- capuchina → coliflor.

**13 relaciones "Encourages blight" (favorece el mildiu)** de cucurbitáceas y frambuesa hacia tomate y patata. El mildiu de tomate y patata (*Phytophthora infestans*) sólo ataca solanáceas ([RHS](https://www.rhs.org.uk/disease/tomato-blight)). Dos de ellas (pepino y calabaza → tomate) ya estaban entre los conflictos, así que el CSV registra 11 aquí.

Cada borrado está en el CSV con la acción `borrada (conflicto entre fuentes)` o `borrada (no fiable)`.

**Pendiente:**

- El nogal de la BD es *Juglans regia*, que produce bastante menos juglona que el nogal negro (*J. nigra*), al que se refiere la fuente de Wisconsin. Los perjuicios del nogal probablemente están exagerados para el nogal común.
- Quedan 665 relaciones `unverified` (508 positivas y 157 negativas): sólo están en el dataset original, sin fuente. En la web se ven con línea discontinua y se pueden ocultar con el filtro "Mostrar relaciones".

## En la web

- Cada relación muestra su confianza y un enlace a la fuente. Aparece en la lista del ecosistema, en la ficha de la planta y en el tooltip del grafo.
- Hay un filtro de confianza mínima, que se guarda en el navegador. Las recomendaciones y amenazas se recalculan sólo con las relaciones que pasan el filtro.

## Limitación conocida

La versión de escritorio sigue pudiendo crear y editar relaciones, pero no rellena la confianza ni la fuente. Una relación nueva creada desde el escritorio se exporta como `unverified`. Si se edita una relación que ya tenía fuente, conserva la confianza antigua aunque se cambie su fuerza.
