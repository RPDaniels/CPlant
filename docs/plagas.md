# Inventario de plagas y enfermedades

El inventario vive en [`data/plagas.json`](../data/plagas.json), un fichero de texto que se edita a mano y se revisa en git. No está en la BD a propósito: el `.db` es binario y no se puede fusionar cuando varias ramas lo tocan.

```
python web/tools/export_pests.py --check   # sólo valida
python web/tools/export_pests.py           # valida y escribe web/data/pests.js
```

El exportador falla si:
- una planta hospedante no existe en la BD (se nombran por `ND_NAME`, en inglés);
- un dato de prevención, tratamiento, síntomas, enemigos naturales o notas no cita una fuente de `sources`;
- un tipo de relación enlazado (`LT_ID`) ya no existe o su texto ha dejado de mencionar la plaga (campo `match`). Así se detecta si la revisión de relaciones renumera o reescribe tipos.

## Formato de una ficha

```json
{
  "id": "carrot-fly", "kind": "pest",            // pest | disease
  "latin": "Psila rosae",
  "name": {"es": "Mosca de la zanahoria", "en": "Carrot fly"},
  "hosts": ["Carrot", "Parsnip"], "hosts_src": ["rhs-carrot-fly"],
  "symptoms": {"es": "…", "en": "…", "src": ["rhs-carrot-fly"]},
  "enemies":  {"es": "…", "en": "…", "src": […]},     // opcional
  "prevention": [{"method": "cultural", "eco": true, "es": "…", "en": "…", "src": […]}],
  "treatment":  [{"method": "chemical", "eco": false, "es": "…", "en": "…", "src": […]}],
  "notes": {"es": "…", "en": "…", "src": […]},       // opcional
  "links": [{"type": 51, "role": "repels", "match": "carrot root fly"}]
}
```

- `method`: `cultural`, `physical` (barreras, trampas, recogida a mano), `biological` (fauna auxiliar, nematodos, Bt) o `chemical` (cualquier producto).
- `eco`: `true` si el método es cultural, físico o biológico, o si el producto se admite en agricultura ecológica (azufre, cobre, jabón potásico, aceites, neem, piretrinas naturales, spinosad, Bt). `false` para fitosanitarios de síntesis. Los convencionales se citan por tipo o materia activa, nunca por marca ni dosis, porque lo autorizado cambia por país y año.
- `role` de cada tipo de relación:
  - `repels`: la planta la repele o la confunde
  - `trap`: cultivo trampa
  - `enemies`: atrae o alberga a sus enemigos naturales
  - `suppresses`: la suprime de otro modo (raíces, abono verde, purín)
  - `favours`: la favorece o la comparte

## Qué hay

47 fichas (32 plagas y 15 enfermedades) con 57 fuentes:

- **RHS**: la base para las plagas y enfermedades que ya nombraban las relaciones del dataset, que es británico.
- **Extensión universitaria de EE. UU.** (Minnesota, California UC IPM, Wisconsin, Maryland): añade los productos ecológicos y convencionales que la RHS no recoge, y las plagas norteamericanas que el dataset nombra (escarabajo japonés, barrenador y chinche de la calabaza, escarabajo mexicano de la judía, mosquito verde).
- **Mediterráneo**: Guías de Gestión Integrada de Plagas del MAPA (cucurbitáceas: mildiu, oídio y mosca blanca; fresa), Junta de Andalucía (RAIF) y Generalitat Valenciana (tuta).
- **Frutales** (carpocapsa, lepra del melocotonero, monilia): UC IPM, porque las guías del MAPA de frutales de pepita y hueso no se han podido descargar.

## Cómo se enlaza con las relaciones

Cada ficha lista los tipos de relación (`LINK_TYPES`) que la nombran. La web cruza eso con las relaciones de la BD, respetando el filtro de confianza, y muestra:

- en la ficha de la plaga, qué plantas la repelen, la atraen como trampa, atraen a sus enemigos o la favorecen, y a qué planta protegen;
- en la ficha de una planta, las plagas y enfermedades que le afectan;
- en el análisis del ecosistema, las plagas que amenazan a sus miembros, qué miembros ya la combaten, qué planta del ecosistema la favorece y qué plantas del catálogo ayudarían.

### Tipos no enlazados, y por qué

- «Repels pests», «Said to deter cabbage pests…» y «Aromatic plant said to confuse cabbage pests» (11, 129, 147): no dicen qué plaga, y asignarles una sería inventar.
- «Attracts predators» (88): no dice de qué plaga.
- «Chive spray reduces downy mildew» en el grosellero (77): casi seguro se refiere al oídio americano, porque la RHS no cita el mildiu entre las enfermedades del grosellero. No se ha enlazado a ninguno de los dos.
- «Very much likes - asparagus roots kill the nematode trichodorus» (28): *Trichodorus* no es el nematodo agallador ni el de quiste, y no hay ficha.
- «Protects from curlicues» (80): no está claro qué es *curlicues*.
- «Hides from pigeons», «Deters birds» (1, 81): no son plagas del inventario.
- Septoriosis y roya del apio (46, 48): no se ha encontrado una ficha de extensión accesible.

## Límites que conviene conocer

- **Muchas enfermedades no tienen tratamiento en la ficha.** No es un hueco: la RHS dice expresamente que en Reino Unido no hay fungicidas para aficionados contra mildiu, hernia, fusariosis, verticilosis, sarnas o botritis, y desaconseja los que hay contra oídio, moteado o mancha negra. Para esas fichas la estrategia es preventiva. En España sí se usan cobre y azufre de forma habitual, pero no se han añadido sin una fuente española que lo diga para cada caso.
- **La RHS desaconseja plaguicidas incluso ecológicos** contra pulgones, babosas y oídio, porque reducen la biodiversidad. Está en las notas de cada ficha.
- **Las guías del MAPA** sólo se han podido leer en parte desde aquí (el servidor rechaza la descarga automática de la mayoría). Sólo se ha usado el texto leído literalmente.
- **Hospedantes**: son los que la fuente nombra, traducidos al catálogo. Cuando la fuente dice «y otras brásicas», se han incluido todas las coles del catálogo.
