// The steps of every job. `at` reads where a part is from the model, so that the cameras stand right.
import fs from 'fs';
import { parts } from './parts.mjs';
const here = new URL('..', import.meta.url).pathname, info = Object.assign({}, ...Object.values(JSON.parse(fs.readFileSync(here + 'out/info.json')))), shop = JSON.parse(fs.readFileSync(here + 'out/shop.json'));
const r = v => +v.toFixed(2), add = (a, b) => a.map((x, i) => x + b[i]), unit = v => { const l = Math.hypot(...v); return v.map(x => x / l); };
export const at = p => Array.isArray(p) ? p : info[(parts[p]?.nodes || [p])[0]].at;
// camera: looks at a part (or a point, moved by `off`) from the direction `dir`, `dist` away. 1 = 10 cm; [to the truck's left, up, forward]
const V = (p, dir, dist, off = [0, 0, 0]) => { const a = add(at(p), off), u = unit(dir); return { from: a.map((x, i) => r(x + u[i] * dist)), at: a.map(r) }; };
const wide = { from: [38, 22, 40], at: [-.5, 6.4, -17.5], wide: true }, wheelsV = { from: [58, 15, 6], at: [0, 5, -18], wide: true }, wideRear = { from: [27, 18, -76], at: [0, 7, -24], wide: true };
const S = (part, text, o = {}) => ({ ...(part && { part }), do: text, ...o });
const tq = (f, n) => ['Torque', `${f} ft-lb (${n} N·m)`], hand = ['Torque', 'No value given. Snug, by hand'];
const off = (lift = .8, deg = 540) => ({ kind: 'turn', deg, lift }), on = (lift = .8, deg = -540) => ({ kind: 'turn', deg, lift, fit: true }), loosen = { kind: 'turn', deg: 90 }, tight = { kind: 'turn', deg: -60 };
const pull = (a, b) => ({ kind: 'pull', out: [a, b] }), fit = (a, b) => ({ kind: 'fit', out: [a, b] });
const lugF = V('lugsFront', [1, .12, .35], 15);
export const procedures = {}, proc = (id, name, safety, steps, supplies) => { procedures[id] = { name, ...(safety.length && { safety }), ...(supplies && { supplies }), steps: steps.flat() }; };

// ================================================================ getting ready
const chockAt = W => ({ label: add(at('chocks' + W), [.1, .2, W === 'Rear' ? -3.2 : 3.2]), keep: ['wheel' + W] });
const chock = (W, why = []) => S('chocks' + W, `Block both ${W.toLowerCase()} wheels, in front and behind.`, { tools: ['chocks'], fits: ['chocks' + W], view: V('chocks' + W, [1, .42, W === 'Rear' ? -.55 : .55], 21, [0, 2.2, 0]), ...chockAt(W), motion: fit([.2, 0, 0], [3, 0, 0]), stuck: ['Push each chock tight against the tire.', ...why] });
const unchock = W => S('chocks' + W, `Take the chocks away from the ${W.toLowerCase()} wheels.`, { removes: ['chocks' + W], view: V('chocks' + W, [1, .42, W === 'Rear' ? -.55 : .55], 21, [0, 2.2, 0]), ...chockAt(W), motion: pull([.2, 0, 0], [3, 0, 0]), specs: [['Parking brake', 'Leave it on']] });
proc('parkWarm', 'Get ready', ['blocks', 'exhaust'], [
  S(null, 'Drive for about 10 minutes, then park on hard, level ground.', { specs: [['Why', 'Warm oil drains faster and takes the dirt with it'], ['Level', 'The fill hole sets the oil level, so the truck has to stand level']], view: wide, stuck: ['You can do this job without raising the truck.'] }),
  S(null, 'Set the parking brake and switch the engine off.', { view: wide }),
  chock('Rear'),
]);
proc('clearOut', 'Finish', [], [
  S(null, 'Take the tools, rags and pan out from under the truck.', { view: wide, stuck: ['Take old oil in closed containers to a parts store. Most take it for free.'] }), unchock('Rear'),
]);
proc('driveCheck', 'Check for leaks', [], [
  S(null, 'Drive for 10 minutes and look under the truck for drips.', { view: wide, stuck: ['Wipe the plugs dry before the drive. Then a leak shows at once.'] }),
]);

// ================================================================ covers under the engine
const under = [.35, -1, .5], coverView = V([0, 3.2, 4.2], under, 21), rearCover = V([0, 2.6, 0], [.4, -1, -.3], 16);
const removeRear = [
  S('skidRearBolts', 'Remove the 4 bolts of the rear cover.', { tools: ['socket12', 'ratchet', 'extension'], specs: [['Bolts', '4']], removes: ['skidRearBolts'], view: rearCover, motion: pull([0, -.4, 0], [0, -1.4, 0]), stuck: ['Hold the cover with one hand as the last bolt comes out.'] }),
  S('skidRear', 'Lower the back of the cover and slide it off its 2 front hooks.', { removes: ['skidRear'], view: rearCover, motion: pull([0, -.8, -.6], [0, -3, -2.5]), tools: ['workGloves'], stuck: ['Dirt and gravel lie on top of it. Keep your face to the side.'] }),
], fitRear = [
  S('skidRear', 'Hook the front of the rear cover in and lift the back.', { fits: ['skidRear'], view: rearCover, motion: fit([0, -.8, -.6], [0, -3, -2.5]), tools: ['workGloves'], stuck: ['The 2 hooks at its front edge go into the front cover.'] }),
  S('skidRearBolts', 'Start all 4 bolts by hand, then tighten them.', { fits: ['skidRearBolts'], tools: ['socket12', 'ratchet', 'extension', 'torqueFt'], specs: [tq('22', '30'), ['Bolts', '4']], view: rearCover, motion: fit([0, -.4, 0], [0, -1.4, 0]) }),
], removeFront = [
  S('skidFrontBolts', 'Remove the 4 bolts of the front cover.', { tools: ['socket12', 'ratchet', 'extension'], specs: [['Bolts', '4']], removes: ['skidFrontBolts'], view: coverView, motion: pull([0, -.4, 0], [0, -1.4, 0]) }),
  S('skidFront', 'Lower the back of the cover and lift it off its 2 front hooks.', { removes: ['skidFront'], view: coverView, motion: pull([0, -.8, -.6], [0, -3.4, -2]), tools: ['workGloves'], stuck: ['It is heavier than it looks. Rest it on a box or let a helper hold it.', 'Dirt and gravel lie on top of it. Keep your face to the side.'] }),
], fitFront = [
  S('skidFront', 'Hang the front cover on its 2 hooks and lift the back.', { fits: ['skidFront'], view: coverView, motion: fit([0, -.8, -.6], [0, -3.4, -2]), tools: ['workGloves'] }),
  S('skidFrontBolts', 'Start all 4 bolts by hand, then tighten them.', { fits: ['skidFrontBolts'], tools: ['socket12', 'ratchet', 'extension', 'torqueFt'], specs: [tq('22', '30'), ['Bolts', '4']], view: coverView, motion: fit([0, -.4, 0], [0, -1.4, 0]) }),
];
const order = { stuck: ['The rear cover hooks into the front one, so it comes off first.', 'If your front cover comes off alone, leave the rear one on.'] };
proc('removeRearCover', 'Take off the rear cover', ['blocks'], removeRear); proc('fitRearCover', 'Fit the rear cover', [], fitRear);
proc('removeCovers', 'Take off both covers', ['blocks'], [{ ...removeRear[0], ...order }, removeRear[1], ...removeFront]); proc('fitCovers', 'Fit both covers', [], [...fitFront, ...fitRear]);

