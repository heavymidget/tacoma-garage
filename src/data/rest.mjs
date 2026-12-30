// Jobs, checks, tools, safety notes, places and the service plan
import { parts } from './parts.mjs';
import { at } from './procedures.mjs';
const r = v => +v.toFixed(2), V = (p, dir, dist, off = [0, 0, 0]) => { const a = at(p).map((x, i) => x + off[i]), l = Math.hypot(...dir); return { from: a.map((x, i) => r(x + dir[i] / l * dist)), at: a.map(r) }; };

// Everything that names the vehicle. gen.mjs writes it into the page, so a new one changes it here only
export const car = {
  id: 'tacoma-2018', // progress is saved under this name: choose a new one for another vehicle
  name: '2018 Tacoma TRD Off-Road',
  brand: ['2018', 'Tacoma', 'TRD Off-Road'], // the name at the top of the page, with the middle word in bold
  noun: 'truck', // how the page speaks of it: "My truck", "Check on truck"
  title: 'Tacoma garage',
  about: '3D repair guide for a white 2018 Toyota Tacoma TRD Off-Road, Double Cab with the 6-foot bed. Turn the truck, open the hood, tap a part for its name, part number and torque, or pick a job and follow it step by step beside the 3D view. Look inside the engine, the transmission, the 4WD drivetrain, the power steering and the brakes while they run. Shows which service is due by mileage and logs finished jobs. Works on a phone.',
  size: { length: 572.7, width: 191, height: 179.2, wheelbase: 358.2, nose: 93 }, // in cm. nose: from the front axle to the front bumper
  sources: [['Toyota’s manuals'], ['owners’ guides']], // where steps and torques come from. ['name', 'https://...'] makes a link
  saveCar: true,
};

export const areas = {
  car: { name: 'Truck', view: { from: [40, 19, 36], at: [0, 7.4, -19.5], wide: true }, light: { at: [0, 6, -20], turn: 0, reach: 33 } },
  bay: { name: 'Engine bay', view: { from: [0, 27, 17], at: [0, 8.8, .6], wide: true }, light: { at: [0, 8, 1], turn: 0, reach: 11 } },
  under: { name: 'Underside', view: { from: [22, -9, 14], at: [0, 4, -10], wide: true }, light: { at: [0, 4, -14], turn: 0, reach: 26 } },
  cabin: { name: 'Cab', view: { from: [.6, 15.6, -20], at: [0, 9.6, -9], wide: true }, light: { at: [0, 9, -13], turn: 180, reach: 13 } },
};
export const files = {
  base: { name: 'the engine', area: 'bay', model: 'model/base.glb.txt' }, body: { name: 'the body', area: 'car', model: 'model/body.glb.txt', shell: true }, wheels: { name: 'the wheels', area: 'car', model: 'model/wheels.glb.txt' },
  chassis: { name: 'the underside', area: 'under', model: 'model/chassis.glb.txt' }, cabin: { name: 'the cab', area: 'cabin', model: 'model/cabin.glb.txt' }, drums: { name: 'the rear brakes', area: 'under', model: 'model/drums.glb.txt' }, shop: { name: 'jack and stands', area: 'under', model: 'model/shop.glb.txt' },
};
export const first = ['body', 'wheels', 'base', 'chassis'];

