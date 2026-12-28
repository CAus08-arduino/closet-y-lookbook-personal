process.chdir(require('fs').mkdirSync(__dirname+'/salida',{recursive:true})||__dirname+'/salida');
// Interrumpe cada gesto a medio camino y mide si obedece al dedo
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ok = (n, v, x = '') => console.log(v ? 'ok  ' : 'FAIL', n, x);
  const abre = async (h, op = {}) => {
    const p = await b.newPage({viewport: {width: 390, height: 844}, ...op});
    p.setDefaultTimeout(4000);
    p.on('pageerror', e => console.log('ERR', e.message));
    await p.goto('file://'+require('path').resolve(__dirname,'../index.html')+'#' + h);
    await p.waitForTimeout(700);
    return p;
  };
  const ty = p => p.evaluate(() => new DOMMatrix(getComputedStyle(document.getElementById('hoja')).transform).m42);
  const tx = p => p.evaluate(() => new DOMMatrix(getComputedStyle([...document.querySelectorAll('.carta:not(.fuera):not(.detras)')].at(-1)).transform).m41);
  const abierta = p => p.evaluate(() => document.getElementById('hoja').open);
  const casos = {
    async hojaSigue() {
      const p = await abre('closet');
      await p.locator('[data-prenda=poloblanca]').click(); await p.waitForTimeout(800);
      const c = await p.locator('[data-asa]').boundingBox(), y = c.y + 12;
      await p.mouse.move(195, y); await p.mouse.down(); await p.mouse.move(195, y + 60); await p.mouse.move(195, y + 120);
      await p.waitForTimeout(40);
      const d = await ty(p); ok('la hoja va pegada al dedo', Math.abs(d - 120) < 4, `dedo 120, hoja ${Math.round(d)}`);
      await p.waitForTimeout(100); await p.mouse.up(); await p.waitForTimeout(600); ok('suelta corta: regresa', await abierta(p) && Math.abs(await ty(p)) < 1);
      await p.mouse.move(195, y); await p.mouse.down(); await p.mouse.move(195, y + 40); await p.mouse.move(195, y + 110); await p.mouse.up(); await p.waitForTimeout(500);
      ok('jalon rapido: cierra', !await abierta(p));
    },
    async cartaAtrapada() {
      const p = await abre('cena');
      await p.mouse.move(150, 350); await p.mouse.down(); await p.mouse.move(170, 350); await p.mouse.move(250, 350); await p.waitForTimeout(80); await p.mouse.up();
      await p.waitForTimeout(60);
      const antes = await tx(p);
      await p.mouse.move(200, 350); await p.mouse.down(); await p.mouse.move(210, 350); await p.mouse.move(211, 350);
      const x1 = await tx(p); await p.mouse.move(271, 350); await p.waitForTimeout(30); const x2 = await tx(p);
      ok('la carta se atrapa a medio regreso', Math.abs(x2 - x1 - 60) < 6, `dedo 60, carta ${Math.round(x2 - x1)} (venia en ${Math.round(antes)})`);
      await p.waitForTimeout(80); await p.mouse.up(); await p.waitForTimeout(700); ok('y vuelve a su lugar', Math.abs(await tx(p)) < 1);
    },
    async cierraYabre() {
      const p = await abre('closet');
      await p.locator('[data-prenda=poloblanca]').click(); await p.waitForTimeout(800);
      const r = await p.evaluate(async () => {
        const h = document.getElementById('hoja'), otro = h.querySelector('[data-hoja]');
        h.querySelector('[data-cierra]').click(); await new Promise(k => setTimeout(k, 80)); otro.click(); await new Promise(k => setTimeout(k, 700));
        return h.open;
      });
      ok('abrir otra mientras cierra', r);
      await p.keyboard.press('Escape'); await p.waitForTimeout(400); ok('Escape cierra', !await abierta(p));
      await p.locator('[data-prenda=poloblanca]').click(); await p.waitForTimeout(120); await p.keyboard.press('Escape'); await p.waitForTimeout(700);
      ok('Escape a media apertura', !await abierta(p) && await p.evaluate(() => document.activeElement.dataset.prenda === 'poloblanca'));
    },
    async ruletaSalta() {
      const p = await abre('lookbook');
      await p.click('.azar'); await p.waitForTimeout(250);
      const g = () => p.evaluate(() => !document.getElementById('ruleta').hidden);
      const estaba = await g(); await p.mouse.click(195, 350); await p.waitForTimeout(150);
      ok('un toque salta la ruleta', estaba && !await g());
    },
    async reducido() {
      const p = await abre('closet', {reducedMotion: 'reduce'});
      const r = await p.evaluate(async () => {
        document.querySelector('[data-prenda=poloblanca]').click(); await new Promise(k => requestAnimationFrame(() => requestAnimationFrame(k)));
        const h = document.getElementById('hoja'), s = getComputedStyle(h); const m = [Number(s.opacity), s.transform];
        await new Promise(k => setTimeout(k, 400)); return {m, fin: getComputedStyle(h).opacity};
      });
      ok('movimiento reducido: funde sin moverse', r.m[0] < 1 && r.m[1] === 'none' && r.fin === '1', JSON.stringify(r));
    }
  };
  await Promise.all(Object.entries(casos).map(([n, f]) => f().catch(e => console.log('FAIL', n, e.message.slice(0, 160)))));
  await b.close();
})();
