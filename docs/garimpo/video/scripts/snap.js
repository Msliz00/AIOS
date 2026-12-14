const {chromium}=require('playwright');(async()=>{const [f,out,...ts]=process.argv.slice(2);const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});const errs=[];p.on('pageerror',e=>errs.push(e.message));await p.goto('file://'+f);await p.waitForTimeout(1500);
for(const t of ts){await p.evaluate(t=>window.render(t),+t);await p.screenshot({path:`${out}-${t}.jpg`,type:'jpeg',quality:70});}
console.log(errs,await p.evaluate(()=>window.DUR));await b.close()})();