export const safety = {
  blocks: 'Block the wheels. The transmission’s P alone can let the truck roll.',
  onlyStands: 'Never go under a truck that only a jack holds up. It can slip or fall and kill you.',
  jackPoints: 'Jack only at the front crossmember or the rear differential. The place for the stands is under the frame.',
  exhaust: 'Let the exhaust cool completely. It runs close to the plugs and joints.',
  gearOil: 'Wear gloves and eye protection. Wash used gear oil off your skin.',
  hotOil: 'Hot oil and exhaust parts cause burns. Let the engine cool until you can touch it.',
  usedOil: 'Wear gloves. Wash used engine oil off your skin with soap and water right away.',
  atfOnly: 'Use only Toyota ATF WS. Other fluids ruin the transmission. The fluid in the power steering is a different one.',
  running: 'Keep hands, hair and clothing away from the belt and the fan while the engine runs.',
  runOutside: 'Run the engine only outdoors or with the garage door open. Exhaust gas kills.',
  psFluid: 'Keep the fluid off the drive belt and hot exhaust parts. It smokes, and it makes the belt slip.',
  engineOff: 'Keep the engine off and the key out of the cab while your hands are near the belt.',
  coldEngine: 'Work on a cold engine. The fan can start to turn and metal parts burn.',
  hotCoolant: 'Never open the radiator cap on a hot engine. Boiling coolant sprays out.',
  coolant: 'Coolant is poisonous and tastes sweet. Keep children and pets away, and rinse up spills.',
  batteryShort: 'Take the negative cable off first and put it on last. A wrench between plus and metal makes a big spark.',
  batteryGas: 'Batteries give off gas that can explode. No flames, no smoking.',
  airbag: 'After the negative cable is off, wait 90 seconds before you work near an airbag.',
  flatRoad: 'Get well away from traffic. If you can’t, stay out of the truck and call for help.',
  ignitionOff: 'Leave the ignition off. The brake booster has an electric pump that builds up pressure by itself.',
  brakeDust: 'Brake dust harms your lungs. Never blow it off. Wet it with brake cleaner and wear a dust mask.',
  noPedal: 'Nobody may press the brake pedal while pads or a drum are off. The pistons would pop out.',
  brakeFluid: 'Brake fluid eats paint. Rinse spilled drops off with water right away.',
  springs: 'Wear eye protection. The springs are strong and can fly off.',
  testBrakes: 'Never drive before the pedal is high and firm.',
  flatJack: 'Never put any part of your body under the truck while the jack holds it. Never start the engine.',
};

export const extraTools = {
  hex10: 'Hex bit socket, 10 mm', hex5: 'Hex bit socket, 5 mm', hex6: 'Hex key or bar, 6 mm', socket19: '19 mm socket', measuringJug: 'Measuring jug', greaseGun: 'Grease gun with a flexible hose', jumperWire: 'Short jumper wire', flareWrench: 'Flare nut wrench', hose38: 'Clear hose, 3/8 in inside',
  funnelCoolant: 'Spill-free coolant funnel', brakeCleaner: 'Brake cleaner', punch: 'Punch, about 5 mm', hammer: 'Hammer', micrometer: 'Micrometer, or a caliper that reaches over the edge', dialGauge: 'Dial gauge with a magnetic stand', pryBar: 'Flat pry bar', wireHook: 'Hook or strong wire', marker: 'Paint marker', brakeGrease: 'Brake grease', tempGrease: 'High-temperature brake grease', dustMask: 'Dust mask, N95', drumGauge: 'Brake drum gauge or long caliper', springTool: 'Brake spring tool', holdDownTool: 'Tool for hold-down springs', brakeSpoon: 'Brake adjusting tool or flat-blade screwdriver', socket12: '12 mm socket', socket17: '17 mm socket',
  carJack: 'Jack, handle and extension from under the rear seat', filterWrench: 'Oil filter wrench, 64 mm with 14 flutes', stands: '2 jack stands, 3 tons, about 21 in high', standsTall: '2 tall jack stands, about 28 in high', jack: 'Floor jack, 3 tons', drainPan: 'Drain pan, 7 quarts or more', level: 'Spirit level', chocks: 'Wheel chocks, 2 per wheel', chocks2: '2 wheel chocks', lugWrench: 'Lug wrench from the tool bag', tireGauge: 'Tire pressure gauge', fluidPump: 'Fluid pump with hose', wrench10: '10 mm wrench',
};

export const fitted = { drain: { name: 'Oil drain', now: 'Fumoto valve', options: { plug: 'Factory drain plug' } } };

