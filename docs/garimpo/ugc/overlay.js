// Renderiza a camada transparente (PNG com alpha) quadro a quadro. Uso: node overlay.js pagina.html outdir fps "lista,de,quadros"
const {chromium}=require('playwright');(async()=>{const [f,out,fps,only]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('file://'+f);await p.waitForTimeout(1500);
const dur=await p.evaluate(()=>window.DUR);const F=Math.ceil(dur*fps);const list=only?only.split(',').map(Number):[...Array(F).keys()];
for(const i of list){await p.evaluate(t=>window.render(t),i/fps);await p.screenshot({path:`${out}/o${String(i).padStart(4,'0')}.png`,omitBackground:true});}
console.log('dur',dur,'frames',list.length,errs);await b.close()})();
