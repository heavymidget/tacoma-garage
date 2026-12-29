// node test/look.mjs OUT 'code' 'code' ... : one picture after each piece of code. W, H, TOUCH, DARK in the environment
import { start, snap } from './lib.mjs';
const [out, ...codes] = process.argv.slice(2), t0 = Date.now(), { g, end } = await start({ w: +(process.env.W || 1280), h: +(process.env.H || 760), touch: !!process.env.TOUCH, dark: !!process.env.DARK, dpr: +(process.env.DPR || 1) }); console.log('loaded', Date.now() - t0);
let i = 0; for (const c of codes) { await g.evaluate(c); await snap(g, `${out}_${i++}.jpg`, +(process.env.T || 2.2)); console.log(i, Date.now() - t0); } await end();