const under = ['chassis'], F = (...f) => f;
export const jobs = {
  psLeak: { name: 'Power steering leak', area: 'bay', files: F('base', 'chassis', 'cabin'), part: 'psReservoir', parts: [], procedures: [], view: V('psReservoir', [.4, .55, -1], 9), related: [['psFluid', 'Top up and bleed only'], ['steerIn', 'The places that leak, and how the fluid gets there', 'leak']] },
  psFluid: { name: 'Power steering fluid', area: 'bay', files: F('base', 'chassis', 'cabin', 'shop'), part: 'psReservoir', parts: [], procedures: ['psTopUp', 'raiseFront', 'psBleed', 'lowerFront', 'psIdle'], view: V('psReservoir', [.42, .5, -1], 9), related: [['psLeak', 'Fluid never gets used up. If it is low, it leaks somewhere'], ['steerIn', 'What the fluid does', 'fluid']] },
  frontDiff: { name: 'Front differential oil', area: 'under', files: under.concat('shop'), part: 'frontDiff', parts: ['frontDiffFillGasket', 'frontDiffDrainGasket'], procedures: ['parkWarm', 'removeRearCover', 'drainFrontDiff', 'fillFrontDiff', 'driveCheck', 'fitRearCover', 'clearOut'], view: V('frontDiff', [.8, -.5, -.7], 13), seeThrough: ['lowerArm', 'rearCrossmember', 'skidRear', 'skidRearBolts'], related: [['rearDiff', 'Same oil. Both together take about 5.8 qt, so buy 6'], ['transferCase', 'Do all three at once'], ['uJoints', 'The rear cover is off already'], ['frontIn', 'The gears that run in this oil']] },
  rearDiff: { name: 'Rear differential oil', area: 'under', files: under.concat('shop', 'wheels'), part: 'rearAxle', parts: ['rearDiffFillGasket', 'rearDiffDrainGasket'], procedures: ['parkWarm', 'lowerSpare', 'drainRearDiff', 'fillRearDiff', 'raiseSpare', 'driveCheck', 'clearOut'], view: V('rearDiffFill', [-.6, -.25, -1], 15), related: [['frontDiff', 'Same oil. Both together take about 5.8 qt, so buy 6'], ['transferCase', 'Do all three at once'], ['rearIn', 'The gears that run in this oil']] },
  transferCase: { name: 'Transfer case oil', area: 'under', files: under.concat('shop'), part: 'transferCase', parts: ['transferFillGasket', 'transferDrainGasket'], procedures: ['parkWarm', 'drainTransfer', 'fillTransfer', 'driveCheck', 'clearOut'], view: V('transferCase', [.6, -.3, -1], 15), related: [['frontDiff', 'Due at the same time, but with a different oil'], ['rearDiff', 'Due at the same time, but with a different oil'], ['transferIn', 'The gears and the chain that run in this oil']] },
  transFluid: { name: 'Transmission fluid', area: 'under', files: under.concat('shop', 'cabin'), part: 'transPan', parts: ['transDrainGasket', 'transOverflowGasket', 'transRefillOring'], procedures: ['transReady', 'drainTrans', 'refillTrans', 'levelTrans', 'driveCheck', 'clearOut'], view: V('transPan', [.4, -1, -.5], 16), related: [['transIn', 'What the fluid does', 'fluid']] },
  oilChange: { name: 'Engine oil and filter', area: 'under', files: F('base', 'chassis', 'shop'), part: 'oilFilterCap', parts: ['oilFilter'], procedures: ['oilReady', 'removeCovers', { proc: 'drainAtValve', ifFitted: 'drain/now' }, { proc: 'drainAtPlug', ifFitted: 'drain/plug' }, 'removeOilFilter', 'fitOilFilter', 'fillOil', 'fitCovers', 'clearOut'], view: V('oilFilterCap', [.5, -.5, 1], 13), seeThrough: ['skidFront', 'skidFrontBolts'], related: [['uJoints', 'Grease them with every oil change'], ['tireRotation', 'Due at about the same time'], ['engineIn', 'Where the oil runs', 'oil']] },
  coolant: { name: 'Coolant', area: 'bay', files: F('base', 'chassis', 'shop'), part: 'coolantReservoir', parts: [], procedures: ['coolantDrain', 'coolantFill', 'fitCovers', 'clearOut'], view: V('coolantReservoir', [.15, .8, -1], 11), related: [['engineIn', 'Where the coolant runs', 'coolant']] },
  uJoints: { name: 'Grease the driveshaft joints', area: 'under', files: under.concat('shop'), part: 'frontDriveshaft', parts: [], procedures: ['greaseReady', 'greaseFront', 'greaseRear', 'clearOut'], view: V('frontDriveshaft', [.9, -.4, -.35], 15), related: [['oilChange', 'Do both on the same day']] },
  driveBelt: { name: 'Drive belt', area: 'bay', files: F('base'), part: 'driveBelt', parts: ['driveBelt'], procedures: [], view: V([.4, 7.4, 3.9], [.12, .3, 1], 17), seeThrough: ['fanShroud', 'radiator', 'radiatorFan', 'fanClutch', 'radiatorHoseUpper', 'radiatorHoseLower', 'radiatorSupport', 'acCondenser', 'radiatorCover', 'coolantReservoir', 'coolantReservoirCap', 'psReservoir', 'hoodLock', 'bayHarness', 'radiatorCap', 'psReturnHose', 'psPressureHose', 'radiatorCoverClips', 'acHoses'] },
  airFilter: { name: 'Engine air filter', area: 'bay', files: F('base'), part: 'airFilter', parts: ['airFilter'], procedures: ['airFilter'], view: V('airBoxLid', [.22, 1, .62], 13), seeThrough: ['airBoxLid', 'airBoxClips'], related: [['cabinFilter', 'The other air filter']] },
  cabinFilter: { name: 'Cabin air filter', area: 'cabin', files: F('cabin'), part: 'cabinFilter', parts: ['cabinFilter'], procedures: ['cabinFilter'], view: V('gloveBox', [.2, .3, -1], 9), seeThrough: ['gloveBox', 'gloveBoxTray', 'gloveBoxCover', 'cabinFilterCover'], related: [['airFilter', 'The other air filter']] },
  tireRotation: { name: 'Tire rotation', area: 'under', files: F('wheels', 'chassis', 'shop', 'cabin'), part: 'wheelFront', parts: [], procedures: ['raiseAll', 'swapWheels', 'lowerAll', 'tpms'], view: { from: [58, 15, 6], at: [0, 5, -18], wide: true }, related: [['oilChange', 'Due at about the same time']] },
  frontBrakes: { name: 'Front brakes', area: 'under', files: F('chassis', 'wheels', 'shop'), part: 'frontPads', parts: [], procedures: [], view: V([7.05, 3.86, -.9], [.67, .23, -.7], 6.7), seeThrough: ['wheelFront', 'lugsFront'], related: [['brakeFrontIn', 'What the pistons, seals and pads do', 'fluid'], ['rearBrakes', 'Check them in the same week'], ['tireRotation', 'The wheels are off then, a good time to look at the pads']] },
  rearBrakes: { name: 'Rear drum brakes', area: 'under', files: F('chassis', 'wheels', 'shop', 'drums', 'cabin'), part: 'shoeFront', parts: [], procedures: [], view: V([7.1, 3.81, -35.82], [1, .22, .35], 10), seeThrough: ['rearDrum', 'rearHub', 'wheelRear', 'lugsRear'], related: [['brakeRearIn', 'How the shoes, the star wheel and the parking brake work', 'fluid'], ['frontBrakes', 'Check them in the same week'], ['rearDiff', 'Gear oil in a drum comes from the rear axle']] },
  battery: { name: 'Battery', area: 'bay', files: F('base', 'cabin'), part: 'battery', parts: ['battery'], procedures: [], view: V('battery', [-.5, 1, .55], 16) },
  flatTire: { name: 'Flat tire', area: 'under', files: F('wheels', 'chassis', 'cabin'), part: 'spareWheel', parts: [], procedures: ['flatReady', 'lowerSpare', 'flatSwap', 'flatStow'], view: V('spareWheel', [.6, -.3, -1], 24) },
  raiseTruck: { name: 'Raise the truck', area: 'under', files: F('chassis', 'shop', 'wheels'), part: 'standFront', parts: [], procedures: [], view: V([3, 2.6, -4.4], [1, .06, -.12], 23) },
};
export const menu = [['Oils and fluids', ['oilChange', 'frontDiff', 'rearDiff', 'transferCase', 'transFluid', 'coolant', 'uJoints']], ['Steering', ['psLeak', 'psFluid']], ['Filters and belt', ['airFilter', 'cabinFilter', 'driveBelt']], ['Brakes', ['frontBrakes', 'rearBrakes']], ['Wheels', ['tireRotation', 'flatTire', 'raiseTruck']], ['Battery', ['battery']]];

