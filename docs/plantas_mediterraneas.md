# Plantas mediterráneas y subtropicales

Se añaden 31 plantas al catálogo: las 28 de la lista mediterránea (naranjo y limonero por separado) y tres subtropicales que se cultivan en la costa de Málaga (aguacate, chirimoyo y mango).

```
python tools/add_plants.py CPlants.db
python tools/add_plants.py CPlants.db_es.zip --lang es
python tools/import_ncsu_toolbox.py data/fuentes/ncsu_toolbox.json
python tools/add_pests_mediterranean.py
python tools/add_pests_subtropical.py
python tools/add_relations_subtropical.py CPlants.db
python tools/add_relations_subtropical.py CPlants.db_es.zip --lang es
python web/tools/export_data.py && python web/tools/export_design_data.py && python web/tools/export_pests.py
```

Los scripts son idempotentes. `add_plants.py` se aplica después de `tools/review_relations.py` y usa ids fijos (plantas 153–183, tipos de relación 186–196), iguales en las dos bases de datos. También retira la planta genérica "Cítricos" (id 107), como se explica abajo.

| Grupo | Plantas |
|---|---|
| Frutales | Olivo, Almendro, Granado, Algarrobo, Níspero, Pistachero, Naranjo, Limonero, Aguacate, Chirimoyo, Mango |
| Leguminosas | Garbanzo, Lenteja, Veza común, Altramuz, Alfalfa |
| Hortalizas | Boniato, Cardo, Alcaparra, Chufa |
| Flores | Caléndula, Aliso marítimo |
| Aromáticas | Orégano, Santolina, Cantueso |
| Silvestres | Lentisco, Retama, Mirto, Madroño, Aladierno, Chumbera |

La antigua "Caléndula" del catálogo era *Tagetes* (Marigold). Ahora se llama **Tagete**, y "Caléndula" es *Calendula officinalis*.

## Imágenes

Son ilustraciones dibujadas para CPlant con el mismo estilo que el resto del catálogo: clip-art con brillo, contorno suave y sombra, sobre fondo transparente. No se han usado fotos porque Wikimedia Commons no era accesible desde el entorno de trabajo, y las fotos tampoco encajaban con el estilo del catálogo.

El código que las genera está en `tools/art/`: `draw_plants.py` dibuja los SVG, `render.js` los pasa a PNG con Playwright y `finish.py` recorta y copia a `image/`. Se publican con la misma licencia que el repositorio, sin atribución a terceros.

## Relaciones (97 nuevas)

Todas llevan fuente y confianza. Ninguna de las nuevas queda como `unverified`.

