// Regenera las capturas de los README (docs/img/) con la app real.
//   npm i -D playwright && npx playwright install chromium
//   node web/tools/capturas.mjs
// Ecosistema de ejemplo: tomate, albahaca, cebolla, zanahoria, lechuga, caléndula,
// judía de enrame, ajo, borraja e hinojo (el hinojo aporta relaciones perjudiciales).
import { chromium } from 'playwright';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.join(ROOT, 'docs', 'img') + path.sep;
const URL = pathToFileURL(path.join(ROOT, 'web', 'index.html')).href + '#p=33,53,4,37,42,170,24,2,55,63';
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: 'es-ES', colorScheme: 'light' });
const p = await ctx.newPage();
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto(URL); await p.waitForTimeout(3000);
await p.click('#disclaimer-ok'); await p.waitForTimeout(300);
await p.screenshot({ path: OUT + '01-vista-general.png' });
// grafo: enlace rojo fijado
const n = await p.locator('#graph path.gedge').count();
let idx = -1;
for (let i = 0; i < n; i++) if ((await p.locator('#graph path.gedge').nth(i).getAttribute('class')).includes('bad')) { idx = i; break; }
const pt = await p.locator('#graph path.gedge').nth(idx).evaluate(e => { const L = e.getTotalLength(); const q = e.getPointAtLength(L * 0.5); const m = e.getScreenCTM(); return { x: q.x * m.a + m.e, y: q.y * m.d + m.f }; });
await p.mouse.click(pt.x, pt.y); await p.waitForTimeout(600);
const panel = p.locator('#view-graph').locator('..');
await panel.screenshot({ path: OUT + '02-grafo.png' });
// ficha de planta: Tomate
await p.locator('#tab-plant').click();
await p.locator('.card-main', { hasText: /^Tomate$/ }).first().click(); await p.waitForTimeout(500);
await p.setViewportSize({ width: 1440, height: 1300 });
await p.locator('#view-plant').locator('..').screenshot({ path: OUT + '03-ficha-planta.png' });
await p.setViewportSize({ width: 1440, height: 900 });
// plano
await p.click('#vtab-plan'); await p.waitForTimeout(400);
const dims = p.locator('#view-plan input[type=number]');
await dims.nth(0).fill('4'); await dims.nth(0).press('Tab'); await dims.nth(1).fill('3'); await dims.nth(1).press('Tab');
await p.waitForTimeout(300);
await p.getByRole('button', { name: 'Volcar desde el grafo' }).click(); await p.waitForTimeout(800);
await p.getByLabel('Mostrar beneficios').check(); await p.waitForTimeout(400);
await p.setViewportSize({ width: 1440, height: 1000 });
await p.locator('#view-plan').locator('..').screenshot({ path: OUT + '04-plano.png' });
// calendario
await p.click('#vtab-cal'); await p.waitForTimeout(400);
await p.locator('#view-cal').locator('..').screenshot({ path: OUT + '05-calendario.png' });
// plagas
await p.click('#vtab-graph');
await p.click('#tab-pests'); await p.waitForTimeout(300);
await p.locator('#view-pests button', { hasText: 'Araña roja' }).first().click(); await p.waitForTimeout(400);
await p.locator('#view-pests').locator('..').screenshot({ path: OUT + '06-plagas.png' });
// móvil
const m = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, locale: 'es-ES', isMobile: true, hasTouch: true });
const mp = await m.newPage();
await mp.goto(URL); await mp.waitForTimeout(3000);
await mp.click('#disclaimer-ok'); await mp.waitForTimeout(300);
await mp.locator('#view-graph').scrollIntoViewIfNeeded(); await mp.waitForTimeout(300);
await mp.screenshot({ path: OUT + '07-movil.png' });
await b.close();