// ================================================================ plugs: the same steps for every gear housing
const plug = (p, text, tools, view, o = {}) => S(p, text, { tools, view, ...o });
const first = 'If the fill plug won’t open, stop here. Never drain a housing that you can’t fill again.';
function gearOil({ id, name, house, fill, drain, fillGasket, drainGasket, pan, bit, tqFill, tqDrain, amount, oil, vFill, vDrain, vPan, faint = [], hints = {}, tuck = [] }) {
  const see = { ...(faint.length && { seeThrough: faint }) }, low = { seeThrough: [...faint, pan] }, hole = { ...see, label: at(fill) };
  proc('drain' + id, `Drain the ${name}`, ['blocks', 'gearOil'], [
    ...tuck, plug(fill, 'Loosen the fill plug first.', [bit, 'breakerBar'], vFill, { ...see, motion: loosen, stuck: [first, ...(hints.fill || [])] }),
    plug(fill, 'Unscrew the fill plug and take it out.', [bit, 'ratchet'], vFill, { ...see, with: [fillGasket], motion: off(), removes: [fill, fillGasket], stuck: ['Keep the plug. The old gasket goes in the trash.'] }),
    S(pan, 'Put the drain pan under the drain plug.', { ...see, tools: ['drainPan'], fits: [pan], view: vPan, motion: fit([0, 0, 0], [3, 0, 0]) }),
    plug(drain, 'Loosen the drain plug, then unscrew it by hand.', [bit, 'breakerBar', 'gloves'], vDrain, { ...low, with: [drainGasket], motion: off(), removes: [drain, drainGasket], stuck: ['The oil shoots out sideways at first. Keep your arm out of its way.', ...(hints.drain || [])] }),
    S(pan, 'Let the oil run out until it only drips.', { ...see, view: vPan, specs: [['Time', 'About 10 minutes'], ['Expect', amount]], stuck: ['Gray paste in the oil is normal wear. Metal chips are not: have the housing looked at.'] }),
  ]);
  proc('fill' + id, `Fill the ${name}`, ['gearOil'], [
    plug(drain, 'Wipe the drain plug clean, with its magnet if it has one.', ['rags'], vDrain, { ...low, fits: [drain], stuck: ['A gray film on the magnet is normal.'] }),
    plug(drain, 'Fit the drain plug with a new gasket and tighten it.', [bit, 'torqueFt'], vDrain, { ...low, fits: [drain, drainGasket], with: [drainGasket], motion: on(), specs: [tq(...tqDrain)], stuck: hints.drain || [] }),
    plug(house, `Pump new oil into the fill hole until it runs out again.`, ['fluidPump', 'rags'], vFill, { ...hole, specs: [['Oil', oil], ['Amount', amount]], stuck: ['Push the hose in well past the hole.', 'Pump slowly near the end, and let the oil settle for a few minutes.'] }),
    plug(house, 'Let the extra oil drip out, then check the level with a bent finger or wire.', ['gloves'], vFill, { ...hole, specs: [['Level', 'Up to 5 mm below the edge of the hole']] }),
    plug(fill, 'Fit the fill plug with a new gasket and tighten it.', [bit, 'torqueFt'], vFill, { ...see, fits: [fill, fillGasket], with: [fillGasket], motion: on(), specs: [tq(...tqFill)] }),
    S(pan, 'Wipe the housing dry and take the pan away.', { ...see, tools: ['rags'], removes: [pan], view: vPan, motion: pull([0, 0, 0], [3, 0, 0]) }),
  ], [`${oil}, ${amount.toLowerCase()}`, 'New gasket for each plug']);
}
const fdFill = V('frontDiffFill', [.72, -.34, -.62], 6.2), fdDrain = V('frontDiffDrain', [.8, -.62, -.2], 6.2), fdPan = V([2.1, 2, -.4], [.9, -.28, -.55], 15);
gearOil({ id: 'FrontDiff', name: 'front differential', house: 'frontDiff', fill: 'frontDiffFill', drain: 'frontDiffDrain', fillGasket: 'frontDiffFillGasket', drainGasket: 'frontDiffDrainGasket', pan: 'panFrontDiff', bit: 'hex10', tqFill: ['29', '39'], tqDrain: ['48', '65'], amount: '1.6 qt (1.5 L)', oil: 'Gear oil 75W-85 GL-5', vFill: fdFill, vDrain: fdDrain, vPan: fdPan, faint: ['lowerArm', 'lowerArmBolts', 'rearCrossmember'],
  hints: { fill: ['Reach it from the driver’s wheel well, above the axle shaft. Taking the wheel off gives more room.'], drain: ['Clean the hex hole and tap the bit in fully. This plug strips easily.', 'Turn only with the bit straight and pressed in.'] },
  tuck: [S('frontDiff', 'Turn the steering wheel all the way to the right.', { tools: [], view: V('frontDiff', [.9, .1, -.5], 13), seeThrough: ['lowerArm', 'lowerArmBolts', 'rearCrossmember'], specs: [['Why', 'It makes room behind the driver’s front wheel']] })] });
const tcFill = V('transferFill', [.25, -.35, -1], 8), tcDrain = V('transferDrain', [.3, -.5, -1], 7), tcPan = V([1.6, 2.4, -10.8], [.75, -.3, -.8], 17);
gearOil({ id: 'Transfer', name: 'transfer case', house: 'transferCase', fill: 'transferFill', drain: 'transferDrain', fillGasket: 'transferFillGasket', drainGasket: 'transferDrainGasket', pan: 'panTransfer', bit: 'socket24', tqFill: ['27', '37'], tqDrain: ['27', '37'], amount: '1.1 qt (1.0 L)', oil: 'Toyota transfer gear oil LF 75W', vFill: tcFill, vDrain: tcDrain, vPan: tcPan, hints: { fill: ['It is the upper plug on the back of the case, below the output for the rear driveshaft.'] },
  tuck: [S('transferProtector', 'Push a rag into the protector under the case.', { tools: ['rags'], view: V('transferProtector', [.5, -.5, -1], 11), specs: [['Why', 'The protector catches the oil and drips for days']] })] });
const rdFill = V('rearDiffFill', [-.5, -.1, -1], 8), rdDrain = V('rearDiffDrain', [-.45, -.75, -.7], 7.5), rdPan = V([-.8, 2, -36], [-.5, -.18, -1], 17);
gearOil({ id: 'RearDiff', name: 'rear differential', house: 'rearAxle', fill: 'rearDiffFill', drain: 'rearDiffDrain', fillGasket: 'rearDiffFillGasket', drainGasket: 'rearDiffDrainGasket', pan: 'panRearDiff', bit: 'socket24', tqFill: ['36', '49'], tqDrain: ['36', '49'], amount: 'About 4.2 qt (4.0 L)', oil: 'Gear oil 75W-85 GL-5', vFill: rdFill, vDrain: rdDrain, vPan: rdPan, hints: { fill: ['It is on the back of the round housing, on the passenger’s side.'], drain: ['A thin-walled socket fits best.'] } });

// ================================================================ spare
const spareBack = V('spareWheel', [.45, .2, -1], 26), spareLow = V('spareWheel', [.5, -.35, -1], 20), low = { parts: ['spareWheel'], move: [0, -3.9, 0] };
const lowerSpare = [
  S('spareCarrier', 'Put the jack handle with its extension through the hole above the rear bumper, into the winch.', { tools: ['carJack'], view: spareBack, seeThrough: ['rearBumper', 'licensePlate', 'towHitch', 'bed', 'tailgate'], specs: [['Where', 'The jack and its tools are under the rear seat']] }),
  S('spareWheel', 'Turn the handle counterclockwise until the spare lies on the ground.', { tools: ['carJack'], view: spareLow, pose: low, stuck: ['Stand beside the truck, not behind it.', 'Keep turning until the cable is slack.'] }),
], outSpare = S('spareWheel', 'Tilt the bracket, pull it through the wheel and slide the spare out.', { view: spareLow, pose: low, removes: ['spareWheel'], motion: pull([0, 0, -1], [0, 0, -9]), tools: ['workGloves'] });
proc('lowerSpare', 'Lower the spare', [], [...lowerSpare, outSpare]);
proc('raiseSpare', 'Put the spare back', [], [
  S('spareWheel', 'Slide the spare under the truck, valve down, and hook the bracket through its middle.', { fits: ['spareWheel'], pose: low, view: spareLow, motion: fit([0, 0, -1], [0, 0, -9]), specs: [['Pressure', '30 psi. Check it now']], tools: ['tireGauge'] }),
  S('spareWheel', 'Turn the handle clockwise until the spare is tight and the winch clicks.', { tools: ['carJack'], view: spareLow, pose: { parts: ['spareWheel'], move: [0, 0, 0] }, stuck: ['Push the spare hard from the side. It must not move.'] }),
]);