// ---------------------------------------------------------------- finding the leak
const L = (part, dir, dist, off) => V(part, dir, dist, off), faint = ['camActuators', 'dipstick', 'dipstickTube', 'airBoxLid', 'airBoxClips', 'airFilter', 'airHoseClamps', 'stabilizerBar', 'psReservoir', 'psCap', 'fanShroud', 'radiator', 'radiatorFan', 'fanClutch', 'radiatorHoseUpper', 'radiatorHoseUpperClamps', 'airBoxLower', 'coolantReservoir', 'coolantReservoirCap', 'coolantReservoirHose', 'radiatorSupport', 'acCondenser', 'radiatorCover', 'radiatorCoverClips', 'waterOutlet', 'innerFender', 'washerTank', 'airHose', 'airDuct', 'hoodLock', 'bayHarness', 'radiatorCap'];
const look = ['flashlight', 'mirror'];
extraTools.mirror = 'Small mirror on a stick';
export const checks = {
  psLeak: {
    start: 'fill', undo: { psClean: 'fitCovers' },
    steps: {
      fill: { run: 'psTopUp', to: 'clean' }, clean: { run: 'psClean', to: 'reservoir' },
      reservoir: { part: 'psReservoir', do: 'Look at the reservoir, its cap and the two hoses under it.', tools: ['flashlight'], view: L('psReservoir', [.42, .4, -1], 8, [0, -.2, 0]), seeThrough: ['airBoxLower', 'airDuct'], ask: 'Where is it wet?', answers: [['At the cap or the top', 'cap'], ['At a hose under it', 'hoseEnds'], ['Nowhere, it is dry', 'inlet']] },
      inlet: { part: 'psSupplyHose', with: ['psSupplyClamps'], do: 'Follow the supply hose to the pump and look at its clamp there.', tools: look, view: V([-2.72, 8.28, 3.34], [.1, .75, .9], 5.2), label: [-2.79, 8.35, 3.37], seeThrough: faint, ask: 'Is the end of the hose wet?', answers: [['Yes', 'hoseEnds'], ['No', 'union']] },
      union: { part: 'psPressureUnion', do: 'Look at the bolt that joins the pressure hose to the pump.', tools: look, view: L('psPressureUnion', [-.35, 1, .45], 6), seeThrough: faint, ask: 'Is it wet around the bolt?', answers: [['Yes', 'gasket'], ['No', 'pump']] },
      pump: { part: 'psPump', do: 'Look behind the pump’s pulley and along the pump’s seams.', tools: look, view: L('psPump', [-.5, .8, .5], 7), seeThrough: faint, ask: 'Is the pump itself wet?', answers: [['Yes, with red or yellow fluid', 'pumpSeal'], ['Yes, with brown or black oil', 'engineOil'], ['No', 'lines']] },
      lines: { part: 'psPressureHose', with: ['psReturnHose', 'psReturnClamps'], do: 'Follow both hoses and pipes down to the steering gear.', tools: look, view: L('psPressureHose', [-.5, -.15, 1], 15), label: [-3.18, 6.4, 3.5], seeThrough: [...faint, 'frontCrossmember', 'stabilizerBar', 'frame'], specs: [['Feel for', 'Soft, swollen or chafed spots']], ask: 'Is a hose or a pipe wet?', answers: [['A hose or a pipe', 'hose'], ['The pipe fittings on the steering gear', 'fitting'], ['Neither', 'boots']] },
      boots: { part: 'rackBoot', do: 'Squeeze the rubber boot at each end of the steering gear.', tools: ['flashlight', 'gloves'], view: L('rackBoot', [.5, -.7, 1], 9), side: 'both', specs: [['A dry boot', 'Folds flat and springs back'], ['A boot with fluid', 'Feels heavy and sloshes']], stuck: ['Loosen the small outer clamp and pull the boot back a little. Fluid runs out if the seal leaks.'], ask: 'Is there fluid in a boot?', answers: [['Yes, on one side or both', 'gearSeal'], ['No', 'none']] },
    },
    ends: {
      cap: { name: 'Overfilled or loose cap', part: 'psCap', parts: [], advice: ['Draw the fluid down to the upper cold mark with a syringe.', 'Screw the cap on until it stops, and wipe everything dry.', 'Look again after a few drives.'] },
      hoseEnds: { name: 'Supply hose clamp', part: 'psSupplyClamps', parts: [], procedures: ['psSupplyClamp'], after: { ask: 'Is it dry after a few drives?', no: 'union' } },
      gasket: { name: 'Gasket of the pressure hose', part: 'psPressureUnion', parts: [], procedures: ['psUnion'], after: { ask: 'Is it dry after a few drives?', no: 'pump' } },
      pumpSeal: { name: 'Pump seal', part: 'psPump', parts: [], advice: ['The pump has to be replaced. Its seal is worn.', 'The belt comes off for it. The 2 pump bolts take 15 ft-lb (21 N·m), the hose union 37 ft-lb (50 N·m) with a new gasket.', 'Flush the old fluid out, fill with ATF DEXRON II or III and bleed the air out.', 'Until then, check the level every week. A dry pump howls and fails.'] },
      engineOil: { name: 'Engine oil, not steering fluid', part: 'timingCover', parts: [], advice: ['Brown or black oil behind the pump comes from the engine, often from the timing chain cover.', 'Clean it off and look again after a drive, to see where it starts.', 'Sealing the cover is a big job. Ask a shop for a quote, and check the oil level often until then.'] },
      hose: { name: 'Worn hose or pipe', part: 'psPressureHose', parts: [], advice: ['Replace the hose or pipe that is wet. Don’t patch it: the pressure is too high.', 'The union at the pump takes 37 ft-lb (50 N·m) and a new gasket, the fitting at the gear 18 ft-lb (24 N·m).', 'Fill and bleed the system afterwards.'] },
      fitting: { name: 'Loose pipe fitting', part: 'steeringGearPipes', parts: [], procedures: ['psFittings'], after: { ask: 'Is it dry after a few drives?', no: 'boots' } },
      gearSeal: { name: 'Seals of the steering gear', part: 'steeringGear', parts: [], advice: ['The seals inside the steering gear leak. New boots only hide it.', 'The whole steering gear gets replaced, new or rebuilt. Its bolts take 70 ft-lb (95 N·m), the tie rod end nuts 67 ft-lb (91 N·m).', 'The wheels must be aligned afterwards.', 'Ask a dealer first whether a repair is covered. Until it is fixed, keep the fluid between the marks.'] },
      none: { name: 'No leak found', part: 'psReservoir', parts: [], advice: ['Add UV dye for power steering fluid, drive for a week and look again with a UV lamp.', 'Write down the level after every few drives. That shows how fast it goes.', 'A leak that only shows under pressure needs a helper: he holds the wheel at full lock for 2 to 3 seconds while you look.'] },
    },
  },
  driveBelt: { ask: 'What do you want to do?', ends: { look: { name: 'Look it over', part: 'driveBelt', parts: [], procedures: ['beltLook'] }, replace: { name: 'Replace it', part: 'driveBelt', parts: ['driveBelt'], procedures: ['beltLook', 'beltOff', 'beltOn'] } } },
  battery: { ask: 'What do you want to do?', ends: { test: { name: 'Test it', part: 'battery', parts: [], procedures: ['batteryTest'] }, replace: { name: 'Replace it', part: 'battery', parts: ['battery'], procedures: ['batteryTest', 'batteryOut', 'batteryIn'] } } },
  frontBrakes: { ask: 'What do you want to do?', ends: {
    look: { name: 'Look and measure', part: 'frontPads', parts: [], procedures: ['frontWheelsOff', 'frontBrakeLook', 'frontWheelsOn'] },
    pads: { name: 'New pads', part: 'frontPads', parts: ['frontPads', 'frontPadShims'], procedures: ['frontWheelsOff', 'frontBrakeLook', 'frontPadsOut', 'frontPadsIn', 'firmPedal', 'frontWheelsOn', 'brakeTest'] },
    discs: { name: 'New pads and discs', part: 'frontRotor', parts: ['frontPads', 'frontPadShims', 'frontRotor'], procedures: ['frontWheelsOff', 'frontPadsOut', 'frontDiscOff', 'frontDiscOn', 'frontPadsIn', 'firmPedal', 'frontWheelsOn', 'brakeTest'] } } },
  rearBrakes: { ask: 'What do you want to do?', ends: {
    look: { name: 'Look, clean and adjust', part: 'shoeFront', parts: ['drumGasket'], procedures: ['rearWheelsOff', 'drumsOff', 'drumLook', 'drumsOn', 'rearWheelsOn'] },
    shoes: { name: 'New shoes', part: 'shoeFront', parts: ['shoeFront', 'cWashers', 'drumGasket'], procedures: ['rearWheelsOff', 'drumsOff', 'drumLook', 'shoesOut', 'shoesIn', 'drumsOn', 'rearWheelsOn', 'brakeTest'] } } },
  raiseTruck: { ask: 'What do you want to raise?', ends: { front: { name: 'Front only', part: 'standFront', parts: [], procedures: ['raiseFront', 'lowerFront'] }, rear: { name: 'Rear only', part: 'standRear', parts: [], procedures: ['raiseRear', 'lowerRear'] } } },
};

