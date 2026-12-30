// La gorra es opcional: se gira, se guarda, se filtra y al eliminarla el look sigue
const {chromium} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 390, height: 844}});
  const ok = (n, v) => { console.log(v ? 'ok  ' : 'FAIL', n); if (!v) process.exitCode = 1; };
  p.on('pageerror', e => ok('error ' + e.message, false)); p.setDefaultTimeout(4000);
  const db = () => p.evaluate(() => JSON.parse(localStorage['miCloset.v1']));
  // datos guardados antes de que hubiera gorras
  await p.addInitScript(() => localStorage['miCloset.v1'] ||= JSON.stringify({armar: {capas: [], arriba: 'ckmono', pants: 'pcafe', calzado: 'on', base: false}, looks: [{id: 'viejo', propio: true, nombre: 'Viejo', capas: [], arriba: 'ckmono', pants: 'pmarino', calzado: 'on', tags: [], tip: ''}]}));
  await p.goto('file://' + path.resolve(__dirname, '../index.html') + '#armar'); await p.waitForTimeout(500);
  ok('empieza sin gorra', await p.locator('.riel.gorra .sin').isVisible());
  await p.click('.riel.gorra [data-gira="1"]'); await p.waitForTimeout(900); ok('girar pone la primera', (await db()).armar.gorra === 'nynegra');
  await p.click('#guardar-look'); await p.waitForTimeout(200); ok('se guarda con gorra', (await db()).looks.at(-1).gorra === 'nynegra');
  await p.click('.riel.gorra [data-gira="-1"]'); await p.waitForTimeout(900); ok('se puede quitar', (await db()).armar.gorra === '');
  await p.evaluate(() => location.hash = 'todos'); await p.waitForTimeout(400); ok('looks viejos siguen', (await p.innerText('#conteo')).startsWith('46'));
  await p.click('[data-f=gorra][data-v=estrella]'); await p.waitForTimeout(400); ok('filtro por gorra', (await p.innerText('#conteo')).startsWith('3'));
  await p.evaluate(() => location.hash = 'closet'); await p.waitForTimeout(400);
  await p.click('[data-prenda=estrella]'); await p.click('[data-quita=estrella]'); await p.waitForTimeout(500);
  ok('eliminarla no borra looks', (await p.innerText('#resumen')).includes('32 prendas, 46 looks'));
  await b.close();
})();