// ================================================================ transmission fluid
const tp = V('transDrain', [.3, -1, -.35], 7.5, [-.2, 0, .2]), tpan = V([.4, 2.4, -7.6], [.8, -.4, -.8], 17), wsv = V('transRefill', [-1, -.42, -.55], 9), wsFaint = ['exhaustFront', 'transCrossmember', 'heatShield', 'frame', 'framePipes'];
proc('transReady', 'Get ready', ['blocks', 'exhaust', 'atfOnly'], [
  S(null, 'Park on level ground and let the transmission cool down.', { view: wide, specs: [['Level', 'Within 1°, front to back and side to side'], ['Fluid', 'Below 95 °F before the level check']], tools: ['level'], stuck: ['Leave the truck overnight. The level check only works on a cool transmission.', 'The level is set with the engine running, so work outdoors or with the door open.'] }),
  S(null, 'Set the parking brake.', { view: wide }), chock('Rear'), chock('Front', ['Block all four wheels: the engine runs in gear during this job.']),
]);
proc('drainTrans', 'Drain the fluid', ['blocks', 'atfOnly'], [
  S('transRefill', 'Loosen the refill plug first. It is marked WS.', { tools: ['socket24', 'extension', 'breakerBar'], view: wsv, seeThrough: wsFaint, motion: loosen, stuck: ['It is on the passenger’s side, at the back of the transmission, above the exhaust pipe.', 'If it won’t open, stop here. Never drain what you can’t fill again.'] }),
  S('transRefill', 'Unscrew the refill plug and take it out.', { with: ['transRefillOring'], tools: ['socket24', 'extension', 'ratchet'], view: wsv, seeThrough: wsFaint, motion: off(), removes: ['transRefill', 'transRefillOring'] }),
  S('panTrans', 'Put the drain pan under the transmission.', { tools: ['drainPan'], fits: ['panTrans'], view: tpan, motion: fit([0, 0, 0], [4, 0, 0]) }),
  S('transDrain', 'Unscrew the drain plug, the one with the hex head.', { with: ['transDrainGasket'], tools: ['socket14', 'ratchet', 'gloves'], view: tp, seeThrough: ['panTrans', 'transCrossmember'], motion: off(), removes: ['transDrain', 'transDrainGasket'], stuck: ['Leave the other plug, with the small hex hole, where it is for now.'] }),
  S('panTrans', 'Let the fluid run out, then measure how much came out.', { tools: ['measuringJug'], view: tpan, specs: [['Expect', 'About 3.3 qt (3.1 L)']], stuck: ['The same amount goes back in, so write it down.', 'Only about a third of the fluid comes out. Doing the job again after some weeks freshens more of it.'] }),
  S('transDrain', 'Fit the drain plug with a new gasket and tighten it.', { with: ['transDrainGasket'], fits: ['transDrain', 'transDrainGasket'], tools: ['socket14', 'torqueFt'], view: tp, seeThrough: ['panTrans', 'transCrossmember'], motion: on(), specs: [tq('15', '20')] }),
], ['Toyota ATF WS, 5 qt', '2 pan plug gaskets, 35178-30010', 'Refill plug O-ring, 90301-15004']);
proc('refillTrans', 'Refill', ['atfOnly'], [
  S('transCase', 'Pump in as much new fluid as came out.', { label: at('transRefill'), tools: ['fluidPump', 'measuringJug'], view: wsv, seeThrough: wsFaint, specs: [['Fluid', 'Toyota ATF WS'], ['Amount', 'What you measured, about 3.3 qt (3.1 L)']], stuck: ['If it runs out before all of it is in, fit the plug by hand, run the engine for 30 seconds, move the shifter from P to S and back, switch off and pump in the rest.'] }),
  S('transRefill', 'Screw the refill plug in by hand.', { fits: ['transRefill', 'transRefillOring'], with: ['transRefillOring'], tools: [], view: wsv, seeThrough: wsFaint, motion: on(), stuck: ['It may have to come out once more during the level check.'] }),
]);
const inCab = ['seat', 'floor', 'steeringColumn', 'doorFrontTrim'], obd = V('obdPort', [.12, -.55, -1], 5), dial = V('instruments', [0, .2, -1], 9), shiftV = V('shifter', [.5, .8, -1], 9);
proc('levelTrans', 'Set the fluid level', ['blocks', 'running', 'runOutside', 'atfOnly'], [
  S('obdPort', 'With the engine off, join terminals 4 and 13 of the diagnostic port with a wire.', { fits: ['obdJumper'], tools: ['jumperWire'], view: obd, seeThrough: inCab, specs: [['Terminals', '4 and 13, counted along the port as the drawing on a scan tool shows']], stuck: ['The wide row of the port has terminals 1 to 8, the narrow row 9 to 16. 4 is the fourth in the wide row, 13 the fifth in the narrow row.', 'A scan tool that shows the transmission fluid temperature works too. Then you can leave the wire out.', 'Check twice before you go on. A wrong pair can damage a computer.'] }),
  S('climateControls', 'Switch off the A/C, the fan, the lights and the radio.', { tools: [], view: V('climateControls', [.4, .3, -1], 9) }),
  S('shifter', 'Hold the brake, start the engine and move the shifter slowly from P to S and back to P.', { tools: ['helper'], view: shiftV, stuck: ['Stop for a second in every position.', 'A helper keeps the foot on the brake for the rest of the job.'] }),
  S('shifter', 'Move the shifter between N and D, quicker than every 1.5 seconds, for at least 6 seconds.', { tools: [], view: shiftV, specs: [['This does', 'Switches the display over to temperature mode'], ['Sign', 'The D in the display lights up for 2 seconds']], stuck: ['If the D doesn’t light up, switch off, check the wire and start again.'] }),
  S('obdJumper', 'Put the shifter in P and pull the wire out.', { removes: ['obdJumper'], tools: [], view: obd, seeThrough: inCab, motion: pull([0, -.2, 0], [0, -1.4, -.8]) }),
  S('instruments', 'Let the engine idle and watch the D in the display.', { tools: [], view: dial, specs: [['D off', 'Fluid still too cool. Wait'], ['D stays on', '95–113 °F (35–45 °C). Go on now'], ['D blinks', 'Too hot. Stop, let it cool and start again']] }),
  S('transOverflow', 'While the D stays on, take out the overflow plug.', { with: ['transOverflowGasket'], tools: ['hex5', 'ratchet', 'gloves'], removes: ['transOverflow', 'transOverflowGasket'], view: V('transOverflow', [.3, -1, -.35], 7.5), seeThrough: ['panTrans', 'transCrossmember'], motion: off(), stuck: ['The engine is running. Keep clear of the driveshaft and the exhaust.', 'If only a few drops come out, about a teaspoon, that isn’t overflow: the level is too low.'] }),
  S('panTrans', 'Wait until the flow turns into drips.', { tools: [], view: tpan, specs: [['Runs, then drips', 'The level is right'], ['Nothing comes', 'Pump more fluid into the refill hole until it runs out here']] }),
  S('transOverflow', 'Fit the overflow plug with a new gasket and tighten it.', { with: ['transOverflowGasket'], fits: ['transOverflow', 'transOverflowGasket'], tools: ['hex5', 'torqueFt'], view: V('transOverflow', [.3, -1, -.35], 7.5), seeThrough: ['panTrans', 'transCrossmember'], motion: on(), specs: [tq('15', '20')] }),
  S('ignition', 'Switch the engine off.', { tools: [], view: V('ignition', [.2, .2, -1], 8) }),
  S('transRefill', 'Fit a new O-ring to the refill plug and tighten it.', { with: ['transRefillOring'], tools: ['socket24', 'extension', 'torqueFt'], view: wsv, seeThrough: wsFaint, motion: tight, specs: [tq('29', '39')] }),
  S('panTrans', 'Wipe everything dry and take the pan away.', { tools: ['rags'], removes: ['panTrans'], view: tpan, motion: pull([0, 0, 0], [4, 0, 0]) }), unchock('Front'),
]);