export const bodyPanels = ['innerFender', 'firewall', 'firewallMat', 'cowl', 'radiatorSupport'];
export const hood = { file: 'body', parts: ['hood', 'hoodInsulation'], pose: { pivot: [0, 12.62, -5.3], axis: [1, 0, 0], deg: -50 }, part: 'hood' };

// ---------------------------------------------------------------- the service plan: what is done how often. When it was last done is in app/mine.js
export const service = {
  items: {
    ps: { name: 'Power steering fluid', job: 'psLeak', also: ['psFluid'] },
    frontDiff: { name: 'Front differential oil', job: 'frontDiff', every: { miles: 30000 } },
    rearDiff: { name: 'Rear differential oil', job: 'rearDiff', every: { miles: 30000 } },
    transfer: { name: 'Transfer case oil', job: 'transferCase', every: { miles: 30000 } },
    atf: { name: 'Transmission fluid', job: 'transFluid', every: { miles: 40000 }, soft: true },
    belt: { name: 'Drive belt, inspect', job: 'driveBelt', every: { miles: 15000 } },
    cabin: { name: 'Cabin air filter', job: 'cabinFilter', every: { miles: 15000 } },
    rotation: { name: 'Tire rotation', job: 'tireRotation', every: { miles: 5000 } },
    oil: { name: 'Engine oil and filter', job: 'oilChange', every: { miles: 5000, months: 6 } },
    grease: { name: 'Driveshaft joints', job: 'uJoints', every: { miles: 5000 } },
    air: { name: 'Engine air filter', job: 'airFilter', every: { miles: 15000 } },
    plugs: { name: 'Spark plugs', every: { miles: 60000 } },
    frontBrakes: { name: 'Front brakes, measure', job: 'frontBrakes', every: { miles: 30000, months: 36 } },
    rearBrakes: { name: 'Rear brakes, measure', job: 'rearBrakes', every: { miles: 30000, months: 36 } },
    brakeFluid: { name: 'Brake fluid', every: { miles: 30000 } },
    coolant: { name: 'Coolant', job: 'coolant', every: { miles: 50000, months: 60 } },
  },
};
