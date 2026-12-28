process.chdir(require('fs').mkdirSync(__dirname+'/salida',{recursive:true})||__dirname+'/salida');
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
await Promise.all([['m',390,844],['d',1280,800]].map(async([n,w,h])=>{const p=await b.newPage({viewport:{width:w,height:h},hasTouch:n=='m'});p.setDefaultTimeout(4000);p.on('pageerror',e=>console.log('ERR',n,e.message));p.on('console',m=>m.type()=='error'&&console.log(n,m.text()));
const S=x=>p.screenshot({path:`${n}-${x}.png`});try{
await p.goto('file://'+require('path').resolve(__dirname,'../index.html'));await p.waitForTimeout(500);await S(1);
await p.click('[data-plan=cena]');await p.waitForTimeout(150);await S(2);await p.waitForTimeout(900);await S(3);
await p.mouse.move(w*.7,300);await p.mouse.down();for(let i=1;i<8;i++)await p.mouse.move(w*.7-i*18,300);await p.waitForTimeout(80);await S(4);await p.mouse.up();await p.waitForTimeout(700);
await p.click('[data-otra]');await p.waitForTimeout(900);await S(5);await p.click('[data-pongo]');await p.waitForTimeout(800);await S(6);await p.click('.hecho [data-volver]');await p.waitForTimeout(500);await S(7);
await p.click('#ver-todos');await p.waitForTimeout(500);await S(8);}catch(e){console.log(n,e.message.slice(0,300))}
console.log(n,await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth))}));await b.close()})()