// ================================================================ engine oil
const up = [.25, 1, .55], cap = V('oilFillerCap', [.3, .9, .8], 8), stick = V([-2.5, 10.5, 2.8], [-.45, .95, .6], 7.5), fil = V('oilFilterCap', [.45, -.55, 1], 9, [0, .3, 0]), filLow = V('oilFilterDrainPlug', [.45, -.7, 1], 6.5, [0, .3, 0]), dr = V('drainValve', [.45, -.75, .35], 5), drFaint = ['panEngine', 'rearCrossmember', 'frontDiff', 'frontDiffTube', 'frontDiffMounts', 'frontAxleActuator', 'lowerArm', 'cvShaft', 'frontDiffDrain', 'frontDiffDrainGasket'], epan = V([.1, 2.6, -1], [.8, -.35, .9], 17), fpan = V([.6, 2.4, 3.9], [.7, -.25, 1], 16);
proc('oilReady', 'Get ready', ['hotOil', 'usedOil', 'blocks'], [
  S(null, 'Run the engine for a few minutes, then switch it off.', { view: wide, specs: [['Why', 'Warm oil runs out faster']], stuck: ['After a drive, wait 20 minutes. Hot oil burns.'] }), chock('Rear'),
  S('oilFillerCap', 'Open the hood and unscrew the oil filler cap.', { tools: [], view: cap, motion: { kind: 'turn', deg: 90, lift: .8 }, removes: ['oilFillerCap'], specs: [['Why', 'Air comes in, and the oil runs out evenly']] }),
]);
const wait = S('panEngine', 'Let the oil drain until it only drips.', { view: epan, tools: [], specs: [['Time', 'About 10 minutes']], stuck: ['Look at the oil. Milky oil or metal flakes need a mechanic.'] });
proc('drainAtValve', 'Drain the oil at the valve', ['hotOil', 'usedOil'], [
  S('panEngine', 'Put the drain pan under the drain valve.', { tools: ['drainPan'], fits: ['panEngine'], view: epan, motion: fit([0, 0, 0], [4, 0, 0]), specs: [['Pan', '7 quarts or more']] }),
  S('drainValveClip', 'Take the clip off the lever.', { tools: [], removes: ['drainValveClip'], view: dr, seeThrough: drFaint, motion: pull([0, 0, .2], [.3, -.3, 1]) }),
  S('drainValveLever', 'Lift the lever out of its notch and swing it to open the valve.', { tools: ['gloves'], view: dr, seeThrough: drFaint, motion: { kind: 'swing', pivot: add(at('drainValve'), [0, .0, .15]), axis: [0, 0, 1], deg: -90, stay: true } }),
  wait,
  S('drainValveLever', 'Swing the lever back until it drops into its notch.', { tools: [], view: dr, seeThrough: drFaint, motion: { kind: 'swing', pivot: add(at('drainValve'), [0, .0, .15]), axis: [0, 0, 1], deg: -20 }, stuck: ['Push it sideways. It must not move.'] }),
  S('drainValveClip', 'Put the clip back on the lever.', { tools: [], fits: ['drainValveClip'], view: dr, seeThrough: drFaint, motion: fit([0, 0, .2], [.3, -.3, 1]) }),
]);
const dpv = V('oilDrainPlug', [.45, -.75, .35], 5);
proc('drainAtPlug', 'Drain the oil at the plug', ['hotOil', 'usedOil'], [
  S('panEngine', 'Put the drain pan under the drain plug.', { tools: ['drainPan'], fits: ['panEngine'], view: epan, motion: fit([0, 0, 0], [4, 0, 0]), specs: [['Pan', '7 quarts or more']] }),
  S('oilDrainPlug', 'Loosen the drain plug, then unscrew it by hand.', { with: ['oilDrainGasket'], tools: ['socket14', 'ratchet', 'gloves'], view: dpv, seeThrough: drFaint, motion: off(), removes: ['oilDrainPlug', 'oilDrainGasket'], stuck: ['Push the plug up while you unscrew it, then pull it away quickly. The oil stays off your hand.'] }),
  wait,
  S('oilDrainPlug', 'Fit the plug with a new gasket and tighten it.', { with: ['oilDrainGasket'], fits: ['oilDrainPlug', 'oilDrainGasket'], tools: ['socket14', 'torqueFt'], view: dpv, seeThrough: drFaint, motion: on(), specs: [tq('30', '40'), ['Gasket', '90430-12031']] }),
], ['Drain plug gasket, 90430-12031']);
proc('removeOilFilter', 'Take out the oil filter', ['hotOil', 'usedOil'], [
  S('panFilter', 'Move the pan under the oil filter.', { tools: ['drainPan'], fits: ['panFilter'], removes: ['panEngine'], view: fpan, motion: fit([0, 0, 0], [0, 0, -4]) }),
  S('oilFilterDrainPlug', 'Unscrew the small plug at the bottom of the filter cap.', { with: ['oilFilterDrainOring'], tools: ['ratchet'], view: filLow, motion: off(.6), removes: ['oilFilterDrainPlug', 'oilFilterDrainOring'], specs: [['Drive', 'The 3/8 in square of the ratchet fits right in']], stuck: ['Hold the cap still if it starts to turn with the plug.'] }),
  S('oilFilterPipe', 'Push the plastic pipe from the filter box into the hole.', { fits: ['oilFilterPipe'], tools: [], view: filLow, motion: fit([0, -.3, 0], [0, -1.6, 0]), specs: [['Hose', '15 mm inside, pushed over the pipe']], stuck: ['The pipe opens a valve, and the oil in the filter runs out through it.'] }),
  S('oilFilterPipe', 'When the oil only drips, tilt the pipe and pull it out.', { removes: ['oilFilterPipe'], tools: [], view: filLow, motion: pull([0, -.3, 0], [0, -1.6, 0]) }),
  S('oilFilterCap', 'Unscrew the filter cap with the filter in it.', { with: ['oilFilter', 'oilFilterCapOring'], tools: ['filterWrench', 'ratchet'], view: fil, motion: off(1.6, 720), removes: ['oilFilterCap', 'oilFilter', 'oilFilterCapOring'], specs: [['Wrench', '64 mm, 14 flutes'], ['Clip', 'Leave the metal clip on the housing']], stuck: ['Wipe up oil that lands near the belt tensioner. Oil ruins it.'] }),
]);
const held = [0, -2.3, 1.2], bench = V('oilFilterCap', [.45, .02, 1], 6.5, [0, -2, 1.2]), lowCap = { parts: ['oilFilterCap', 'oilFilter', 'oilFilterCapOring'], move: held }, benchFaint = { seeThrough: ['radiatorSupport', 'frame', 'frontCrossmember', 'stabilizerBar'] };
proc('fitOilFilter', 'Fit the new oil filter', ['usedOil'], [
  S('oilFilterCap', 'Pull the old filter out of the cap and wipe the cap clean.', { fits: ['oilFilterCap'], tools: ['rags'], view: bench, ...benchFaint, pose: lowCap, stuck: ['Clean the threads and the groove for the O-ring too.'] }),
  S('oilFilterCapOring', 'Put the new large O-ring into its groove and oil it.', { fits: ['oilFilterCap', 'oilFilterCapOring'], tools: [], view: bench, ...benchFaint, motion: fit([0, .3, 0], [0, 1.2, 0]), specs: [['Oil', 'A thin film of clean engine oil']], stuck: ['Check that only one O-ring is on. The old one sticks sometimes.'] }),
  S('oilFilter', 'Set the new filter into the cap.', { fits: ['oilFilterCap', 'oilFilterCapOring', 'oilFilter'], tools: [], view: bench, ...benchFaint, motion: fit([0, .6, 0], [0, 1.6, 0]), specs: [['Filter', '04152-YZZA1']], stuck: ['Both ends of the filter are the same.'] }),
  S('oilFilterCap', 'Screw the cap in by hand, then tighten it.', { with: ['oilFilter', 'oilFilterCapOring'], fits: ['oilFilterCap', 'oilFilter', 'oilFilterCapOring'], tools: ['filterWrench', 'torqueFt'], view: fil, pose: { parts: ['oilFilterCap', 'oilFilter', 'oilFilterCapOring'], move: [0, 0, 0] }, specs: [tq('18', '25')], stuck: ['It must turn easily by hand. If it doesn’t, take it out and start again.', 'No O-ring may show between the cap and the housing.'] }),
  S('oilFilterDrainPlug', 'Fit the small plug with its new O-ring and tighten it.', { with: ['oilFilterDrainOring'], fits: ['oilFilterDrainPlug', 'oilFilterDrainOring'], tools: ['torqueFt'], view: filLow, motion: on(.6), specs: [tq('10', '13')] }),
  S('panFilter', 'Wipe the housing dry and take the pan away.', { tools: ['rags'], removes: ['panFilter'], view: fpan, motion: pull([0, 0, 0], [4, 0, 0]) }),
], ['Oil filter, 04152-YZZA1, with its O-rings and pipe']);
proc('fillOil', 'Fill with new oil', ['usedOil', 'running'], [
  S('oilFillerNeck', 'Pour in 5.5 quarts of new oil.', { tools: ['funnel'], view: cap, specs: [['Oil', '0W-20 full synthetic'], ['In total', '6.1 qt (5.8 L) with a new filter'], ['With the towing package', '6.2 qt (5.9 L)']] }),
  S('oilFillerCap', 'Screw the cap back on.', { fits: ['oilFillerCap'], tools: [], view: cap, motion: { kind: 'turn', deg: -90, lift: .8, fit: true } }),
  S('oilFilterHousing', 'Start the engine, let it idle for a minute and look for leaks at the filter and the drain.', { tools: ['flashlight'], view: fil, stuck: ['If oil runs out, switch off at once and check the O-ring.'] }),
  S('dipstick', 'Switch off, wait at least 5 minutes and read the dipstick.', { tools: ['rags'], view: stick, label: [-2.62, 10.85, 2.8], motion: pull([0, .8, 0], [0, 2.4, .4]), specs: [['Right', 'Close to FULL'], ['LOW to FULL', '1.6 qt (1.5 L)']], stuck: ['Pull it out, wipe it, push it all the way in, pull it out again and read it.'] }),
  S('oilFillerCap', 'Add oil bit by bit until the level is close to FULL.', { tools: ['funnel'], view: cap, stuck: ['A few millimeters over FULL is fine. More than that has to come out again.'] }),
], ['Engine oil 0W-20, 6.1 qt (6.2 with the towing package)']);

