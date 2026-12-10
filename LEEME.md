# CPlant

*[English version](README.md)*

**Diseña ecosistemas de plantas compañeras y mira cómo se relacionan.**
Funciona en el navegador, también en el móvil, sin instalar nada:

### 👉 [rpdaniels.github.io/CPlant](https://rpdaniels.github.io/CPlant/)

![Vista general de CPlant: catálogo, grafo del ecosistema y análisis](docs/img/01-vista-general.png)

CPlant reúne un catálogo de 180 plantas de huerto, frutales y aromáticas (con especial atención al clima mediterráneo y subtropical de la costa andaluza), unas 1.500 relaciones entre ellas y 78 fichas de plagas y enfermedades. Eliges plantas, las juntas en un ecosistema y la app te dice cuáles se ayudan, cuáles se perjudican, qué más podrías añadir, cómo repartirlas en el terreno y cuándo sembrarlas.

Cada dato lleva su fuente y su grado de confianza. Muchas relaciones entre plantas son tradicionales y no están probadas, y la app lo indica. Es una herramienta orientativa: comprueba la información antes de plantar.

## Qué puedes hacer

### Montar un ecosistema

En el **catálogo** (izquierda) buscas por nombre en español, inglés, francés o latín, o filtras por grupo. Con **+** añades la planta al ecosistema. En cuanto hay alguna, el catálogo se colorea: azul lo que ya está, verde lo recomendado y rojo las amenazas.

La pestaña **Análisis** (derecha) lista los conflictos dentro del ecosistema, las plantas recomendadas, ordenadas por cuántos miembros benefician, y las amenazas.

Los ecosistemas se guardan en el navegador, se exportan e importan en JSON y se comparten con un enlace.

### Ver las relaciones en el grafo

![Grafo del ecosistema con la descripción de una relación perjudicial](docs/img/02-grafo.png)

Las plantas que se benefician se acercan y las que se perjudican se alejan. Flecha verde: beneficia; roja: perjudica; ámbar: la pareja tiene relaciones de los dos signos; discontinua: sin verificar. Al tocar una flecha aparece el motivo, la confianza y la fuente (en la captura, el hinojo inhibe al tomate según la lista de plantas compañeras de Wikipedia, una relación tradicional). Las plantas se pueden arrastrar, y el filtro *Mostrar relaciones* oculta las de menos confianza.

### Consultar la ficha de una planta

<img src="docs/img/03-ficha-planta.png" alt="Ficha del tomate con datos de cultivo y plantas que le benefician" width="420" align="right">

La ficha reúne el **nicho de cultivo** (familia, ciclo, exigencia, helada, sol, suelo, riego, pH, marco, calendario…) con la fuente de cada dato, y las listas de **qué la beneficia, qué la perjudica y a quién beneficia o perjudica ella**, con el motivo y la confianza (*tradicional*, *investigación*, *extensión agraria*, *sin verificar*).

Desde *Editar planta* se puede cambiar el catálogo: crear, modificar o borrar plantas y relaciones, y completar su calendario a mano. Los cambios se guardan en el navegador y la pestaña **Cambios** los exporta en JSON.

En la pestaña **Sitio** se describen el terreno y las fechas de helada. Con *Sólo plantas aptas para el sitio*, el catálogo y las recomendaciones ocultan lo que no encaja.

<br clear="right">

### Repartir las plantas en el plano

![Plano de 4 × 3 m volcado desde el grafo, con los beneficios entre vecinas](docs/img/04-plano.png)

El **plano** trabaja en metros, con bancales y temporadas. *Volcar desde el grafo* coloca una planta de cada especie siguiendo la forma del grafo, respetando los marcos y separando las que se perjudican. Después se ajusta arrastrando. La app avisa de vecinas que se perjudican, de plantas más juntas que su marco y de problemas de rotación entre temporadas.

### Saber cuándo sembrar

