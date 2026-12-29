// node test/cover.mjs OUT.png [ex,ey,ez,ax,ay,az] : the picture for the artifact's card, the car alone, 1200 x 750
import { start } from './lib.mjs'; import fs from 'fs';
const [out, view = '40,13.5,33,-1.8,6.2,-14.8'] = process.argv.slice(2), { g, end } = await start({ w: 1200, h: 750 });
await g.evaluate(() => garage.home()); await g.waitForFunction('garage.ready()', { timeout: 120000 });
await g.addStyleTag({ content: 'body>*:not(main){display:none!important}body,html{margin:0;display:block!important;height:100%}#view{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;border:0!important}#view>*:not(#gl):not(#snap){display:none!important}#gl{position:absolute;inset:0;width:100%!important;height:100%!important}' });
await g.evaluate(() => dispatchEvent(new Event('resize'))); await new Promise(r => setTimeout(r, 400));
await g.evaluate(async n => { const d = garage.debug; d.stop(); d.set(3); d.draw(1000, true); d.camera.position.set(n[0], n[1], n[2]); d.controls.target.set(n[3], n[4], n[5]); d.draw(1000, true); d.camera.position.set(n[0], n[1], n[2]); d.draw(1000, true); const i = Object.assign(new Image(), { id: 'snap' }); i.style.cssText = 'position:absolute;inset:0;width:100%;height:100%'; i.src = d.renderer.domElement.toDataURL('image/png'); document.getElementById('gl').after(i); await i.decode(); }, view.split(',').map(Number));
await g.screenshot({ path: out }); await end(); console.log(fs.statSync(out).size);