// ================================================================ power steering
const pumpIn = V([-2.72, 8.28, 3.34], [.1, .75, .9], 5.2), pumpInlet = [-2.79, 8.35, 3.37]; // where the supply hose sits on the pump
const res = V('psReservoir', [.42, .5, -1], 7.5, [0, .2, 0]), resTop = V('psCap', [.2, 1, -.8], 8), pumpV = V('psPressureUnion', [-.35, 1, .45], 6.5), rack = V([0, 4, 2.7], [.1, -.75, 1], 24), sw = V('steeringWheel', [-.28, .5, -1], 10.5), swFaint = { seeThrough: ['seat', 'headliner'] }, swTurn = { kind: 'swing', pivot: at('steeringWheel'), axis: [0, .42, -.9], deg: 130 };
const engineFaint = ['camActuators', 'dipstick', 'dipstickTube', 'airBoxLid', 'airBoxClips', 'airFilter', 'airHoseClamps', 'stabilizerBar', 'frame', 'psReservoir', 'psCap', 'fanShroud', 'radiator', 'radiatorFan', 'fanClutch', 'radiatorHoseUpper', 'radiatorHoseUpperClamps', 'airBoxLower', 'coolantReservoir', 'coolantReservoirCap', 'coolantReservoirHose', 'psReservoirBracket', 'radiatorSupport', 'acCondenser', 'radiatorCover', 'radiatorCoverClips', 'waterOutlet', 'innerFender', 'washerTank', 'airHose', 'airDuct'];
proc('psTopUp', 'Top up the fluid', ['psFluid'], [
  S('psReservoir', 'With the engine cold, read the level on the reservoir.', { tools: ['flashlight'], view: res, specs: [['Cold marks', '50–85 °F, about 5 hours after the last drive'], ['Hot marks', '140–175 °F, after about 20 minutes at 50 mph']] }),
  S('psCap', 'Wipe the cap clean, then unscrew it.', { tools: ['rags'], view: resTop, pose: { parts: ['psCap'], move: [0, 1.3, -1.5] }, stuck: ['Dirt in the fluid wears out the pump.'] }),
  S('psReservoir', 'Pour in fluid slowly, up to the upper cold mark.', { tools: ['funnel'], view: res, specs: [['Fluid', 'ATF DEXRON II or III'], ['Not', 'ATF WS'], ['Level', 'Never above the upper mark']], stuck: ['Red fluid mixes with the yellowish factory fluid without harm.', 'Skip additives that promise to stop leaks.'] }),
  S('psCap', 'Screw the cap back on.', { tools: [], view: resTop, pose: { parts: ['psCap'], move: [0, 0, 0] } }),
], ['ATF DEXRON II or III, 1 qt']);
proc('psBleed', 'Bleed the air out', ['onlyStands', 'psFluid'], [
  S('steeringWheel', 'With the engine off and the front wheels in the air, turn the steering wheel slowly from lock to lock.', { tools: [], view: sw, motion: swTurn, ...swFaint, specs: [['Times', 'Several, until the level stops falling']] }),
  S('psReservoir', 'Check the level and top it up to the upper cold mark.', { tools: ['funnel'], view: res }),
]);
proc('psIdle', 'Run and check', ['running', 'runOutside', 'psFluid'], [
  S('steeringWheel', 'With the wheels on the ground, let the engine idle for a few minutes.', { tools: [], view: sw, ...swFaint }),
  S('steeringWheel', 'Turn the wheel to full lock, hold it for 2 to 3 seconds, then go to the other lock. Do it several times.', { tools: [], view: sw, motion: swTurn, ...swFaint, specs: [['Hold', 'Never longer than 3 seconds, it heats the pump']], stuck: ['A whine that fades is trapped air. If it stays, check the level.'] }),
  S('psReservoir', 'Switch the engine off and watch the level.', { tools: ['flashlight'], view: res, specs: [['Good', 'It rises less than 5 mm'], ['Foam or more rise', 'Air is still in it. Bleed again']], stuck: ['If it still foams after the second time, air gets in through a leak.'] }),
]);
proc('psClean', 'Make the leak show', ['running', 'runOutside', 'blocks'], [
  { ...removeRear[0], ...order }, removeRear[1], ...removeFront,
  S('steeringGear', 'Wipe the pump, the hoses, the pipes and the steering gear dry.', { tools: ['rags', 'brakeCleaner'], view: rack, stuck: ['Keep the cleaner off the drive belt.'] }),
  S('steeringWheel', 'Run the engine for 5 minutes and turn the wheel from lock to lock a few times.', { tools: [], view: sw, motion: swTurn, ...swFaint }),
  S('ignition', 'Switch the engine off. Keep clear of the belt and the fan until they stand still.', { tools: [], view: V('ignition', [.2, .2, -1], 8) }),
]);
proc('psSupplyClamp', 'Reseat the supply hose', ['psFluid'], [
  S('psSupplyClamps', 'Squeeze the clamp at the pump and slide it up the hose.', { tools: ['clampPliers'], view: pumpIn, label: [-2.71, 8.38, 3.47], seeThrough: engineFaint, stuck: ['Clamp the hose off or keep a rag under it. The reservoir runs out through it.'] }),
  S('psSupplyHose', 'Pull the hose off the pump and look at its end.', { tools: ['rags'], view: pumpIn, label: pumpInlet, seeThrough: engineFaint, stuck: ['Replace the hose if the end is hard, cracked or worn wide.', 'A few millimeters can be cut off if the hose is long enough.'] }),
  S('psSupplyHose', 'Push the hose on fully and set a new clamp behind the bead of the pipe.', { tools: ['clampPliers'], view: pumpIn, label: pumpInlet, seeThrough: engineFaint }),
], ['Hose clamp for the supply hose']);
proc('psUnion', 'Seal the pressure hose at the pump', ['psFluid'], [
  S('psPressureUnion', 'With the engine off, put a rag under the union bolt and unscrew it.', { tools: ['socket19?', 'ratchet', 'rags'], view: pumpV, seeThrough: engineFaint, motion: off(.8), removes: ['psPressureUnion'], stuck: ['Hold the pipe so that it doesn’t bend.'] }),
  S('psPressureUnion', 'Clean the faces, fit a new gasket and tighten the union bolt.', { tools: ['socket19?', 'torqueFt'], fits: ['psPressureUnion'], view: pumpV, seeThrough: engineFaint, motion: on(.8), specs: [tq('37', '50'), ['Gasket', 'New, by VIN from the dealer']] }),
], ['Gasket for the pressure hose union']);
proc('psFittings', 'Tighten the pipes at the steering gear', ['psFluid'], [
  S('steeringGearPipes', 'Hold each pipe and tighten its fitting.', { tools: ['flareWrench'], view: V([1.9, 4.6, 2.7], [.72, .3, .9], 5.5), label: [2.36, 4.6, 2.56], seeThrough: ['frontCrossmember', 'psPressureHose', 'psReturnHose', 'radiatorCover', 'coolantReservoir', 'hoodLock', 'stabilizerBar', 'frame', 'fanShroud', 'radiator', 'radiatorFan', 'fanClutch', 'radiatorHoseLower', 'radiatorHoseLowerClamps', 'radiatorSupport', 'acCondenser', 'crankPulley', 'driveBelt', 'steeringShaft', 'radiatorDrainCock', 'radiatorDrainPipe'], specs: [['Torque', '18 ft-lb (24 N·m)', 'check']], stuck: ['If it still weeps, the flare is damaged and the pipe has to be replaced.'] }),
]);

// ================================================================ drive belt
const beltV = V([.4, 7.4, 3.9], [.12, .25, 1], 14), tenV = V('beltTensioner', [.3, .3, 1], 7), beltFaint = ['fanShroud', 'radiator', 'radiatorFan', 'fanClutch', 'radiatorHoseUpper', 'radiatorHoseUpperClamps', 'radiatorHoseLower', 'radiatorHoseLowerClamps', 'radiatorSupport', 'acCondenser', 'radiatorCover', 'radiatorCoverClips', 'coolantReservoir', 'coolantReservoirCap', 'coolantReservoirHose', 'radiatorDrainCock', 'radiatorDrainPipe', 'psReservoir', 'psReservoirBracket', 'psCap', 'hoodLock', 'hoodCable', 'bayHarness', 'radiatorCap', 'thermostatHousing', 'psReturnHose', 'psPressureHose', 'psReturnClamps', 'acHoses', 'waterOutlet'];
proc('beltLook', 'Look at the belt', ['engineOff'], [
  S('driveBelt', 'With the engine off, look at the ribs of the belt with a flashlight.', { tools: ['flashlight'], view: beltV, seeThrough: beltFaint, specs: [['Replace it for', 'Missing rib pieces, frayed edges, shine, or cracks close together'], ['Fine', 'A few small cracks across the ribs']], stuck: ['Turn the engine by hand at the crankshaft bolt, clockwise, to see the whole belt.'] }),
  S('beltTensioner', 'Look for oil on the tensioner and the pulleys.', { tools: ['flashlight'], view: tenV, seeThrough: beltFaint, specs: [['Oil on the tensioner', 'Replace it']], stuck: ['Oil here usually comes from a spilled oil filter change.'] }),
  S('idlerLower', 'Spin each idler by hand if the belt is off, or listen for squeaks at idle.', { tools: [], with: ['idlerUpper', 'idler1'], view: beltV, seeThrough: beltFaint, stuck: ['A pulley that grinds or wobbles has to be replaced.'] }),
]);
proc('beltOff', 'Take the belt off', ['engineOff', 'coldEngine'], [
  S('driveBelt', 'Take a photo or draw how the belt runs.', { tools: ['phone'], view: beltV, seeThrough: beltFaint, specs: [['Ribs', 'Run on the grooved pulleys'], ['Smooth back', 'Runs on the idlers and the tensioner']] }),
  S('tensionerBolt', 'Turn the tensioner slowly counterclockwise and hold it.', { with: ['tensionerPulley'], tools: ['socket14?', 'breakerBar'], view: tenV, seeThrough: beltFaint, motion: { kind: 'swing', pivot: add(at('beltTensioner'), [.2, -.1, 0]), axis: [0, .05, 1], deg: 14, stay: true }, stuck: ['A long, thin handle fits best between the engine and the radiator.', 'The bolt has a left-hand thread, so it doesn’t come loose this way.'] }),
  S('tensionerPin', 'Push a bar through the holes to lock the tensioner.', { fits: ['tensionerPin'], tools: ['hex6?'], view: tenV, seeThrough: beltFaint, motion: fit([0, 0, .5], [0, 0, 2]), specs: [['Size', '6 mm', 'check']] }),
  S('driveBelt', 'Slip the belt off the generator, then off the other pulleys.', { tools: [], view: beltV, seeThrough: beltFaint, removes: ['driveBelt'], motion: pull([0, .1, .6], [0, 2, 3.4]), stuck: ['Work it past the fan blades one by one.'] }),
]);
proc('beltOn', 'Fit the new belt', ['engineOff'], [
  S('driveBelt', 'Lay the new belt over the pulleys as shown, the generator last.', { fits: ['driveBelt'], tools: [], view: beltV, seeThrough: beltFaint, motion: fit([0, .1, .6], [0, 2, 3.4]), specs: [['Belt', '90916-A2037']], stuck: ['The belt runs over the top of the water pump pulley and again under it.', 'All 7 ribs must sit in the grooves.'] }),
  S('tensionerBolt', 'Take the load off the pin with the breaker bar.', { with: ['tensionerPulley'], tools: ['socket14?', 'breakerBar'], view: tenV, seeThrough: beltFaint }),
  S('tensionerPin', 'Pull the pin out and let the tensioner come back slowly.', { removes: ['tensionerPin'], tools: [], view: tenV, seeThrough: beltFaint, motion: pull([0, 0, .5], [0, 0, 2]), stuck: ['Never let it snap back.'] }),
  S('driveBelt', 'Check every pulley, then run the engine for a minute and look again.', { tools: ['flashlight'], view: beltV, seeThrough: beltFaint, stuck: ['A belt that sits one rib off is destroyed within minutes.'] }),
], ['Drive belt, 90916-A2037']);

// ================================================================ U-joints
const zf = V('zerkFront', [.5, -.6, -.6], 4), zr = V('zerkRear', [.75, -.55, .5], 4), zFaint = { seeThrough: ['transCrossmember', 'rearCrossmember', 'exhaustFront', 'skidRear', 'skidRearBolts', 'framePipes'] }, dsV = V('frontDriveshaft', [.9, -.35, -.2], 15), greaseTips = ['Loosen the hose at the gun until grease weeps, then tilt the coupler off. Don’t pull it straight.'];
const grease = (z, v, where, more) => [
  S(z, `Wipe the grease fitting ${where} clean.`, { tools: ['rags'], view: v, ...zFaint, stuck: more }),
  S(z, 'Push the coupler on straight and pump slowly until fresh grease shows at all 4 caps.', { tools: ['greaseGun'], view: v, ...zFaint, specs: [['Grease', 'NLGI No. 2 chassis grease, GC-LB']], stuck: ['If a cap stays dry, push the shaft from side to side while you pump.', ...greaseTips] }),
  S(z, 'Wipe off the grease that came out.', { tools: ['rags'], view: v, ...zFaint }),
];
proc('greaseReady', 'Get ready', ['blocks', 'exhaust'], [
  S(null, 'Park on level ground, set the parking brake and put the transfer case in 2H.', { view: wide, specs: [['Why', 'In 2H the front driveshaft turns by hand']] }), chock('Rear', ['Block them well: the shifter may be in N while you turn the shaft.']),
]);
proc('greaseFront', 'Grease the joint at the differential', ['blocks'], [
  S('frontDriveshaft', 'Turn the driveshaft by hand until you can reach the fitting.', { tools: [], view: dsV, motion: { kind: 'swing', pivot: at('frontDriveshaft'), axis: [.09, .05, 1], deg: 50 } }), ...grease('zerkFront', zf, 'at the front differential', ['It sits in the middle of the cross.'])]);
