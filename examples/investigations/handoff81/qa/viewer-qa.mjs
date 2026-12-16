import {chromium} from '/opt/homebrew/lib/node_modules/playwright/index.mjs';
import {pathToFileURL} from 'node:url';
import assert from 'node:assert/strict';
const browser=await chromium.launch({channel:'chrome',headless:true});
try{
 for(const width of [1280,390,768,320]){
   const p=await browser.newPage({viewport:{width,height:895},offline:true});
   const errors=[];p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(3500);
   await p.goto(pathToFileURL(process.argv[2]+'/ORCIRA-transfer.html').href);
   assert.deepEqual(errors,[]);
   const over=async()=>assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth),0);
   await over();await p.screenshot({path:'view'+width+'.png'});
   assert.equal(await p.locator('[data-miss]').count(),12);
   await p.click('#briefJump');await over();assert.equal(await p.locator('#briefClaims .item').count(),3);await p.click('#briefBox summary');
   await p.click('#gap');assert.match(await p.innerText('#detail'),/No step cited/);
   await p.click('#detail [data-ref=E1]');await p.click('#back');await p.click('#close');
   await p.click('#path summary');await p.click('#visits [data-ref=S1]');await over();await p.click('#close');
   await p.click('#path summary');await p.selectOption('#metric','allThree');await p.click('[data-pair=JA]');
   await p.click('[data-miss="0"]');await p.click('#record');await p.click('#detail [data-ref=F1]');
   await p.click('#detail [data-ref^=S]');await p.click('#detail [data-ref^=E]');await p.click('#close');
   const stats=await p.evaluate(()=>{
      let readings=0,steps=0,explicit=0,references=0;
      for(const b of document.querySelectorAll('[data-packet]')){
        b.click();
        for(const elem of document.querySelectorAll('#matrix [data-pair]')){
          document.querySelector('[data-pair="'+elem.dataset.pair+'"]').click();
          if(!document.getElementById('briefText').textContent || document.querySelectorAll('#claims article').length!==3) throw Error('Probe count');
          if(document.body.innerText.includes('undefined'))throw Error('Missing text');
          if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow');
          readings++;steps+=document.querySelectorAll('#visits .item').length;
          explicit+=document.querySelectorAll('#claims article:not(.check)').length;
          references+=document.querySelectorAll('#claims button[data-ref]').length;
        }
      }
      return {readings,steps,explicit,references};
   });
   assert.equal(stats.steps,615);assert.equal(stats.explicit,150);assert.equal(stats.readings,54);assert.deepEqual(errors,[]);
   console.log(width,stats);
   await p.close();
 }
}finally{await browser.close()}
