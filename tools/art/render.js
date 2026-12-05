const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({viewport:{width:256,height:256}});
  fs.mkdirSync(path.join(__dirname,'png'),{recursive:true});
  for (const f of fs.readdirSync(path.join(__dirname,'svg'))) {
    const svg = fs.readFileSync(path.join(__dirname,'svg',f),'utf8');
    await p.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await p.locator('svg').screenshot({path: path.join(__dirname,'png',f.replace('.svg','.png')), omitBackground:true});
  }
  await b.close();
})();