proc('greaseRear', 'Grease the joint at the transfer case', ['blocks'], [
  S('frontDriveshaft', 'Turn the shaft again until the rear fitting faces you.', { tools: [], view: dsV, motion: { kind: 'swing', pivot: at('frontDriveshaft'), axis: [.09, .05, 1], deg: 50 } }), ...grease('zerkRear', zr, 'at the transfer case', ['This is the tight one. Come in from the side with a flexible hose.']),
  S('rearDriveshaft', 'Twist and push the rear driveshaft at each joint and feel for play.', { with: ['rearDriveshaftRear'], tools: [], view: V('rearDriveshaft', [.9, -.5, -.3], 24, [0, 0, -4]), specs: [['Good', 'No play and no click'], ['Grease', 'None. Its joints are sealed']] }),
], ['Chassis grease, NLGI No. 2']);

// ================================================================ filters
const air = V('airBoxLid', [.22, 1, .62], 12), clips = V('airBoxLid', [.95, .95, .3], 7.5, [.4, -.3, 0]), glove = V('gloveBox', [.2, .3, -1], 9), openLid = { parts: ['gloveBox'], pivot: [at('gloveBox')[0], 8.05, -9.1], axis: [1, 0, 0], deg: -62 };
proc('airFilter', 'Change the engine air filter', ['engineOff'], [
  S('airBoxClips', 'Open the hood and flip the clips of the air cleaner open.', { tools: [], view: clips, specs: [['Clips', '4', 'check']], motion: pull([0, .1, 0], [0, .5, 0]), removes: ['airBoxClips'] }),
  S('airBoxLid', 'Lift the lid far enough to reach in.', { with: ['airFlowSensor'], tools: [], view: air, motion: { kind: 'swing', pivot: add(at('airBoxLid'), [1, -.4, 0]), axis: [0, 0, 1], deg: -32, stay: true }, stuck: ['Leave the hose and the plug of the air flow sensor on.', 'If the lid catches, loosen the clamp of the air hose.'] }),
  S('airFilter', 'Lift the old filter out.', { tools: [], view: air, seeThrough: ['airBoxLid', 'airFlowSensor'], motion: pull([-.4, .6, 0], [-2.4, 2.2, .6]), removes: ['airFilter'], specs: [['Change it when', 'It is gray and packed']], stuck: ['Hold it to the light. If hardly any light comes through, it is done.'] }),
  S('airBoxLower', 'Wipe the dust out of the case.', { tools: ['rags'], view: air, seeThrough: ['airBoxLid', 'airFlowSensor'], stuck: ['Nothing may fall into the hose to the engine.'] }),
  S('airFilter', 'Set the new filter in with its rubber edge flat all around.', { fits: ['airFilter'], tools: [], view: air, seeThrough: ['airBoxLid', 'airFlowSensor'], motion: fit([-.4, .6, 0], [-2.4, 2.2, .6]), specs: [['Filter', '17801-0P100']] }),
  S('airBoxClips', 'Close the lid and snap all clips shut.', { fits: ['airBoxClips'], tools: [], view: air, motion: fit([0, .1, 0], [0, .5, 0]), stuck: ['If a clip won’t close, the filter isn’t seated.'] }),
], ['Engine air filter, 17801-0P100']);
proc('cabinFilter', 'Change the cabin air filter', [], [
  S('ignition', 'Switch the engine off.', { tools: [], view: V('ignition', [.2, .2, -1], 8) }),
  S('gloveBox', 'Open the glove box and empty it.', { tools: [], view: glove, pose: openLid }),
  S('gloveBoxTray', 'Lift the tray at its open side and slide it out.', { tools: [], view: glove, motion: pull([.1, .15, -.2], [.4, .3, -3]), removes: ['gloveBoxTray'] }),
  S('gloveBoxCover', 'Slide the back cover up, then pull it toward you.', { tools: [], view: glove, motion: pull([0, .22, 0], [0, .3, -3]), removes: ['gloveBoxCover'] }),
  S('cabinFilterCover', 'Press the tabs at both ends and take the filter cover off.', { tools: [], view: glove, motion: pull([0, 0, -.3], [0, -.2, -2.4]), removes: ['cabinFilterCover'] }),
  S('cabinFilter', 'Pull the old filter straight out.', { tools: [], view: glove, motion: pull([0, 0, -1.6], [0, -.1, -3.4]), removes: ['cabinFilter'], stuck: ['Keep it level. Leaves and dust lie on top of it.', 'Note which way its arrow points.'] }),
  S('cabinFilter', 'Slide the new filter in with the arrow pointing up.', { fits: ['cabinFilter'], tools: [], view: glove, motion: fit([0, 0, -1.6], [0, -.1, -3.4]), specs: [['Filter', '88508-01010 or 88508-04010'], ['Mark', 'THIS SIDE UP']] }),
  S('cabinFilterCover', 'Snap the filter cover in at both ends.', { fits: ['cabinFilterCover'], tools: [], view: glove, motion: fit([0, 0, -.3], [0, -.2, -2.4]) }),
  S('gloveBoxCover', 'Fit the back cover and slide it down.', { fits: ['gloveBoxCover'], tools: [], view: glove, motion: fit([0, .22, 0], [0, .3, -3]) }),
  S('gloveBoxTray', 'Slide the tray in.', { fits: ['gloveBoxTray'], tools: [], view: glove, motion: fit([.1, .15, -.2], [.4, .3, -3]) }),
  S('gloveBox', 'Close the glove box and try the fan on every speed.', { tools: [], view: glove, pose: { ...openLid, deg: 0 } }),
], ['Cabin air filter, 88508-01010']);

// ================================================================ coolant
const rcap = V('radiatorCap', [-.2, 1, -.5], 9), cock = V('radiatorDrainCock', [-.35, -.55, -1], 5), cockFaint = { seeThrough: ['steeringGearBolts', 'frontDiffMounts', 'panRadiator', 'steeringGear', 'stabilizerBar', 'frontCrossmember', 'radiatorHoseLower', 'radiatorHoseLowerClamps', 'frame', 'fanShroud', 'psPressureHose', 'psReturnHose', 'steeringGearPipes'] }, cpan = V([3, 3, 5.6], [.35, -.12, 1], 17), bottle = V('coolantReservoir', [-.25, .6, -1], 9);
proc('coolantDrain', 'Drain the coolant', ['hotCoolant', 'coolant', 'blocks'], [
  S(null, 'Let the engine cool down completely, best overnight.', { view: wide }), chock('Rear'),
  S('radiatorCap', 'Push the radiator cap down, turn it counterclockwise and take it off.', { tools: ['rags'], view: rcap, motion: { kind: 'turn', deg: 90, lift: .8 }, removes: ['radiatorCap'] }),
  { ...removeRear[0], ...order }, removeRear[1], ...removeFront,
  S('panRadiator', 'Put the pan under the driver’s side of the radiator.', { tools: ['drainPan'], fits: ['panRadiator'], view: cpan, motion: fit([0, 0, 0], [4, 0, 0]) }),
  S('radiatorDrainPipe', 'Push a hose onto the drain nipple and lead it into the pan.', { tools: ['hose38'], view: cock, ...cockFaint }),
  S('radiatorDrainCock', 'Open the drain cock by hand.', { tools: [], view: cock, ...cockFaint, motion: { kind: 'turn', deg: 180 }, specs: [['Comes out', 'About 0.5 gallon']], stuck: ['It is plastic and cracks easily. Never use pliers. A new one is 16417-0C420.', 'For more, open the plug on the passenger’s side of the engine block, through the wheel well. It closes with 9 ft-lb (13 N·m).'] }),
  S('radiatorDrainCock', 'When it only drips, close the drain cock.', { tools: [], view: cock, ...cockFaint, motion: { kind: 'turn', deg: -180 }, specs: [hand] }),
  S('panRadiator', 'Measure what came out and take the pan away.', { tools: ['measuringJug'], removes: ['panRadiator'], view: cpan, motion: pull([0, 0, 0], [4, 0, 0]), stuck: ['Old coolant is poisonous. Take it to a recycling center.'] }),
]);
proc('coolantFill', 'Fill and bleed', ['hotCoolant', 'coolant', 'running', 'runOutside'], [
  S('radiator', 'Pour new coolant slowly into the radiator until it is full.', { label: at('radiatorCap'), tools: ['funnelCoolant'], view: rcap, specs: [['Coolant', 'Toyota Super Long Life, pink, ready mixed'], ['Water', 'Add none'], ['Whole system', '10.5 qt, 11.1 with the engine oil cooler']], stuck: ['Squeeze the upper and lower hose by hand to push air out.'] }),
  S('coolantReservoir', 'Fill the reservoir up to FULL.', { tools: ['funnel'], view: bottle }),
  S('radiatorHoseUpper', 'Set the heater to hot and run the engine until the upper hose gets hot.', { tools: ['workGloves'], view: V('radiatorHoseUpper', [-.4, 1, .2], 10), specs: [['Engine speed', '2,000–2,500 rpm, a few times']], stuck: ['Keep the funnel on the radiator and keep it topped up while bubbles come.', 'Watch the temperature gauge. Switch off if it climbs past the middle.'] }),
  S('radiatorCap', 'Let the engine cool down, top up the radiator and fit the cap.', { fits: ['radiatorCap'], tools: [], view: rcap, motion: { kind: 'turn', deg: -90, lift: .8, fit: true } }),
  S('coolantReservoir', 'Check the level cold after 2 or 3 drives.', { tools: [], view: bottle, specs: [['Level', 'Between LOW and FULL']] }),
], ['Toyota Super Long Life coolant, 1 gallon']);