| Fuente | Confianza | Qué aporta |
|---|---|---|
| [Junta de Andalucía, cubiertas de leguminosas en olivar ecológico](https://www.juntadeandalucia.es/export/drupaljda/cubiertas_vegetales_en_olivar_legumbres.pdf) (Guzmán y Foraster, 2007) | extension | Veza → olivo (+2): fija nitrógeno. Hay que segarla en primavera para que no compita por el agua. |
| [Junta de Andalucía (RAIF), mosca del olivo](https://www.juntadeandalucia.es/agriculturapescaaguaydesarrollorural/raif/wp-content/uploads/2023/09/Recomendaciones-para-la-mosca-del-olivo-24-10-2025.pdf) | extension | Alcaparra → olivo: favorece a los parasitoides de la mosca |
| [Fundación Cajamar / EEZ-CSIC, infraestructuras ecológicas en invernadero](https://www.cajamar.es/storage/documents/007-diseno-de-infraestructuras-ecologicas-en-zonas-invernadas-v1-1436177266-312a2.pdf) (2015) | extension | Aladierno → pimiento: refugio de fitoseidos. Acebuche (olivo) → pimiento: polen para *Orius* y crisopas. |
| [BIOFRUITNET / Ecovalia, plantas mediterráneas en cítricos](https://orgprints.org/id/eprint/44809/3/83_PA_Functional_biodiveristy_Final%20es.pdf) (Vercher, 2022) | extension | Madroño, lentisco, aladierno, laurel, caléndula, aliso marítimo, manzanilla, romero, tomillo y salvia → naranjo y limonero: setos y franjas que albergan enemigos naturales |
| [MAPA, Guía GIP de chirimoyo](https://ihsmsubtropicals.uma.es/downloads/Annona%20cherimola/PDFs/guia%20chirimoyo%20plagas.pdf) (2019) | extension | Higuera, chumbera y parra → chirimoyo (−1): también hospedan la mosca de la fruta |
| [MAPA, Guía GIP de pistacho](https://servicio.mapa.gob.es/es/agricultura/temas/sanidad-vegetal/pistachoactualizacion_metadatos_protegida_tcm30-444529.pdf) (2024) | extension | Girasol → pistachero: cultivo trampa de chinches |
| Wikipedia, List of companion plants | traditional | Orégano, cantueso (la fila "Lavender" incluye *L. stoechas*), altramuz (fila del género *Lupinus*), alfalfa, aliso marítimo, caléndula, boniato–okra, cebolla–lenteja |
| Arizona, The Art of Companion Planting | traditional | Caléndula → brócoli |

Criterio: una guía técnica de un organismo público que nombra el par y el mecanismo da `extension`. Las tablas de asociaciones dan `traditional`. No se ha subido nada a `research`, porque no se pudo leer ningún ensayo publicado sobre estos pares. El de IRTA sobre *Lobularia* y *Tuta absoluta* devolvió "acceso denegado".

**Advertencias de las propias fuentes:**

- Las cubiertas compiten por el agua con el olivo si no se siegan a tiempo, y en clima semiárido su viabilidad baja (Junta de Andalucía; Gómez et al., 2024).
- BIOFRUITNET avisa de que la primera fila de cítricos junto al seto puede producir menos.

**Plantas sin relaciones.** Ninguna fuente consultada cita pares concretos para almendro, granado, algarrobo, níspero, garbanzo, cardo, chufa, santolina, mirto, retama, ni mango. No se han inventado. El aguacate tiene una (ver «Segunda pasada: aguacate y mango»). Cajamar cita la retama como planta "facilitadora" que mejora el suelo, pero sin nombrar un cultivo.

## Ficha de nicho

- **NC State Plant Toolbox** cubre 17 especies: luz, suelo, pH, humedad, drenaje, zona USDA, espacio, ciclo y familia. Están en `data/fuentes/ncsu_toolbox.json` y se importan con `tools/import_ncsu_toolbox.py`.
- **FAO Ecocrop** cubre otras 11: garbanzo, alcaparra, pistachero, lenteja, altramuz, lentisco, chumbera, chirimoyo, mango, almendro (ficha de *Prunus amygdalus*) y veza (ficha de *V. sativa* ssp. *sativa*). Aporta luz, pH óptimo, textura, drenaje, ciclo y, en las leguminosas anuales, la duración del cultivo.
- **Fichas españolas** para las tres que faltaban: aladierno y retama, de la *Guía virtual de especies vegetales* de la Diputación de Cádiz (luz, suelo, pH del aladierno, agua, encharcamiento, porte); alfalfa, del artículo de C. Fuentes en la revista *Agricultura* del MAPA (1993): pH > 6,5, suelos franco-arcillosos, no tolera el encharcamiento, resiste la sequía y el frío, vive 8-10 años.
- La retama no tiene pH numérico: la ficha dice «se adapta bien a cualquiera». El aladierno no lleva dato de heladas porque la ficha dice «no resiste heladas superiores -3ºC» y no se ha querido traducir a una categoría.

Se ha corregido un fallo del importador. Si una ficha marca "ácido" y "alcalino" pero no "neutro", ya no escribe un pH vacío.

## Plagas

**Fichas nuevas:**

- mosca del olivo (Junta de Andalucía);
- chinches, psila y clitra del pistachero (guía GIP de pistacho);
- *Phytophthora cinnamomi* y cotonets del chirimoyo (guía GIP de chirimoyo);
- cochinilla silvestre de la chumbera (Serrano-Montes et al., 2018, Univ. de Granada).

**Fichas ampliadas:**

- mosca de la fruta: naranjo, limonero, chirimoyo, chumbera y parra como hospedantes, y trampeo en chirimoyo;
- araña roja: cítricos, con la cubierta de *Festuca* que favorece a los fitoseidos;
- verticilosis: chirimoyo.

**Segunda pasada** (protocolos de campo y boletines de la Red de Alerta e Información Fitosanitaria de Andalucía, RAIF):

- olivo: polilla del olivo (*Prays oleae*), repilo, abichado y cochinilla violeta; parasitoides concretos de la mosca y su umbral de receptividad; la verticilosis pasa a incluir el olivo;
- almendro: tigre (*Monosteira*), anarsia, gusano cabezudo (*Capnodis*), orugueta, barrenillo, mancha ocre y cribado; también se añade el almendro como hospedante de pulgones (con su umbral), araña roja y monilia.

**Pendiente:** las guías del IHSM de mango y aguacate siguen dando error desde aquí (ver la segunda pasada abajo, hecha con otras fuentes). Del repilo sólo se pudo leer en qué condiciones aparece, no las medidas de control. La cochinilla de la tizne (*Saissetia oleae*) sólo apareció en el resumen automático y no se ha incluido.

## Segunda pasada: aguacate y mango

Fuentes andaluzas: recomendaciones y boletines de la RAIF (ácaro cristalino 2025; aguacate en Cádiz; tropicales en Málaga y Granada), la jornada técnica del IFAPA sobre aguacate y mango (2015), un ensayo del IFAPA sobre embolsado de mango (*Insects*, 2021) y el artículo de Vela et al. sobre neurópteros en aguacate (*Boletín de Sanidad Vegetal*, 2012).

- **Fichas nuevas:** ácaro cristalino, ácaro marrón, seca de ramas, roña, podredumbre blanca (*Rosellinia*), cochinilla blanca del mango, cochinilla de las Seychelles y cochinilla de escudo verde.
- **Fichas ampliadas:** *Phytophthora* (aguacate: patrones tolerantes, barreras secas, solarización), mosca de la fruta (mango) y cotonets (aguacate).
- **Relación nueva:** maíz → aguacate (+1, `extension`, RAIF): sembrado en calles o bordes, su polen alimenta a los fitoseidos que controlan el ácaro cristalino. Tipo 197.
- Sólo medidas no químicas. No se ha usado una revisión colombiana sobre mango porque sólo se pudo leer la mitad y no es de clima mediterráneo.
- **Dudas:** el umbral de Producción Integrada del ácaro cristalino (más del 91 % de hojas con formas móviles) viene del boletín de Cádiz; parece alto y conviene comprobarlo en el reglamento. Los boletines de la RAIF tienen fechas que no cuadran con su URL (el de Málaga dice noviembre de 2026 en una ruta de 2024).
- El oídio y la antracnosis del mango no tienen ficha: las fuentes españolas leídas sólo piden vigilarlos.

## Notas críticas

- **Chumbera** (se mantiene en el catálogo por decisión de Rafa). El Atlas de plantas alóctonas invasoras del MITECO la considera invasora en la cuenca mediterránea: "compite ventajosamente con la vegetación autóctona". La ficha no dice si está en el Catálogo Español de Especies Exóticas Invasoras, así que conviene comprobarlo antes de recomendar plantarla. La propia cochinilla que la está diezmando se ha usado en otros países para controlarla.
- **Se retira "Cítricos"** (género *Citrus*, decisión de Rafa del 29-11-2026). Sus cinco relaciones (ajenjo en los dos sentidos, lavanda, tanaceto y tagete) pasan al naranjo y al limonero con la misma fuente y confianza, porque el dataset y las fuentes hablaban de los cítricos en general. Por eso las dos del ajenjo siguen como `unverified`. En los tres ecosistemas guardados que lo incluían (Macedonia, Autists y Recomienda tomate MAL) lo sustituye el naranjo. La mosca de la fruta pasa a tener como hospedantes el naranjo y el limonero.
- **Acebuche.** La relación olivo → pimiento viene de una ficha que habla del acebuche (olivo silvestre) en setos de invernadero. Es la misma especie, pero el uso es de seto, no de olivar.
- **Zonas USDA.** Las zonas de NC State son orientativas para España. Ecocrop da −1 °C como temperatura letal en reposo para el mango y el chirimoyo.
