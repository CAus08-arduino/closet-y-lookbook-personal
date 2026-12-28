// Todos los outfits deben ser distintos y dar Excelente en el motor de reglas
const fs = require('fs'), path = require('path'), {chromium} = require('playwright');
(async () => {
  const html = fs.readFileSync(path.join(__dirname, '../index.html'), 'utf8'), i = html.lastIndexOf('ir();\n}');
  if (i < 0) throw Error('No encuentro el arranque de la app');
  const dir = path.join(__dirname, 'salida'), f = path.join(dir, 'reglas.html');
  fs.mkdirSync(dir, {recursive: true}); fs.writeFileSync(f, html.slice(0, i) + 'window.T={outfits,evaluar,firma};' + html.slice(i));
  const b = await chromium.launch(), p = await b.newPage(); await p.goto('file://' + f);
  const r = await p.evaluate(() => { const o = T.outfits(); return {n: o.length, unicos: new Set(o.map(T.firma)).size, malos: o.map(x => [x.id, T.evaluar(x).n]).filter(x => x[1] !== 'Excelente')}; });
  const ok = r.n === r.unicos && !r.malos.length; console.log(ok ? 'ok  ' : 'FAIL', JSON.stringify(r)); await b.close(); process.exitCode = ok ? 0 : 1;
})();