// ================================================================ battery
const bat = V('battery', [-.5, 1, .55], 14), hold = V('batteryClamp', [-.55, 1, .3], 8.5), bm = V('batteryMinus', [-.4, 1, .6], 6.5), bp = V('batteryPlus', [-.5, 1, .2], 6.5);
const inlb = (a, b) => ['Torque', `${a} in-lb (${b} N·m)`];
proc('batteryTest', 'Test the battery', ['batteryGas'], [
  S('battery', 'With the engine off for an hour, measure the voltage between the two posts.', { tools: ['multimeter'], view: bat, specs: [['Good', '12.4 V or more'], ['Under 12.4 V', 'Charge it and measure again an hour later']], stuck: ['If the voltage is good but the engine turns slowly, have the battery load tested. Parts stores do it for free.'] }),
]);
proc('batteryOut', 'Take the battery out', ['batteryShort', 'batteryGas', 'airbag'], [
  S('batteryMinus', 'Loosen the negative clamp, lift it off and tuck the cable away.', { with: ['batteryMinusCable'], tools: ['wrench10'], view: bm, specs: [['Order', 'First off, last on']], motion: pull([0, .4, 0], [-1, .9, .6]), removes: ['batteryMinus'], stuck: ['Twist the clamp to free it. Don’t pry against the post.', 'The radio and the clock lose their settings.'] }),
  S('batteryPlusCover', 'Open the red cover, loosen the positive clamp and lift it off.', { with: ['batteryPlus', 'batteryPlusCable'], tools: ['wrench10'], view: bp, motion: pull([0, .4, 0], [-1, .9, -.4]), removes: ['batteryPlus', 'batteryPlusCover'] }),
  S('batteryClampNuts', 'Remove the 2 nuts of the hold-down.', { tools: ['socket10', 'ratchet', 'extension'], view: hold, motion: pull([0, .3, 0], [0, 1.2, 0]), removes: ['batteryClampNuts'] }),
  S('batteryClamp', 'Lift the hold-down off.', { tools: [], view: bat, motion: pull([0, .4, 0], [-.6, 1.6, 0]), removes: ['batteryClamp'] }),
  S('battery', 'Lift the battery straight up and out.', { tools: ['workGloves'], view: bat, motion: pull([0, 1.6, 0], [0, 4.4, 1]), removes: ['battery'], specs: [['Weight', 'About 40 lb', 'check']], stuck: ['Keep it level and close to your body.'] }),
]);
proc('batteryIn', 'Fit the battery', ['batteryShort'], [
  S('batteryTray', 'Clean the tray and brush both clamps until the metal shines.', { tools: ['terminalBrush', 'rags', 'gloves'], view: bat, stuck: ['White or green powder is acid. Wash it off with baking soda and water.'] }),
  S('battery', 'Set the battery in with its posts the same way round as before.', { fits: ['battery'], tools: ['workGloves'], view: bat, motion: fit([0, 1.6, 0], [0, 4.4, 1]), specs: [['Size', '24F', 'check']] }),
  S('batteryClamp', 'Put the hold-down on and tighten its 2 nuts.', { with: ['batteryClampNuts'], fits: ['batteryClamp', 'batteryClampNuts'], tools: ['socket10', 'extension', 'torqueIn'], view: bat, motion: fit([0, .4, 0], [-.6, 1.6, 0]), specs: [inlb('53', '6.0')], stuck: ['Tight enough that the battery doesn’t move. More bends its case.'] }),
  S('batteryPlusCover', 'Push the positive clamp on, tighten it and close the cover.', { with: ['batteryPlus', 'batteryPlusCable'], fits: ['batteryPlus', 'batteryPlusCover'], tools: ['socket10', 'torqueIn'], view: bp, motion: fit([0, .4, 0], [-1, .9, -.4]), specs: [inlb('48', '5.4')] }),
  S('batteryMinus', 'Push the negative clamp on and tighten it.', { with: ['batteryMinusCable'], fits: ['batteryMinus'], tools: ['socket10', 'torqueIn'], view: bm, motion: fit([0, .4, 0], [-1, .9, .6]), specs: [inlb('48', '5.4')], stuck: ['A small spark is normal.'] }),
  S('instruments', 'Start the engine and check that no warning light stays on.', { tools: [], view: dial, stuck: ['Set the clock. Turn the steering wheel from lock to lock once if a steering or VSC light stays on, then drive a little.'] }),
], ['Battery, size 24F (check yours)']);

