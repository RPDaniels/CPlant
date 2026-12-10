# CPlant

*[Versión en español](LEEME.md)*

**Design companion-plant ecosystems and see how the plants relate to each other.**
It runs in the browser, on mobile too, with nothing to install:

### 👉 [rpdaniels.github.io/CPlant](https://rpdaniels.github.io/CPlant/)

![CPlant overview: catalog, ecosystem graph and analysis](docs/img/01-vista-general.png)

*Screenshots are of the Spanish interface; the app is also available in English and French.*

CPlant brings together a catalog of 180 vegetables, fruit trees and herbs (with special attention to the Mediterranean and subtropical climate of southern Spain), about 1,500 relations between them and 78 pest and disease sheets. You pick plants, group them into an ecosystem, and the app tells you which ones help each other, which ones harm each other, what else you could add, how to lay them out on the ground and when to sow them.

Every data point carries its source and a confidence level. Many plant relations are traditional and unproven, and the app says so. It is a guidance tool: check the information before planting.

## What you can do

### Build an ecosystem

In the **catalog** (left) you search by Spanish, English, French or Latin name, or filter by group. **+** adds the plant to the ecosystem. As soon as there is one, the catalog is colored: blue for members, green for recommended plants and red for threats.

The **Analysis** tab (right) lists conflicts inside the ecosystem, recommended plants sorted by how many members they help, and threats.

Ecosystems are saved in the browser, exported and imported as JSON, and shared with a link.

### See the relations in the graph

![Ecosystem graph with the description of a harmful relation](docs/img/02-grafo.png)

Plants that help each other are pulled together and plants that harm each other are pushed apart. Green arrow: helps; red: harms; amber: the pair has relations of both signs; dashed: unverified. Tapping an arrow shows the reason, the confidence and the source (in the screenshot, fennel inhibits tomato according to Wikipedia's list of companion plants, a traditional relation). Plants can be dragged, and the *Show relations* filter hides low-confidence ones.

### Read a plant sheet

<img src="docs/img/03-ficha-planta.png" alt="Tomato sheet with growing data and plants that help it" width="420" align="right">

The sheet gathers the plant's **growing niche** (family, life cycle, feeding needs, frost tolerance, sun, soil, watering, pH, spacing, calendar…) with the source of every value, and lists **what helps it, what harms it and what it helps or harms**, with the reason and the confidence (*traditional*, *research*, *extension service*, *unverified*).

*Edit plant* changes the catalog: create, modify or delete plants and relations, and fill in their calendar by hand. Changes are kept in the browser and the **Changes** tab exports them as JSON.

The **Site** tab describes your plot and frost dates. With *Only plants suited to the site*, the catalog and the recommendations hide what does not fit.

<br clear="right">

### Lay the plants out on a plan

![4 × 3 m plan filled from the graph, showing benefits between neighbours](docs/img/04-plano.png)

The **plan** works in metres, with beds and seasons. *Lay out from graph* places one plant of each species following the shape of the graph, respecting spacing and keeping apart the plants that harm each other. Then you adjust by dragging. The app warns about harmful neighbours, plants closer than their spacing and rotation problems between seasons.

### Know when to sow

![Monthly calendar of the ecosystem, from Andalusian sources](docs/img/05-calendario.png)

The **by month (Spain)** calendar shows seedbed, sowing, transplanting, harvest and flowering by half-months. It uses, in order: what you entered by hand, the Junta de Andalucía school-garden calendar (2021), the Spanish Ministry of Agriculture (MAPA) statistics for Málaga and Andalusia, Plantea's herb calendar and, only when there is no Spanish source, the University of California table for the southern coast. Each row says where it comes from. There is also a **by the site's frosts** mode, in weeks relative to the last and first frost.

### Identify pests and diseases

<img src="docs/img/06-plagas.png" alt="Two-spotted spider mite sheet with affected plants and prevention" width="420" align="right">

The **Pests** tab is an inventory of 78 sheets with symptoms, affected plants, prevention and treatment. Organic methods come first and conventional ones are flagged. The main sources are the MAPA integrated pest management guides, the Junta de Andalucía RAIF network, the RHS and the University of California.

The sheets are linked to the relations: which plants repel the pest, attract its natural enemies or favour it. The ecosystem analysis warns about pests that affect its plants.

<br clear="right">

### On mobile

<img src="docs/img/07-movil.png" alt="CPlant on a phone: ecosystem graph" width="300">

The same app adapts to a phone screen.

### Languages

Spanish, English and French, from the selector at the top right. Dark mode follows the system setting.

## Using it offline

Two ways:

- Download the repository and double-click `web/index.html`.
- Build a single HTML file with everything inside, which can be sent by email or messaging and opens offline:

  ```bash
  python web/tools/build_single_html.py   # creates dist/CPlant.html (~1.8 MB)
  ```

Whatever each person saves stays in their browser. To pass it on, use *Export* and *Import*.

## For developers

The app is plain HTML, CSS and JavaScript, with no dependencies and no build step. Its data is generated by Python scripts from the repository's database and CSV files:

| Folder or file | Contents |
|---|---|
| `web/` | the app (`index.html`, `app.js`, `core.js`, `design*.js`, `pests.js`), its generated data (`web/data/`), thumbnails (`web/img/`), tests and exporters (`web/tools/`) |
| `CPlants.db`, `CPlants.db_es.zip` | catalog and relations in SQLite, in English and Spanish. Source of `web/data/cplant.js` |
| `image/` | original plant images, from which the thumbnails are made |
| `data/` | growing data, calendar, relation context, rotations, pests and French translation (`data/fr/`), each value with its source |
| `tools/` | data maintenance scripts: relation review, adding plants and pests, reading the official calendars, applying changes exported from the web to the database |
| `docs/` | notes (in Spanish) on the relation review, the Mediterranean plants and the pests |

The technical guide (regenerating data, French, design CSVs, tests) is in [web/README.md](web/README.md) (in Spanish).

```bash
node --test web/tests/*.test.js          # tests
python -m http.server -d web 8000        # serve it at http://localhost:8000
```

## Desktop version

CPlant started as a desktop application in Python and Tkinter. The web app replaces it and does everything it did. The old code was removed in December 2026 and is still available in the repository history: [last version with Tkinter](https://github.com/RPDaniels/CPlant/tree/8630e27).

## License

[MIT](LICENSE)