![Calendario por meses del ecosistema, con fuentes andaluzas](docs/img/05-calendario.png)

El **calendario por meses** muestra semillero, siembra, trasplante, cosecha y floración por quincenas. Usa, por orden: lo que hayas puesto a mano, el calendario de huertos escolares de la Junta de Andalucía (2021), la estadística del MAPA para Málaga y Andalucía, el de aromáticas de Plantea y, sólo si no hay fuente española, la tabla de la Universidad de California para la costa sur. Cada fila dice de dónde sale. También hay un modo **por heladas del sitio**, en semanas respecto a la última y la primera helada.

### Identificar plagas y enfermedades

<img src="docs/img/06-plagas.png" alt="Ficha de la araña roja con plantas afectadas y prevención" width="420" align="right">

La pestaña **Plagas** es un inventario de 78 fichas con síntomas, plantas afectadas, prevención y tratamiento. Lo ecológico va primero y lo convencional se marca. Las fuentes principales son las guías de gestión integrada del MAPA, la RAIF de la Junta de Andalucía, la RHS y la Universidad de California.

Las fichas se cruzan con las relaciones: qué plantas repelen la plaga, atraen a sus enemigos naturales o la favorecen. El análisis del ecosistema avisa de las plagas que afectan a sus plantas.

<br clear="right">

### En el móvil

<img src="docs/img/07-movil.png" alt="CPlant en un móvil: grafo del ecosistema" width="300">

La misma app se adapta a la pantalla del móvil.

### Idiomas

Español, inglés y francés, con el selector de arriba a la derecha. El modo oscuro se activa solo si el sistema lo usa.

## Usarla sin internet

Hay dos formas:

- Descargar el repositorio y abrir `web/index.html` con doble clic.
- Generar un único archivo HTML con todo dentro, que se puede enviar por correo o WhatsApp y se abre sin conexión:

  ```bash
  python web/tools/build_single_html.py   # crea dist/CPlant.html (~1,8 MB)
  ```

Lo que guarde cada persona se queda en su navegador. Para pasárselo a otra, *Exportar* e *Importar*.

## Para quien quiera modificarla

La app es HTML, CSS y JavaScript sin dependencias ni compilación. Los datos se generan con scripts de Python a partir de la base de datos y los CSV del repositorio:

| Carpeta o archivo | Contenido |
|---|---|
| `web/` | la app (`index.html`, `app.js`, `core.js`, `design*.js`, `pests.js`), sus datos generados (`web/data/`), miniaturas (`web/img/`), tests y exportadores (`web/tools/`) |
| `CPlants.db`, `CPlants.db_es.zip` | catálogo y relaciones en SQLite, en inglés y en español. Es la fuente de `web/data/cplant.js` |
| `image/` | imágenes originales de las plantas, de las que salen las miniaturas |
| `data/` | datos de cultivo, calendario, contexto de relaciones, rotaciones, plagas y traducción francesa (`data/fr/`), cada dato con su fuente |
| `tools/` | scripts para mantener los datos: revisar relaciones, añadir plantas y plagas, leer los calendarios oficiales, aplicar a la BD los cambios exportados desde la web |
| `docs/` | notas sobre la revisión de relaciones, las plantas mediterráneas y las plagas |

La guía técnica (cómo regenerar los datos, el francés, los CSV de diseño y los tests) está en [web/README.md](web/README.md).

```bash
node --test web/tests/*.test.js          # tests
python -m http.server -d web 8000        # servirla en http://localhost:8000
```

## Versión de escritorio

CPlant empezó como una aplicación de escritorio en Python y Tkinter. La web la sustituye y hace todo lo que hacía aquélla. El código antiguo se retiró en diciembre de 2026 y sigue disponible en el historial del repositorio: [última versión con Tkinter](https://github.com/RPDaniels/CPlant/tree/8630e27).

## Licencia

[MIT](LICENSE)