// ================================================================ raise and lower
const E = {
  Front: { end: 'front', other: 'Rear', point: 'frontCrossmember', where: 'Round boss in the middle of the front crossmember', stands: 'under the frame, behind the front wheels', from: 'front' },
  Rear: { end: 'rear', other: 'Front', point: 'rearDiffCarrier', where: 'Middle of the rear differential housing', stands: 'under the frame, behind the rear axle', from: 'back' },
}, kitOf = W => ['jack' + W, 'jack' + W + 'Arm', 'jack' + W + 'Saddle', 'jack' + W + 'Handle'], jackOut = { Front: [[0, 0, 4], [0, 0, 14]], Rear: [[0, 0, -4], [0, 0, -14]] };
const poseOf = (W, k) => { const s = shop.poses[W], q = s[k]; return [{ parts: ['jack' + W, 'jack' + W + 'Handle'], move: q.move }, { parts: ['jack' + W + 'Arm'], pivot: s.pivot, axis: [1, 0, 0], deg: W === 'Front' ? q.deg : q.deg, move: q.move }, { parts: ['jack' + W + 'Saddle'], move: [0, q.saddle, 0] }]; };
const jv = { Front: V([0, 2, 5.2], [1, .1, .75], 24), Rear: V([0, 2, -39], [1, .1, -.75], 26) }, pv = { Front: V([0, 3.1, 2.1], [1, -.12, .45], 9.5), Rear: V([0, 2.7, -35.6], [.75, .06, .68], 11.5) }, sv = { Front: V('standFront', [1, .02, .3], 17, [0, .6, 0]), Rear: V('standRear', [1, .02, -.45], 21, [0, .8, 0]) };
const never = 'Never jack at the sills, the control arms or the oil pan.';
const jackIn = (W, k = 'under') => S('jack' + W, `Roll the jack under the truck from the ${E[W].from}, up to the ${W === 'Front' ? 'front crossmember' : 'rear differential'}.`, { with: kitOf(W).slice(1), fits: kitOf(W), tools: ['jack'], specs: [['Jack at', E[W].where]], view: jv[W], pose: poseOf(W, k), motion: { kind: 'fit', out: jackOut[W] }, stuck: [never, ...(W === 'Rear' ? ['Come in beside the spare tire, and keep the saddle off the drain plug and the brake pipes.'] : ['The boss shows through the notch between the two covers.'])] });
const raise = W => [
  jackIn(W),
  S(E[W].point, 'Pump until the saddle touches. Check that it sits flat and in the middle.', { tools: ['jack'], view: pv[W], pose: poseOf(W, 'touch'), specs: [['Jack at', E[W].where]], stuck: ['If it sits off to one side, let the jack down and move it. The truck can slip off.'] }),
  S('jack' + W, `Raise the ${E[W].end} until the stands fit under the frame. Stay out from under the truck.`, { with: kitOf(W).slice(1), tools: ['jack'], view: jv[W], pose: poseOf(W, 'up'), specs: [['Height', 'Only as high as the job needs']], stuck: ['Only the jack holds the truck now. Keep everyone out from under it.', 'The jack rolls a little as it lifts. Leave it room.'] }),
  S('stand' + W, `Reach in from the side and set a stand on each side, ${E[W].stands}.`, { fits: ['stand' + W], tools: ['stands' + (W === 'Rear' ? 'Tall' : '')], view: sv[W], motion: fit([.4, -.4, 0], [6, -.4, 0]), specs: [['Stands at', 'Flat underside of the frame rail'], ['Height', 'The same on both sides']], stuck: ['Keep them off the pipes along the frame.', ...(W === 'Rear' ? ['The frame is high here. Stands need to reach about 28 inches.', 'Shorter stands can go under the axle tubes, just inside the springs. Keep them off the brake pipes.'] : ['Stands need to reach about 21 inches.', 'If yours are too short, use taller ones. Never put blocks on top of a stand.'])] }),
  S('jack' + W, 'Lower the truck slowly until it rests on both stands.', { with: kitOf(W).slice(1), tools: ['jack'], view: jv[W], pose: poseOf(W, 'free'), stuck: ['Watch both stands as the weight comes onto them. If one leans, raise the truck again and reset it.'] }),
  S('stand' + W, 'Push the truck hard from the side. It must not move on the stands.', { tools: [], view: sv[W], specs: [['Do this', 'Every time, before you reach under the truck']] }),
  S('jack' + W, 'Roll the jack out.', { with: kitOf(W).slice(1), tools: ['jack'], removes: kitOf(W), view: jv[W], motion: { kind: 'pull', out: jackOut[W] } }),
], lower = W => [
  jackIn(W, 'free'),
  S('jack' + W, 'Raise the truck just enough to free both stands.', { with: kitOf(W).slice(1), tools: ['jack'], view: jv[W], pose: poseOf(W, 'up'), specs: [['Jack at', E[W].where]], stuck: ['Check that the saddle sits flat and in the middle before the truck lifts.', 'Stay out from under the truck.'] }),
  S('stand' + W, 'Reach in from the side and take out both stands.', { removes: ['stand' + W], tools: [], view: sv[W], motion: pull([.4, -.4, 0], [6, -.4, 0]) }),
  S('jack' + W, `Lower the ${E[W].end} slowly until the wheels carry the truck.`, { with: kitOf(W).slice(1), tools: ['jack'], view: jv[W], pose: poseOf(W, 'under'), stuck: ['Keep feet and hands clear of the wheels.'] }),
  S('jack' + W, 'Roll the jack out.', { with: kitOf(W).slice(1), tools: ['jack'], removes: kitOf(W), view: jv[W], motion: { kind: 'pull', out: jackOut[W] } }),
];
const park = S(null, 'Park on hard, level ground and set the parking brake.', { view: wide, specs: [['Ground', 'Concrete, flat and level']], stuck: ['Stands sink or tip on gravel, grass, soft asphalt or a slope.'] }), clear = S(null, 'Take tools, rags and pans out from under the truck. Keep everyone clear.', { view: wide });
const liftSafe = ['blocks', 'onlyStands', 'jackPoints'];
proc('raiseFront', 'Raise the front', liftSafe, [park, chock('Rear'), ...raise('Front')]); proc('lowerFront', 'Lower the front', liftSafe, [clear, ...lower('Front'), unchock('Rear')]);
proc('raiseRear', 'Raise the rear', liftSafe, [park, chock('Front', ['The parking brake only holds the rear wheels. With the rear up, only the chocks hold the truck.']), ...raise('Rear')]); proc('lowerRear', 'Lower the rear', liftSafe, [clear, ...lower('Rear'), unchock('Front')]);
const lugR = V('lugsRear', [1, .12, -.35], 15), star = ['Order', 'Star pattern, 2 or 3 rounds'];
proc('raiseAll', 'Raise the whole truck', liftSafe, [
  park, chock('Rear'),
  S('lugsFront', 'Loosen all lug nuts by one turn, while the wheels are on the ground.', { with: ['lugsRear'], tools: ['socket21', 'breakerBar'], view: lugF, motion: loosen, specs: [['Lug nuts', '6 per wheel, 24 in total']], stuck: ['Counterclockwise. Push down on the bar, don’t pull up.'] }),
  ...raise('Front'), ...raise('Rear').map((s, i) => i === 2 ? { ...s, removes: ['chocksRear'] } : s),
]);
proc('swapWheels', 'Move the wheels', ['onlyStands'], [
  S('wheelFront', 'Take off the lug nuts and lift all four wheels off.', { with: ['lugsFront', 'lugsRear', 'wheelRear'], tools: ['socket21', 'ratchet'], removes: ['lugsFront', 'wheelFront', 'lugsRear', 'wheelRear'], view: wheelsV, motion: pull([1, 0, 0], [5, 0, 0]), stuck: ['Mark each tire with chalk: LF, RF, LR, RR.', 'If a wheel is stuck, screw one nut on loosely and kick the tire from the side.'] }),
  S('frontPads', 'Look at the front brake pads through the opening in each caliper.', { tools: ['flashlight', 'ruler'], view: V('frontCaliper', [.8, .45, -.9], 7), specs: [['Replace at', '1.0 mm of lining'], ['Disc', 'Replace at 26.0 mm thick']] }),
  S('hub', 'Brush rust off the faces that the wheels sit against.', { with: ['rearDrum'], tools: ['wireBrush'], view: V('hub', [1, .2, .4], 12) }),
  S('wheelFront', 'Put each wheel on the other end of the same side: front to rear, rear to front.', { with: ['wheelRear'], fits: ['wheelFront', 'wheelRear'], tools: [], view: wheelsV, motion: fit([1, 0, 0], [5, 0, 0]), specs: [['Pattern', 'Toyota’s: straight, never across']], stuck: ['Lift with your foot under the tire.'] }),
  S('lugsFront', 'Screw all lug nuts on by hand until the wheels sit flat.', { with: ['lugsRear'], fits: ['lugsFront', 'lugsRear'], tools: [], view: lugF, motion: on(1), stuck: ['Never oil the threads. The torque is for dry threads.'] }),
]);
proc('lowerAll', 'Lower the truck and tighten', liftSafe, [
  clear, ...lower('Rear'), chock('Rear'), ...lower('Front'),
  S('lugsFront', 'Tighten the front lug nuts crosswise with the torque wrench.', { tools: ['socket21', 'torqueFt'], view: lugF, motion: tight, specs: [tq('83', '113'), star] }),
  S('lugsRear', 'Tighten the rear lug nuts the same way.', { tools: ['socket21', 'torqueFt'], view: lugR, motion: tight, specs: [tq('83', '113'), star], stuck: ['Check all of them again after about 50 miles.'] }),
  S('wheelFront', 'Set the pressure of all four tires.', { with: ['wheelRear'], tools: ['tireGauge'], view: lugF, specs: [['Cold', '30 psi, front and rear', 'check'], ['Label', 'On the driver’s door frame']] }),
  unchock('Rear'),
]);
proc('tpms', 'Reset the tire pressure system', [], [
  S('steeringColumn', 'With the ignition on, hold the tire pressure button under the dash until the light blinks slowly 3 times.', { tools: [], view: V([4.6, 9.4, -9.3], [-.1, .22, -1], 8), seeThrough: ['seat', 'steeringWheel'], specs: [['Where', 'Left of the steering column, low on the dash']], stuck: ['Set the pressures first. The system learns them.'] }),
  S(null, 'Drive for about 10 minutes at 25 mph or more.', { view: wide, specs: [['Done when', 'The display shows the pressure of each tire']] }),
]);

// ================================================================ flat tire
const diag = ['Flat front left', 'Behind the right rear wheel'];
proc('flatReady', 'Get ready', ['flatRoad'], [
  S(null, 'Stop on hard, level ground away from traffic. Turn on the hazard lights and set the parking brake.', { view: wide, stuck: ['Put the shifter in P. Everyone gets out and stands away from the road.'] }),
  S(null, 'Block the wheel diagonally across from the flat one.', { view: wide, tools: ['chocks2'], specs: [['Flat front left', 'Behind the right rear wheel'], ['Flat front right', 'Behind the left rear wheel'], ['Flat rear left', 'In front of the right front wheel'], ['Flat rear right', 'In front of the left front wheel']] }),
  S('rearSeat', 'Swing the rear seat cushion up and take out the jack and the tool bag.', { tools: [], view: V('rearSeat', [.5, .9, 1], 22), specs: [['Strap', 'Pull it to unlock the cushion'], ['Lid', 'Turn the knob counterclockwise']] }),
]);
const jackPoint = [['Front', 'Frame rail just behind the front wheel'], ['Rear', 'Axle housing, close to the flat wheel']];
proc('flatSwap', 'Change the wheel', ['flatJack'], [
  S('lugsFront', 'Loosen the lug nuts of the flat wheel by one turn.', { tools: ['lugWrench'], view: lugF, motion: loosen, stuck: ['Stand on the wrench if you have to.'] }),
  S('frame', 'Set the jack under the point next to the flat wheel.', { tools: ['carJack'], view: V([5, 3.6, -7.2], [1, -.12, .3], 14), specs: jackPoint, stuck: ['At the rear, the groove of the jack fits the round axle housing.', 'Keep the jack off the brake pipes.'] }),
  S('wheelFront', 'Raise the truck until the tire is just off the ground. Never reach under it.', { tools: ['carJack'], view: lugF }),
  S('wheelFront', 'Take off the lug nuts and the wheel.', { with: ['lugsFront'], removes: ['wheelFront', 'lugsFront'], tools: ['lugWrench'], view: lugF, motion: pull([1, 0, 0], [5, 0, 0]), stuck: ['Lay the wheel flat with its outside up, so that it isn’t scratched.'] }),
  S('wheelFront', 'Put the spare on and screw the nuts on by hand.', { with: ['lugsFront'], fits: ['wheelFront', 'lugsFront'], tools: [], view: lugF, motion: fit([1, 0, 0], [5, 0, 0]), specs: [['Alloy wheel nuts on the steel spare', 'Tighten until the tapered part touches the wheel']] }),
  S('lugsFront', 'Lower the truck and tighten the lug nuts crosswise.', { tools: ['lugWrench', 'torqueFt'], view: lugF, motion: tight, specs: [tq('83', '113'), star], stuck: ['No torque wrench on the road? Tighten them firmly and check them with one the same day.'] }),
]);
proc('flatStow', 'Pack up', [], [
  S('spareCarrier', 'Hang the flat tire under the bed in place of the spare.', { tools: ['carJack'], view: spareLow, specs: [['Turn', 'Clockwise until it is tight']], stuck: ['The bracket may not fit through the alloy wheel from the outside. Then put the tire in the bed and tie it down.'] }),
  S('wheelFront', 'Check the pressure of the spare as soon as you can.', { tools: ['tireGauge'], view: lugF, specs: [['Cold', '30 psi']] }),
]);
