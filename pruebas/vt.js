process.chdir(require('fs').mkdirSync(__dirname+'/salida',{recursive:true})||__dirname+'/salida');
const {chromium} = require('playwright');
(async () => {
  const b = await chromium.launch();
  const ok = (n, v) => console.log(v ? 'ok  ' : 'FAIL', n);
  const casos = [['closet', '[data-prenda=poloblanca]', 'a'], ['todos', '#grupos [data-hoja=o02]', 'b'], ['cena', '[data-volver]', 'c']];
  await Promise.all(casos.map(async ([h, s, n]) => {
    const p = await b.newPage({viewport: {width: 390, height: 844}});
    p.on('pageerror', e => console.log('ERR', e.message));
    await p.goto('file://'+require('path').resolve(__dirname,'../index.html')+'#' + h);
    await p.waitForTimeout(500);
    await p.locator(s).first().scrollIntoViewIfNeeded();
    await p.waitForTimeout(200);
    await p.evaluate(s => {
      const f = document.startViewTransition.bind(document);
      const pseudo = () => document.getAnimations().filter(a => a.effect.pseudoElement?.startsWith('::view-transition'));
      window.P = pseudo;
      document.startViewTransition = cb => {
        const t = f(cb);
        t.ready.then(() => pseudo().forEach(a => { a.pause(); a.currentTime = 130; }), e => { window.E = String(e); });
        return t;
      };
      document.querySelector(s).click();
    }, s);
    await p.waitForTimeout(500);
    await p.screenshot({path: `vt-${n}.png`});
    const cuantas = await p.evaluate(() => { const l = P(); l.forEach(a => a.finish()); return l.length; });
    await p.waitForTimeout(400);
    ok(`viaje ${n} (${cuantas} animaciones)`, cuantas > 0 && await p.evaluate(() => !window.E && !document.documentElement.classList.contains('vt') && ![...document.querySelectorAll('*')].some(e => e.style.viewTransitionName)));
    await p.screenshot({path: `vt-${n}2.png`});
  }));
  await b.close();
})();
