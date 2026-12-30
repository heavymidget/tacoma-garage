// Every part the app can name. P(id, name, objects, what it does, { number, specs, axis, on, holds, ends, around, spare, until })
export const parts = {};
const P = (id, name, nodes, does, more = {}) => { parts[id] = { name, nodes: nodes.split(' '), does, ...more }; };
const T = Math.PI / 180 * 3, E = (x, y, z) => [x, +(y * Math.cos(T) + z * Math.sin(T)).toFixed(4), +(z * Math.cos(T) - y * Math.sin(T)).toFixed(4)]; // a direction on the engine, which leans back 3 degrees
const fwd = E(0, 0, 1), aft = E(0, 0, -1), dn = E(0, -1, 0), up = E(0, 1, 0), q = (k, v, c) => c ? [k, v, 'check'] : [k, v];

// ---------------- engine
P('engineBlock', 'Engine block', 'engine_block', 'Holds the crankshaft, the pistons and the coolant and oil channels. The 3.5 L V6 is Toyota’s 2GR-FKS.');
P('cylinderHead', 'Cylinder head', 'cylinder_head', 'Closes the cylinders of one bank and carries the valves and camshafts.', { on: ['engineBlock'] });
P('valveCover', 'Valve cover', 'valve_cover', 'Keeps the oil in on top of the camshafts.', { on: ['cylinderHead'] });
P('ignitionCoils', 'Ignition coils', 'ignition_coils', 'Make the spark for the plug below. Each plug has its own coil.', { on: ['valveCover'], specs: [q('Quantity', '6'), q('Bolts', '10 mm'), q('Spark plugs under them', 'Denso FK20HBR8, 0.8 mm gap, 13 ft-lb (18 N·m)')] });
P('timingCover', 'Timing chain cover', 'timing_cover', 'Closes the front of the engine over the timing chains. An oil leak here can look like a power steering leak, because it sits right behind the pump.', { on: ['engineBlock'] });
P('camActuators', 'Cam timing actuators', 'cam_actuators', 'Turn the camshafts a little earlier or later to suit speed and load.', { on: ['timingCover'] });
P('engineCover', 'Engine cover', 'engine_cover', 'Quiets the engine and hides it. It pulls straight up off its rubber mounts.', { on: ['intakeManifold'] });
P('intakeManifold', 'Intake manifold', 'intake_manifold', 'Spreads the air to the six cylinders.', { on: ['cylinderHead'] });
P('throttleBody', 'Throttle body', 'throttle_body', 'Lets in as much air as the gas pedal asks for.', { on: ['intakeManifold'] });
P('exhaustManifold', 'Front catalytic converter', 'exhaust_manifold', 'Cleans the exhaust of one bank. It bolts straight to the cylinder head, because the exhaust manifold is part of the head. Stays hot enough to burn you long after the engine is off.', { on: ['cylinderHead'] });
P('exhaustShield', 'Exhaust heat shield', 'exhaust_shield', 'Keeps the heat of the exhaust away from hoses and wires.', { on: ['exhaustManifold'] });
P('engineMount', 'Engine mount', 'engine_mount', 'Carries the engine on the frame and swallows its shaking.', { on: ['frame'] });
P('engineHarness', 'Engine wiring', 'engine_harness', 'Joins the sensors, coils and injectors to the engine computer.');
P('bayHarness', 'Engine bay wiring', 'bay_harness', 'Feeds the lamps, the fan and everything else around the engine bay.');

// ---------------- belt drive
P('driveBelt', 'Drive belt', 'drive_belt', 'One ribbed belt turns the water pump, generator, A/C compressor and power steering pump.', { number: '90916-A2037', specs: [q('Type', '7PK2120, 7 ribs'), q('Inspect', 'At 60,000 miles, then every 15,000')], around: ['crankPulley', 'psPumpPulley', 'waterPumpPulley', 'idlerUpper', 'idlerLower', 'idler1', 'generator', 'acCompressor', 'tensionerPulley'] });
P('crankPulley', 'Crankshaft pulley', 'crank_pulley', 'Drives the belt. A rubber ring inside it damps the crankshaft’s vibration.', { on: ['timingCover'] });
P('crankBolt', 'Crankshaft pulley bolt', 'crank_bolt', 'Holds the pulley on the crankshaft. Turn it clockwise to turn the engine over by hand.', { axis: fwd, holds: ['crankPulley'] });
P('waterPumpPulley', 'Water pump pulley', 'water_pump_pulley', 'Turns the water pump and the radiator fan. The belt runs over it twice, on top and below.', { on: ['waterPump'] });
P('waterPump', 'Water pump', 'water_pump', 'Pushes the coolant through the engine and the radiator.', { on: ['timingCover'] });
P('idlerUpper', 'Upper idler pulley', 'idler_upper', 'Bends the belt so that it wraps farther around the generator. The belt’s smooth back runs on it.', { on: ['timingCover'] });
P('idlerLower', 'Lower idler pulley', 'idler_lower', 'Guides the belt’s back between the pump and the water pump.', { on: ['timingCover'] });
P('idler1', 'Idler pulley at the crankshaft', 'idler_1', 'Gives the belt more grip on the crankshaft pulley and the A/C compressor.', { on: ['timingCover'] });
P('beltTensioner', 'Belt tensioner', 'belt_tensioner tensioner_lock_hole', 'A spring that keeps the belt tight. Oil dripping on it ruins it, so catch the oil when you change the filter.', { on: ['timingCover'], specs: [q('Turn to loosen', 'Counterclockwise'), q('Lock with', '6 mm bar', 1)] });
P('tensionerPulley', 'Tensioner pulley', 'tensioner_pulley', 'Presses on the belt’s back.', { on: ['beltTensioner'] });
P('tensionerBolt', 'Tensioner pulley bolt', 'tensioner_bolt', 'Put the wrench here to turn the tensioner. It has a left-hand thread.', { axis: fwd, holds: ['tensionerPulley'], specs: [q('Thread', 'Left-hand')] });
P('tensionerPin', 'Tensioner lock pin', 'tensioner_pin', 'Goes through the holes in arm and drum and holds the tensioner back.', { spare: true, specs: [q('Size', '6 mm bar or hex key', 1)] });
P('generator', 'Generator', 'generator', 'Charges the battery and feeds everything electric while the engine runs.', { on: ['generatorBracket'] });
P('generatorBracket', 'Generator bracket', 'generator_bracket', 'Holds the generator on the engine.', { on: ['timingCover'] });
P('acCompressor', 'A/C compressor', 'ac_compressor', 'Squeezes the refrigerant. Its lines are under pressure and only a shop can open them.', { on: ['engineBlock'], specs: [q('Mounting bolts and nuts', '15 ft-lb (21 N·m)')] });
P('acHoses', 'A/C hoses', 'ac_hoses', 'Carry the refrigerant. Never open them: they are under pressure.', { ends: ['acCompressor', 'acCondenser'] });

// ---------------- power steering
P('psReservoir', 'Power steering reservoir', 'ps_reservoir ps_marks ps_fluid', 'Holds the steering fluid. Read the level through its wall: one pair of marks for a cold engine, one for a hot one.', { on: ['psReservoirBracket'], specs: [q('Fluid', 'ATF DEXRON II or III'), q('Cold marks', 'After about 5 hours off'), q('Hot marks', 'After about 20 minutes at 50 mph')] });
P('psCap', 'Power steering cap', 'ps_cap', 'Closes the reservoir and lets it breathe.', { axis: [0, 1, 0], on: ['psReservoir'] });
P('psReservoirBracket', 'Reservoir bracket', 'ps_reservoir_bracket', 'Holds the reservoir beside the radiator.', { on: ['fanShroud'] });
P('psPump', 'Power steering pump', 'ps_pump', 'Pumps the fluid to the steering gear at high pressure. It wears out fast if it runs without fluid.', { on: ['psPumpBracket'], specs: [q('Bolts', '15 ft-lb (21 N·m)')] });
P('psPumpPulley', 'Power steering pump pulley', 'ps_pump_pulley', 'Driven by the belt. Fluid on its back means the pump’s shaft seal leaks.', { on: ['psPump'] });
P('psPumpBolts', 'Power steering pump bolts', 'ps_pump_bolts', 'Hold the pump on its bracket.', { axis: fwd, holds: ['psPump'], specs: [q('Quantity', '2'), q('Torque', '15 ft-lb (21 N·m)')] });
P('psPumpBracket', 'Power steering pump bracket', 'ps_pump_bracket', 'Holds the pump on the engine.', { on: ['timingCover'] });
P('psSupplyHose', 'Power steering supply hose', 'ps_supply_hose', 'Fluid runs down from the reservoir to the pump. Its clamp at the pump is a known place for leaks.', { ends: ['psReservoir', 'psPump'] });
P('psSupplyClamps', 'Supply hose clamps', 'ps_supply_clamps', 'Spring clamps at both ends of the supply hose.', { holds: ['psSupplyHose'] });
P('psPressureHose', 'Power steering pressure hose', 'ps_pressure_hose', 'Carries the fluid to the steering gear at high pressure. A tiny hole sprays a fine mist.', { ends: ['psPump', 'steeringGear'], specs: [q('Fitting at the gear', '18 ft-lb (24 N·m)')] });
P('psPressureUnion', 'Pressure hose union bolt', 'ps_pressure_union', 'A hollow bolt that joins the pressure hose to the pump, with a new gasket each time it is opened.', { axis: E(-1, 0, 0), holds: ['psPressureHose'], specs: [q('Torque', '37 ft-lb (50 N·m)'), q('Replace', 'The gasket, every time')] });
P('psReturnHose', 'Power steering return hose', 'ps_return_hose', 'Brings the fluid back from the steering gear to the reservoir at low pressure.', { ends: ['steeringGear', 'psReservoir'] });
P('psReturnClamps', 'Return hose clamps', 'ps_return_clamps', 'Spring clamps on the return hose.', { holds: ['psReturnHose'] });

// ---------------- oil
P('oilPan', 'Oil pan, upper', 'oil_pan', 'The aluminum half of the oil pan. The front axle sits right below its front part.', { on: ['engineBlock'] });
P('oilSump', 'Oil pan, lower', 'oil_sump', 'The steel half, where the oil collects. The drain is at its bottom.', { on: ['oilPan'] });
P('oilDrainPlug', 'Oil drain plug', 'oil_drain_plug', 'The factory plug. Take it out to let the oil run into the pan.', { axis: dn, on: ['oilSump'], spare: 'drain/plug', specs: [q('Torque', '30 ft-lb (40 N·m)'), q('Head', '14 mm')] });
P('oilDrainGasket', 'Oil drain gasket', 'oil_drain_gasket', 'Seals the plug or the valve against the pan.', { number: '90430-12031', on: ['oilSump'], specs: [q('Replace', 'Each time it is opened')] });
P('drainValve', 'Oil drain valve', 'drain_valve', 'A Fumoto valve in the drain plug’s place. Its lever opens it without a wrench.', { axis: dn, on: ['oilSump'], until: 'drain/plug', specs: [q('Torque', '30 ft-lb (41 N·m) on the hex'), q('Fitted', 'October 17, 2026')] });
P('drainValveLever', 'Drain valve lever', 'drain_valve_lever', 'Lift it out of its notch and swing it to open the valve.', { axis: E(0, 0, 1), on: ['drainValve'], until: 'drain/plug' });
P('drainValveClip', 'Lever clip', 'drain_valve_clip', 'Keeps a stick or a rock from opening the valve on the trail.', { on: ['drainValveLever'], until: 'drain/plug' });
P('oilFilterHousing', 'Oil filter housing', 'oil_filter_housing', 'Sends the oil through the filter. It hangs down at the front of the engine.', { on: ['timingCover'] });
P('oilFilterCap', 'Oil filter cap', 'oil_filter_cap', 'Unscrews from below with the filter inside it.', { axis: dn, on: ['oilFilterHousing'], specs: [q('Torque', '18 ft-lb (25 N·m)'), q('Wrench', '64 mm, 14 flutes')] });
P('oilFilter', 'Oil filter', 'oil_filter', 'A paper element with no can of its own. New O-rings come with it.', { number: '04152-YZZA1', on: ['oilFilterCap'], specs: [q('Fits', '2016–2023 Tacoma 3.5 V6')] });
P('oilFilterCapOring', 'Filter cap O-ring', 'oil_filter_cap_oring', 'Seals the cap against the housing. Oil it before you fit it.', { on: ['oilFilterCap'] });
P('oilFilterDrainPlug', 'Filter drain plug', 'oil_filter_drain_plug', 'A small plug that lets the oil out of the cap before you unscrew it.', { axis: dn, on: ['oilFilterCap'], specs: [q('Torque', '10 ft-lb (13 N·m)'), q('Drive', '3/8 in square')] });
P('oilFilterDrainOring', 'Filter drain O-ring', 'oil_filter_drain_oring', 'Seals the small plug. A new one comes with the filter.', { on: ['oilFilterDrainPlug'] });
P('oilFilterPipe', 'Filter drain pipe', 'oil_filter_pipe', 'A plastic pipe that comes with the filter. Pushed into the cap, it opens the valve inside and the oil runs out through it.', { spare: true });
P('oilFilterClip', 'Filter cap clip', 'oil_filter_clip', 'Keeps the cap from working loose. Leave it on.', { on: ['oilFilterHousing'] });
P('oilFillerCap', 'Oil filler cap', 'oil_filler_cap', 'New oil goes in here.', { axis: up, on: ['oilFillerNeck'], specs: [q('Oil', '0W-20 full synthetic')] });
P('oilFillerNeck', 'Oil filler neck', 'oil_filler_neck', 'Leads the new oil into the engine.', { on: ['valveCover'] });
P('dipstick', 'Oil dipstick', 'dipstick', 'Shows the oil level. LOW to FULL is 1.6 quarts.', { on: ['dipstickTube'], specs: [q('LOW to FULL', '1.6 qt (1.5 L)')] });
P('dipstickTube', 'Dipstick tube', 'dipstick_tube', 'Guides the dipstick down into the oil pan.', { ends: ['oilPan'] });

// ---------------- cooling
P('radiator', 'Radiator', 'radiator', 'Cools the coolant with the air from the grille.', { on: ['radiatorSupport'], dense: true });
P('radiatorCap', 'Radiator cap', 'radiator_cap', 'Keeps the system under pressure. Never open it on a hot engine.', { axis: [0, 1, 0], on: ['radiator'] });
P('radiatorDrainCock', 'Radiator drain cock', 'radiator_drain_cock', 'A plastic tap at the bottom of the driver’s side. Turn it by hand only: it cracks easily.', { number: '16417-0C420', axis: [0, 0, -1], on: ['radiator'], specs: [q('Torque', 'No value given. Snug, by hand'), q('Lets out', 'About 0.5 gallon')] });
P('radiatorDrainPipe', 'Drain nipple', 'radiator_drain_pipe', 'Push a hose on here to lead the coolant into the pan.', { on: ['radiator'], specs: [q('Hose', '3/8 in inside')] });
P('radiatorHoseUpper', 'Upper radiator hose', 'radiator_hose_upper', 'Hot coolant leaves the engine here. It gets hot once the thermostat opens.', { ends: ['waterOutlet', 'radiator'] });
P('radiatorHoseUpperClamps', 'Upper hose clamps', 'radiator_hose_upper_clamps', 'Spring clamps at both ends of the upper hose.', { holds: ['radiatorHoseUpper'] });
P('radiatorHoseLower', 'Lower radiator hose', 'radiator_hose_lower', 'Cooled coolant goes back to the engine here.', { ends: ['radiator', 'thermostatHousing'] });
P('radiatorHoseLowerClamps', 'Lower hose clamps', 'radiator_hose_lower_clamps', 'Spring clamps at both ends of the lower hose.', { holds: ['radiatorHoseLower'] });
P('waterOutlet', 'Water outlet', 'water_outlet', 'Collects the hot coolant from both cylinder heads.', { on: ['engineBlock'] });
P('thermostatHousing', 'Thermostat housing', 'thermostat_housing', 'Holds the thermostat, which keeps the coolant in the engine until it is warm.', { on: ['engineBlock'] });
P('radiatorFan', 'Radiator fan', 'radiator_fan', 'Pulls air through the radiator when driving speed isn’t enough.', { on: ['fanClutch'], dense: true });
P('fanClutch', 'Fan clutch', 'fan_clutch', 'Lets the fan slip until the air from the radiator is hot. That is the roar after a cold start.', { on: ['waterPumpPulley'], dense: true });
P('fanShroud', 'Fan shroud', 'fan_shroud', 'Makes the fan pull air through the whole radiator, not only its middle.', { on: ['radiator'], dense: true });
P('coolantReservoir', 'Coolant reservoir', 'coolant_reservoir coolant_level coolant_marks', 'Takes the coolant that swells out of the hot radiator and gives it back as it cools. Read the level cold.', { on: ['fanShroud'], specs: [q('Coolant', 'Toyota Super Long Life, pink, ready mixed'), q('Level', 'Between LOW and FULL, engine cold')] });
P('coolantReservoirCap', 'Coolant reservoir cap', 'coolant_reservoir_cap', 'Flips open for topping up.', { axis: [0, 1, 0], on: ['coolantReservoir'] });
P('coolantReservoirHose', 'Reservoir hose', 'coolant_reservoir_hose', 'Joins the radiator’s neck and the reservoir.', { ends: ['radiator', 'coolantReservoir'] });
P('heaterHoses', 'Heater hoses', 'heater_hoses', 'Take hot coolant to the heater inside the cab and back.', { ends: ['engineBlock', 'firewall'] });
P('acCondenser', 'A/C condenser', 'ac_condenser', 'Cools the refrigerant in front of the radiator.', { on: ['radiatorSupport'], dense: true });
P('radiatorCover', 'Radiator cover', 'radiator_cover', 'Closes the gap over the radiator, so that air can’t slip past it.', { on: ['radiatorSupport'], dense: true });
P('radiatorCoverClips', 'Radiator cover clips', 'radiator_cover_clips', 'Plastic clips. Lift the middle first, then the whole clip.', { holds: ['radiatorCover'], specs: [q('Quantity', '7')] });

// ---------------- air
P('airBoxLid', 'Air cleaner lid', 'air_box_lid', 'Lifts off to reach the engine air filter.', { on: ['airBoxLower'] });
P('airBoxClips', 'Air cleaner clips', 'air_box_clips', 'Metal clips that press the lid down.', { anchor: [-4.32, 9.75, 2.68], holds: ['airBoxLid'], specs: [q('Quantity', '4', 1)] });
P('airBoxLower', 'Air cleaner case', 'air_box_lower', 'Holds the filter and settles the dust before it.', { on: ['innerFender'], specs: [q('Case bolts', '9 ft-lb (12 N·m)')] });
P('airFilter', 'Engine air filter', 'air_filter', 'Keeps dust out of the engine. Change it when it is gray and packed.', { number: '17801-0P100', on: ['airBoxLower'] });
P('airHose', 'Air hose', 'air_hose', 'Leads the clean air to the engine.', { ends: ['airBoxLid', 'airDuct'] });
P('airHoseClamps', 'Air hose clamps', 'air_hose_clamps', 'Screw clamps at both ends of the air hose.', { holds: ['airHose'], specs: [q('Torque', '35 in-lb (4.0 N·m)')] });
P('airDuct', 'Air duct', 'air_duct', 'Chambers in it hush the noise of the intake.', { ends: ['airHose', 'throttleBody'] });
P('airFlowSensor', 'Air flow sensor', 'air_flow_sensor', 'Measures how much air the engine draws. Don’t touch the wire inside it.', { on: ['airBoxLid'] });

// ---------------- battery and fuses
P('battery', 'Battery', 'battery', 'Starts the engine and feeds everything while it is off.', { on: ['batteryTray'], specs: [q('Size', '24F', 1), q('Good', '12.4 V or more, engine off')] });
P('batteryMinus', 'Negative clamp', 'battery_minus', 'Joins the battery to the body. First off, last on.', { axis: [0, 1, 0], on: ['battery'], specs: [q('Torque', '48 in-lb (5.4 N·m)')] });
P('batteryPlus', 'Positive clamp', 'battery_plus', 'Feeds the truck. Keep tools away from it while the negative clamp is on.', { axis: [0, 1, 0], on: ['battery'], specs: [q('Torque', '48 in-lb (5.4 N·m)')] });
P('batteryPlusCover', 'Positive clamp cover', 'battery_plus_cover', 'Keeps a dropped wrench from touching the positive clamp.', { on: ['batteryPlus'] });
P('batteryMinusCable', 'Negative cable', 'battery_minus_cable', 'Runs to the body and the engine.', { ends: ['batteryMinus', 'innerFender'] });
P('batteryPlusCable', 'Positive cable', 'battery_plus_cable', 'Runs to the fuse box and the starter.', { ends: ['batteryPlus', 'fuseBox'] });
P('batteryClamp', 'Battery hold-down', 'battery_clamp', 'Keeps the battery from jumping on rough roads.', { anchor: [5.48, 10.81, 4.75], on: ['battery'] });
P('batteryClampNuts', 'Hold-down nuts', 'battery_clamp_nuts', 'Press the hold-down onto the battery.', { anchor: [4.54, 10.9, 4.7], axis: [0, 1, 0], holds: ['batteryClamp'], specs: [q('Quantity', '2'), q('Torque', '53 in-lb (6.0 N·m)')] });
P('batteryTray', 'Battery tray', 'battery_tray', 'Carries the battery.', { on: ['innerFender'] });
P('fuseBox', 'Fuse and relay box', 'fuse_box', 'Protects the big circuits. The map is under its lid.', { on: ['innerFender'] });
P('fuseBoxLid', 'Fuse box lid', 'fuse_box_lid', 'Unclips at the sides. The fuse map is inside it.', { on: ['fuseBox'] });

// ---------------- brakes in the bay, washer, sheet metal
P('brakeBooster', 'Hydraulic brake booster', 'brake_booster', 'Helps your foot with fluid pressure from an electric pump, not with vacuum from the engine. Master cylinder, pump and valves form one unit on the firewall.', { on: ['firewall'] });
P('brakePump', 'Brake booster pump', 'brake_pump', 'An electric motor with a pump that keeps the accumulator full. You hear it hum for a few seconds after you switch the ignition on.', { on: ['brakeBooster'], specs: [q('Runs', '8 to 14 seconds if the accumulator is empty')] });
P('brakeAccumulator', 'Brake accumulator', 'brake_accumulator', 'Stores brake fluid under high pressure, so that the help is there at once. Never open a brake pipe before the pressure is let off.', { on: ['brakePump'], specs: [q('To let the pressure off', 'Ignition off, press the pedal more than 40 times')] });
P('masterCylinder', 'Brake master cylinder', 'master_cylinder', 'Turns the push of the pedal into brake pressure. The brake pipes start here.', { on: ['brakeBooster'] });
P('brakeReservoir', 'Brake fluid reservoir', 'brake_reservoir brake_fluid brake_marks', 'Holds the brake fluid. The level drops as the pads wear. With the ignition on it sits about 5 mm lower, which is normal.', { on: ['masterCylinder'], specs: [q('Fluid', 'DOT 3'), q('Check the level', 'Ignition off, after pressing the pedal more than 40 times')] });
P('brakeReservoirCap', 'Brake fluid cap', 'brake_reservoir_cap', 'Wipe it before you open it. Dirt ruins the brakes. Never press the pedal while it is off, or fluid sprays out.', { axis: [0, 1, 0], on: ['brakeReservoir'] });
P('absUnit', 'Brake control unit', 'abs_unit', 'Valves and computer for the anti-lock brakes, the stability control and crawl control. They are bolted to the side of the booster.', { on: ['brakeBooster'] });
P('brakePipes', 'Brake pipes', 'brake_pipes', 'Carry the brake pressure from the master cylinder down to the frame and on to the wheels.', { ends: ['masterCylinder', 'framePipes'] });
P('washerTank', 'Washer tank', 'washer_tank', 'Holds the windshield washer fluid.', { on: ['innerFender'] });
P('washerCap', 'Washer cap', 'washer_cap', 'Only washer fluid goes in here.', { axis: [.12, 1, .1], on: ['washerTank'] });
P('innerFender', 'Inner fender', 'inner_fender', 'Sheet metal between the engine bay and the wheel.');
P('firewall', 'Firewall', 'firewall', 'Separates the engine bay from the cab.');
P('firewallMat', 'Firewall mat', 'firewall_mat', 'Keeps heat and noise out of the cab.', { on: ['firewall'] });
P('cowl', 'Cowl panel', 'cowl', 'Leads rain off the windshield and lets fresh air into the cab.', { on: ['firewall'] });
P('radiatorSupport', 'Radiator support', 'radiator_support', 'The frame around the radiator. The hood’s lock sits on it.', { dense: true });
P('hoodLock', 'Hood lock', 'hood_lock', 'Holds the hood down. Pull the lever in the cab, then push the catch under the hood’s edge.', { on: ['radiatorSupport'] });
P('hoodCable', 'Hood release cable', 'hood_cable', 'Runs from the lever in the cab to the hood lock.', { ends: ['hoodLock'] });

// ---------------- frame, covers
P('frame', 'Frame', 'frame', 'The ladder everything is bolted to. Jack stands go under its side rails.');
P('frontCrossmember', 'Front crossmember', 'crossmember_front', 'Carries the steering gear and the front arms. The round boss in its middle is the front jacking point.', { anchor: [0, 3.1, 2.1], on: ['frame'], specs: [q('Jacking point', 'Boss in the middle')] });
P('rearCrossmember', 'Crossmember under the engine', 'crossmember_rear', 'Carries the rear ends of the lower arms and the back of the rear cover.', { on: ['frame'] });
P('transCrossmember', 'Transmission crossmember', 'crossmember_trans', 'Carries the back of the transmission.', { on: ['frame'], specs: [q('Bolts', '42 ft-lb (57 N·m)')] });
P('skidFront', 'Front cover under the engine', 'skid_front', 'Steel plate that keeps rocks off the oil filter and the steering gear. It hangs on two hooks at its front edge.', { on: ['frame'], specs: [q('Toyota calls it', 'No. 1 engine under cover')] });
P('skidFrontBolts', 'Front cover bolts', 'skid_front_bolts', 'Hold the front cover.', { anchor: [2.62, 3.1, 2.26], axis: [0, -1, 0], holds: ['skidFront'], specs: [q('Quantity', '4'), q('Torque', '22 ft-lb (30 N·m)')] });
P('skidRear', 'Rear cover under the engine', 'skid_rear', 'Steel plate under the front differential, part of the Off-Road package. Its notch leaves room for the oil drain.', { on: ['rearCrossmember'], specs: [q('Toyota calls it', 'No. 2 engine under cover')] });
P('skidRearBolts', 'Rear cover bolts', 'skid_rear_bolts', 'Hold the rear cover.', { anchor: [1.62, 2.53, -2.16], axis: [0, -1, 0], holds: ['skidRear'], specs: [q('Quantity', '4'), q('Torque', '22 ft-lb (30 N·m)')] });
P('apronSeal', 'Fender apron seal', 'apron_seal', 'A rubber sheet that keeps mud off the engine. Behind it you reach the side of the engine through the wheel well.', { on: ['frame'], specs: [q('Clips', '5')] });

// ---------------- steering
P('steeringGear', 'Steering gear', 'steering_gear', 'Turns the wheels. A piston inside it is pushed by the steering fluid. Its inner seals are a common leak on this truck.', { on: ['frontCrossmember'], specs: [q('Bolts', '70 ft-lb (95 N·m)')] });
P('steeringGearBolts', 'Steering gear bolts', 'steering_gear_bolts', 'Hold the steering gear on the crossmember.', { axis: [0, 1, 0], holds: ['steeringGear'], specs: [q('Quantity', '2'), q('Torque', '70 ft-lb (95 N·m)')] });
P('rackBoot', 'Steering gear boot', 'rack_boot', 'Keeps dirt off the rack. Fluid inside it means that the seals of the steering gear leak.', { on: ['steeringGear'], specs: [q('Driver’s side', '45535-04070'), q('Passenger’s side', '45535-04060')] });
P('rackBootClamp', 'Boot clamps', 'rack_boot_clamp', 'Hold the boot at both ends.', { holds: ['rackBoot'] });
P('steeringGearPipes', 'Steering gear pipes', 'steering_gear_pipes', 'Lead the fluid from the valve to either side of the piston.', { on: ['steeringGear'], specs: [q('Fittings', '18 ft-lb (24 N·m)', 1)] });
P('tieRod', 'Tie rod', 'tie_rod', 'Joins the steering gear to the wheel. Its length sets the toe.', { ends: ['steeringGear', 'knuckle'] });
P('tieRodNut', 'Tie rod end nut', 'tie_rod_nut', 'Holds the tie rod end in the knuckle, with a cotter pin.', { axis: [0, -1, 0], holds: ['tieRod'], specs: [q('Torque', '67 ft-lb (91 N·m)')] });
P('steeringShaft', 'Steering shaft', 'steering_shaft', 'Runs from the steering column to the steering gear.', { ends: ['steeringGear'] });

// ---------------- front suspension and brakes
P('lowerArm', 'Lower control arm', 'lower_arm', 'Carries the truck’s weight from the wheel to the spring.', { on: ['frontCrossmember', 'rearCrossmember'] });
P('lowerArmBolts', 'Lower arm cam bolts', 'lower_arm_bolts', 'Their cams set the wheel alignment. Don’t turn them unless the truck gets aligned afterwards.', { holds: ['lowerArm'] });
P('lowerBallJoint', 'Lower ball joint', 'lower_ball_joint', 'Lets the wheel steer and swing up and down.', { on: ['lowerArm'], ends: ['knuckle'] });
P('upperArm', 'Upper control arm', 'upper_arm', 'Guides the top of the wheel.', { on: ['frame'], ends: ['knuckle'] });
P('knuckle', 'Steering knuckle', 'knuckle', 'Carries the wheel bearing and the brake.');
P('hub', 'Front hub', 'hub', 'The wheel and the brake disc bolt to it.', { on: ['knuckle'] });
P('coilover', 'Coil spring and shock absorber', 'coilover', 'Holds the front up and calms its bouncing. The spring is packed tight: never take it apart without a spring compressor.', { on: ['frame', 'lowerArm'] });
P('coiloverBolt', 'Shock absorber lower bolt', 'coilover_bolt', 'Holds the shock absorber on the lower arm.', { axis: [0, 0, 1], holds: ['coilover'] });
P('stabilizerBar', 'Stabilizer bar', 'stabilizer_bar', 'Keeps the truck from leaning in turns.', { on: ['frame'] });
P('stabilizerLink', 'Stabilizer link', 'stabilizer_link', 'Joins the stabilizer bar to the arm. A worn one clunks.', { ends: ['stabilizerBar', 'lowerArm'] });
P('frontRotor', 'Front brake disc', 'front_rotor', 'The pads grip it to stop the wheel. Air flows through the gap between its two faces and cools it.', { anchor: [7.21, 4.76, 0.95], number: '43512-04052', on: ['hub'], specs: [q('New', '28.0 mm thick'), q('Worn out at', '26.0 mm thick'), q('Runout', '0.05 mm at most')] });
P('frontDustShield', 'Brake dust shield', 'front_dust_shield', 'Keeps stones and mud off the disc.', { on: ['knuckle'] });
P('frontCaliper', 'Front brake caliper', 'front_caliper', 'Four pistons in it press the pads onto the disc, two from each side.', { on: ['knuckle'] });
P('frontCaliperBolts', 'Front caliper bolts', 'front_caliper_bolts', 'Hold the caliper on the knuckle. Their heads point to the middle of the truck.', { anchor: [6.36, 4.56, -0.87], axis: [-1, 0, 0], holds: ['frontCaliper'], specs: [q('Quantity', '2 per side'), q('Head', '17 mm'), q('Torque', '91 ft-lb (123 N·m)')] });
P('frontCaliperJoinBolts', 'Bolts that join the caliper', 'front_caliper_join_bolts', 'Hold the two halves of the caliper together. Leave them alone, or the caliper leaks.', { on: ['frontCaliper'] });
P('frontBleeder', 'Front bleeder screw', 'front_bleeder', 'Lets air and old fluid out of the caliper.', { on: ['frontCaliper'], specs: [q('Wrench', '10 mm'), q('Torque', '8 ft-lb (11 N·m)')] });
P('frontPads', 'Front brake pads', 'front_pads', 'Rub on the disc. They can be seen through the opening in the caliper. The inner one has a small tab that squeals on the disc when it is worn.', { number: '04465-04090', on: ['frontCaliper'], specs: [q('New', '11.5 mm of lining'), q('Worn out at', '1.0 mm of lining'), q('One box', 'Four pads with shims, for both front wheels')] });
P('frontPadShims', 'Pad shims', 'front_pad_shims', 'Thin plates between pad and pistons that keep the brake from squealing.', { number: '04945-0C030', on: ['frontPads'], specs: [q('Quantity', '2 behind each pad')] });
P('frontPadPins', 'Pad pins', 'front_pad_pins', 'Go through the caliper and both pads, so that the pads can’t slide out.', { anchor: [7.69, 4.29, -1.64], number: '90240-06158', holds: ['frontPads'], specs: [q('Quantity', '2 per side')] });
P('frontPadClip', 'Pin clip', 'front_pad_clip', 'One long wire that locks both pins, on the inner side of the caliper. Some trucks have a small clip on each pin instead.', { holds: ['frontPadPins'], specs: [q('Fitting kit', '04947-0C010')] });
P('frontPadSpring', 'Anti-rattle spring', 'front_pad_spring', 'Keeps the pads quiet. It sits around the lower pin with one leg on each pad.', { number: '47748-0C010', on: ['frontPadPins'], holds: ['frontPads'] });
P('frontBrakeHose', 'Front brake hose', 'front_brake_hose', 'Bends with the steering. Look for cracks and wet spots.', { ends: ['frame', 'frontBrakePipe'] });
P('frontBrakeHoseBracket', 'Brake hose bracket', 'front_brake_hose_bracket', 'Holds the end of the hose on the knuckle, where the steel pipe begins.', { on: ['knuckle'], holds: ['frontBrakeHose'] });
P('frontBrakeHoseBolt', 'Brake hose bracket bolt', 'front_brake_hose_bolt', 'Undo it before you hang the caliper up, so that the steel pipe doesn’t bend.', { axis: [0, 0, -1], holds: ['frontBrakeHoseBracket'], specs: [q('Head', '12 mm')] });
P('frontBrakePipe', 'Front brake pipe', 'front_brake_pipe', 'A short steel pipe from the hose to the caliper. It must not bend.', { ends: ['frontBrakeHose', 'frontCaliper'], specs: [q('Fittings', '11 ft-lb (15 N·m), 10 mm')] });

// ---------------- front axle
P('frontDiff', 'Front differential', 'front_diff', 'Splits the drive between the front wheels. It has its own oil, reached from the driver’s side.', { on: ['frontCrossmember'], specs: [q('Oil', '75W-85 GL-5, 1.6 qt (1.5 L)'), q('Level', 'Up to 5 mm below the fill hole')] });
P('frontDiffTube', 'Front axle tube', 'front_diff_tube', 'Leads the drive to the passenger’s side.', { on: ['frontDiff'] });
P('frontAxleActuator', 'Front axle motor', 'front_axle_actuator', 'Joins the front axle when you switch to 4WD.', { on: ['frontDiffTube'] });
P('frontDiffFill', 'Front differential fill plug', 'front_diff_fill', 'Oil goes in here, and it sets the level. Always open it before the drain plug.', { axis: [.86, .22, -.46], on: ['frontDiff'], specs: [q('Torque', '29 ft-lb (39 N·m)'), q('Drive', '10 mm hex')] });
P('frontDiffFillGasket', 'Fill plug gasket', 'front_diff_fill_gasket', 'Crushes a little to seal. Use a new one each time.', { number: '12157-10010', on: ['frontDiff'] });
P('frontDiffDrain', 'Front differential drain plug', 'front_diff_drain', 'Has a magnet that catches metal dust. Its hex hole strips easily, so seat the bit fully.', { axis: [.9, -.42, -.12], on: ['frontDiff'], specs: [q('Torque', '48 ft-lb (65 N·m)'), q('Drive', '10 mm hex'), q('Tougher plug, 14 mm head', '90341-24016')] });
P('frontDiffDrainGasket', 'Drain plug gasket', 'front_diff_drain_gasket', 'Seals the drain plug. Use a new one each time.', { number: '90430-24003', on: ['frontDiff'], specs: [q('Part number', 'Confirm by VIN', 1)] });
P('frontDiffFlange', 'Front differential flange', 'front_diff_flange', 'The front driveshaft bolts to it.', { on: ['frontDiff'] });
P('frontDiffMounts', 'Front differential mounts', 'front_diff_mounts', 'Rubber mounts that hold the differential on the crossmember.', { on: ['frontCrossmember'], ends: ['frontDiff'] });
P('frontDiffBreather', 'Front differential breather', 'front_diff_breather', 'Lets the housing breathe through a hose that ends high up, so that no water gets in at a crossing.', { on: ['frontDiff'] });
P('cvShaft', 'Front axle shaft', 'cv_shaft', 'Drives the front wheel. Torn boots fling grease around the wheel well.', { ends: ['frontDiff', 'hub'] });
P('frontDriveshaft', 'Front driveshaft', 'front_driveshaft', 'Runs from the transfer case to the front differential, with a U-joint at each end.', { ends: ['transferCase', 'frontDiff'] });
P('frontDriveshaftNuts', 'Front driveshaft nuts', 'front_driveshaft_nuts', 'Hold the driveshaft’s flanges. Mark the flanges before you take them apart.', { holds: ['frontDriveshaft'], specs: [q('Quantity', '4 at each end'), q('Torque', '65 ft-lb (88 N·m)')] });
P('zerkFront', 'Grease fitting at the differential', 'zerk_front', 'Takes the grease gun. The easy one of the two.', { on: ['frontDriveshaft'], specs: [q('Grease', 'NLGI No. 2 chassis grease')] });
P('zerkRear', 'Grease fitting at the transfer case', 'zerk_rear', 'Takes the grease gun. There is little room here, so use a flexible hose.', { on: ['frontDriveshaft'], specs: [q('Grease', 'NLGI No. 2 chassis grease')] });

// ---------------- transmission, transfer case
P('transCase', 'Transmission', 'trans_case', 'The 6-speed automatic, Toyota’s AC60F.', { on: ['engineBlock'], specs: [q('Fluid', 'Toyota ATF WS only'), q('Total', '10.6 qt, 10.8 with the towing package')] });
P('transPan', 'Transmission pan', 'trans_pan', 'Holds the fluid. Two plugs are in it: one drains it, one sets the level.', { on: ['transCase'] });
P('transDrain', 'Transmission drain plug', 'trans_drain', 'The plug with the hex head. It empties the pan.', { axis: dn, on: ['transPan'], specs: [q('Torque', '15 ft-lb (20 N·m)'), q('Head', '14 mm')] });
P('transDrainGasket', 'Drain plug gasket', 'trans_drain_gasket', 'Use a new one each time.', { number: '35178-30010', on: ['transPan'] });
P('transOverflow', 'Transmission overflow plug', 'trans_overflow', 'The plug with the small hex hole. A pipe behind it lets out what is too much, so it sets the level.', { axis: dn, on: ['transPan'], specs: [q('Torque', '15 ft-lb (20 N·m)'), q('Drive', '5 mm hex')] });
P('transOverflowGasket', 'Overflow plug gasket', 'trans_overflow_gasket', 'Use a new one each time.', { number: '35178-30010', on: ['transPan'] });
P('transRefill', 'Transmission refill plug', 'trans_refill', 'Marked WS. New fluid is pumped in here, on the passenger’s side at the back.', { axis: E(-1, 0, 0), on: ['transCase'], specs: [q('Torque', '29 ft-lb (39 N·m)'), q('Head', '24 mm')] });
P('transRefillOring', 'Refill plug O-ring', 'trans_refill_gasket', 'Use a new one each time.', { number: '90301-15004', on: ['transCase'] });
P('transMount', 'Transmission mount', 'trans_mount', 'Rubber block between the transmission and its crossmember.', { on: ['transCrossmember'], ends: ['transCase'] });
P('transCoolerPipes', 'Transmission cooler pipes', 'trans_cooler_pipes', 'Take the fluid to the cooler at the front and back.', { ends: ['transCase'] });
P('transShiftLever', 'Shift lever on the transmission', 'trans_shift_lever', 'A cable from the shifter in the cab moves it.', { on: ['transCase'] });
P('transferCase', 'Transfer case', 'transfer_case', 'Sends the drive to the rear, and in 4WD to the front too.', { on: ['transCase'], specs: [q('Oil', 'Toyota transfer gear oil LF 75W, 1.1 qt (1.0 L)'), q('Level', 'Up to 5 mm below the fill hole')] });
P('transferFill', 'Transfer case fill plug', 'transfer_fill', 'The upper plug on the back. Always open it before the drain plug.', { axis: aft, on: ['transferCase'], specs: [q('Torque', '27 ft-lb (37 N·m)'), q('Head', '24 mm')] });
P('transferFillGasket', 'Fill plug gasket', 'transfer_fill_gasket', 'Use a new one each time.', { number: '90430-A0003', on: ['transferCase'], specs: [q('Part number', 'Confirm by VIN', 1)] });
P('transferDrain', 'Transfer case drain plug', 'transfer_drain', 'The lower plug, on the driver’s side of the back.', { axis: aft, on: ['transferCase'], specs: [q('Torque', '27 ft-lb (37 N·m)'), q('Head', '24 mm')] });
P('transferDrainGasket', 'Drain plug gasket', 'transfer_drain_gasket', 'Use a new one each time.', { number: '90430-A0003', on: ['transferCase'], specs: [q('Part number', 'Confirm by VIN', 1)] });
P('transferActuator', 'Transfer case motor', 'transfer_actuator', 'Changes between 2WD, 4WD high and 4WD low.', { on: ['transferCase'] });
P('transferFlangeFront', 'Front output flange', 'transfer_flange_front', 'Drives the front driveshaft.', { on: ['transferCase'] });
P('transferFlangeRear', 'Rear output flange', 'transfer_flange_rear', 'Drives the rear driveshaft.', { on: ['transferCase'] });
P('transferProtector', 'Transfer case protector', 'transfer_protector', 'A steel strap that takes the hits from rocks.', { anchor: [.7, 3.18, -11.28], on: ['transferCase'] });
P('transferProtectorBolts', 'Protector bolts', 'transfer_protector_bolts', 'Hold the protector on the transfer case.', { holds: ['transferProtector'], specs: [q('Quantity', '4'), q('Torque', '13 ft-lb (18 N·m)')] });
P('transferBreather', 'Transfer case breather', 'transfer_breather', 'Lets the case breathe above the water line.', { on: ['transferCase'] });

// ---------------- rear driveline
P('rearDriveshaft', 'Rear driveshaft, front half', 'rear_driveshaft', 'Runs from the transfer case to the center bearing. Its joints are sealed: there is nothing to grease.', { ends: ['transferCase', 'centerBearing'] });
P('centerBearing', 'Center bearing', 'center_bearing', 'Carries the middle of the two-piece driveshaft in a rubber ring.', { on: ['frame'], specs: [q('Bolts', '27 ft-lb (36 N·m)')] });
P('rearDriveshaftRear', 'Rear driveshaft, rear half', 'rear_driveshaft_rear', 'Runs from the center bearing to the rear axle. A sliding joint under the boot takes up the axle’s movement.', { ends: ['centerBearing', 'rearDiffCarrier'] });
P('rearDriveshaftNuts', 'Rear driveshaft nuts', 'rear_driveshaft_nuts', 'Hold the driveshaft’s flanges.', { holds: ['rearDriveshaft', 'rearDriveshaftRear'], specs: [q('Quantity', '4 at each end'), q('Torque', '65 ft-lb (88 N·m)')] });
P('rearAxle', 'Rear axle', 'rear_axle', 'Carries the rear of the truck and holds the differential and its oil.', { on: ['leafSpring'], specs: [q('Oil', '75W-85 GL-5'), q('Amount', 'About 4.2 qt (4.0 L), long bed with locker'), q('Level', 'Up to 5 mm below the fill hole')] });
P('rearDiffCarrier', 'Rear differential', 'rear_diff_carrier', 'Splits the drive between the rear wheels. The round housing around it is the rear jacking point.', { on: ['rearAxle'], specs: [q('Type', 'BD22AN with electric locker')] });
P('rearDiffFlange', 'Rear differential flange', 'rear_diff_flange', 'The rear driveshaft bolts to it.', { on: ['rearDiffCarrier'] });
P('rearLockerWiring', 'Rear locker wiring', 'rear_locker_wiring', 'The locker itself sits inside the differential. From outside you see only the plug of its coil and the switch for the light in the dash.', { on: ['rearDiffCarrier'] });
P('rearDiffFill', 'Rear differential fill plug', 'rear_diff_fill', 'The plug on the back. Oil goes in here, and it sets the level. Always open it first.', { axis: [-.158, 0, -.987], on: ['rearAxle'], specs: [q('Torque', '36 ft-lb (49 N·m)'), q('Head', '24 mm')] });
P('rearDiffFillGasket', 'Fill plug gasket', 'rear_diff_fill_gasket', 'Use a new one each time.', { number: '12157-10010', on: ['rearAxle'] });
P('rearDiffDrain', 'Rear differential drain plug', 'rear_diff_drain', 'The plug at the bottom, toward the passenger’s side.', { axis: [-.157, -.98, -.118], on: ['rearAxle'], specs: [q('Torque', '36 ft-lb (49 N·m)'), q('Head', '24 mm')] });
P('rearDiffDrainGasket', 'Drain plug gasket', 'rear_diff_drain_gasket', 'Use a new one each time.', { number: '12157-10010', on: ['rearAxle'] });
P('rearAxleBreather', 'Rear axle breather', 'rear_axle_breather', 'Lets the axle breathe. A clogged one pushes oil past the seals.', { on: ['rearAxle'] });
P('rearBrakePipes', 'Rear brake pipes', 'rear_brake_pipes', 'Run along the axle to the wheel cylinders. Keep the jack off them.', { on: ['rearAxle'] });
P('rearBleeder', 'Rear bleeder screw', 'rear_bleeder', 'Lets air and old fluid out of the wheel cylinder.', { on: ['rearBackingPlate'], specs: [q('Torque', '8 ft-lb (11 N·m)')] });
P('rearDrum', 'Rear brake drum', 'rear_drum', 'The shoes inside press outward on it to stop the wheel. Two threaded holes take bolts that push it off.', { anchor: [7.45, 3.65, -36.68], number: '42431-04061', on: ['rearHub'], specs: [q('New', '254 mm inside'), q('Worn out at', '256 mm inside')] });
P('rearHub', 'Rear hub', 'rear_axle_flange', 'The outer end of the axle shaft. Drum and wheel sit on its six studs.', { on: ['rearAxle'] });
P('rearBackingPlate', 'Rear brake plate', 'rear_backing_plate', 'Carries the brake shoes and keeps dirt out of the drum. The shoes slide on six raised spots on it.', { anchor: [6.81, 3.76, -36.72], on: ['rearAxle'] });
P('rearHolePlugs', 'Hole plugs', 'rear_hole_plugs', 'Two rubber plugs in the brake plate. Through the round hole you see the lining, through the oval one you reach the star wheel.', { anchor: [6.76, 4.43, -35.66], on: ['rearBackingPlate'] });
P('parkingBrakeCables', 'Parking brake cables', 'parking_brake_cables', 'Run from the lever in the cab along the frame to both rear drums. If one is seized, its brake drags.', { ends: ['parkingBrakeLever', 'shoeCable'] });

// ---------------- in the drums. The names say front and rear shoe: every drum has both
P('shoeFront', 'Drum brake: front shoe', 'rear_shoe_front rear_lining_front', 'The wheel cylinder pushes it against the drum. Driving forward, the drum drags it along and presses it on harder, so it does most of the work.', { anchor: [7.14, 3.6, -34.74], number: '04495-04010', on: ['rearBackingPlate'], specs: [q('New', '5.0 mm of lining'), q('Worn out at', '1.0 mm of lining'), q('One box', 'Four shoes, for both rear wheels')] });
P('shoeRear', 'Drum brake: rear shoe', 'rear_shoe_rear rear_lining_rear', 'Works hardest when you back up. The two levers of the parking brake sit on it.', { anchor: [7.14, 3.65, -36.9], number: '04495-04010', on: ['rearBackingPlate'], specs: [q('New', '5.0 mm of lining'), q('Worn out at', '1.0 mm of lining')] });
P('wheelCylinder', 'Wheel cylinder', 'rear_wheel_cylinder rear_cylinder_boots', 'Brake pressure pushes its two pistons apart, and they push the shoes against the drum. If a rubber boot is wet inside, it leaks.', { number: '47550-04030', on: ['rearBackingPlate'], specs: [q('Bolts', '84 in-lb (9.5 N·m)')] });
P('shoeAnchor', 'Shoe anchor', 'rear_brake_anchor', 'A steel block at the bottom of the brake plate. The lower ends of both shoes push against it.', { on: ['rearBackingPlate'] });
P('holdDownFront', 'Hold-down spring, front shoe', 'rear_hold_down_front', 'A pin, a spring and a cup that hold the shoe on the plate. The cup comes off after a quarter turn.', { holds: ['shoeFront'] });
P('holdDownRear', 'Hold-down spring, rear shoe', 'rear_hold_down_rear', 'A pin, a spring and a cup that hold the shoe on the plate. The cup comes off after a quarter turn.', { holds: ['shoeRear'] });
P('shoeReturnSpring', 'Shoe return spring', 'rear_return_spring', 'The thick spring around the strut. It pulls both shoes back from the drum.', { ends: ['shoeFront', 'shoeRear'] });
P('shoeThinSpring', 'Lower return spring', 'rear_thin_spring', 'The long thin spring above the anchor.', { ends: ['shoeFront', 'shoeRear'] });
P('shoeTensionSpring', 'Tension spring', 'rear_tension_spring', 'Pulls the lower ends of both shoes against the anchor.', { ends: ['shoeFront', 'shoeRear'] });
P('shoeStrut', 'Strut', 'rear_strut_front rear_strut_rear', 'Sets how far apart the shoes rest. Two sleeves with the star wheel between them.', { ends: ['shoeFront', 'shoeRear'] });
P('starWheel', 'Star wheel', 'rear_adjuster', 'The bolt in the middle of the strut. Turning it makes the strut longer or shorter, and that sets the gap between shoes and drum.', { on: ['shoeStrut'], specs: [q('Thread', 'Left-hand on the driver’s side, right-hand on the other', 1), q('Setting', '15 notches back from where the drum locks')] });
P('adjustLever', 'Automatic adjuster lever', 'rear_adjust_lever', 'Turns the star wheel by a tooth when the linings have worn enough, so that the pedal stays high.', { on: ['shoeFront'] });
P('adjustSpring', 'Adjuster lever spring', 'rear_adjust_spring', 'Pulls the adjuster lever down on the star wheel.', { ends: ['adjustLever', 'shoeFront'] });
P('shoeLever', 'Parking brake lever on the shoe', 'rear_parking_lever', 'The cable pulls its lower end forward. Near the top it pushes the strut, and that spreads the shoes.', { on: ['shoeRear'] });
P('reactionLever', 'Reaction lever', 'rear_reaction_lever', 'Turns the counterforce of the parking brake lever into a push on the lower strut, so that the front shoe is pressed on evenly.', { on: ['shoeRear'] });
P('cWashers', 'C-washers', 'rear_c_washers', 'Lock the two levers on their pins. They are bent when they go on, so take new ones each time.', { anchor: [7.23, 4.69, -36.34], holds: ['shoeLever', 'reactionLever'], specs: [q('Quantity', '2 per side')] });
P('strutLower', 'Lower strut', 'rear_strut_lower', 'Passes the push of the reaction lever on to the lower end of the front shoe.', { anchor: [7.21, 3.16, -35.7], ends: ['reactionLever', 'shoeFront'] });
P('shoeCable', 'Parking brake cable in the drum', 'rear_parking_cable', 'Hooks into the lower end of the lever on the shoe. The spring around it pushes the lever back.', { anchor: [6.85, 3.34, -35.05], ends: ['shoeLever', 'rearBackingPlate'] });
P('drumGasket', 'Drum gasket', 'rear_drum_gasket', 'A thin gasket between hub and drum. Use a new one each time.', { anchor: [7.43, 4.5, -35.45], number: '42444-35050', on: ['rearHub'] });
P('axleBearingCase', 'Axle bearing case', 'rear_axle_retainer', 'Holds the bearing of the axle shaft. A seal in it keeps the gear oil out of the brake.', { anchor: [7.01, 3.42, -35.42], on: ['rearAxle'] });

P('leafSpring', 'Leaf spring', 'leaf_spring', 'Carries the rear of the truck and holds the axle in place.', { on: ['leafSpringMounts'] });
P('leafSpringMounts', 'Leaf spring mounts', 'leaf_spring_mounts', 'Hold the spring on the frame. The rear one swings as the spring gets longer.', { on: ['frame'] });
P('axleUBolts', 'Axle U-bolts', 'axle_u_bolts', 'Clamp the axle to the spring.', { holds: ['rearAxle'], specs: [q('Torque', '52 ft-lb (70 N·m)'), q('Nuts', '19 mm')] });
P('rearShock', 'Rear shock absorber', 'rear_shock', 'Calms the bouncing of the rear axle.', { ends: ['rearAxle', 'frame'] });

// ---------------- exhaust, tank, spare
P('exhaustFront', 'Exhaust pipe', 'exhaust_front', 'Brings the exhaust of both banks together and back along the passenger’s side.', { ends: ['exhaustManifold', 'muffler'] });
P('muffler', 'Muffler', 'muffler', 'Quiets the exhaust.', { on: ['frame'] });
P('tailpipe', 'Tailpipe', 'tailpipe', 'Lets the exhaust out behind the rear wheel.', { ends: ['muffler'] });
P('heatShield', 'Floor heat shield', 'heat_shield', 'Keeps the exhaust’s heat off the floor.');
P('fuelTank', 'Fuel tank', 'fuel_tank', 'Holds the gas, along the driver’s side of the frame.', { on: ['frame'], specs: [q('Size', '21.1 gallons')] });
P('fuelFillerPipe', 'Fuel filler pipe', 'fuel_filler_pipe', 'Runs from the fuel door to the tank.', { ends: ['fuelTank'] });
P('spareCarrier', 'Spare tire winch', 'spare_carrier', 'Holds the spare on a cable. The jack handle turns it through a hole above the rear bumper.', { on: ['frame'], specs: [q('Lower the spare', 'Counterclockwise'), q('Winch bolts', '28 ft-lb (37 N·m)')] });
P('framePipes', 'Pipes along the frame', 'frame_pipes', 'Brake and fuel pipes. Keep jacks and stands off them.', { on: ['frame'] });

// ---------------- wheels
P('wheelFront', 'Front wheel', 'wheel_front', 'A 16-inch alloy wheel.', { on: ['hub'], specs: [q('Tire', '265/70R16'), q('Pressure', '30 psi, cold')] });
P('wheelRear', 'Rear wheel', 'wheel_rear', 'A 16-inch alloy wheel.', { on: ['rearDrum'], specs: [q('Tire', '265/70R16'), q('Pressure', '30 psi, cold')] });
const lug = [q('Quantity', '6 per wheel'), q('Torque', '83 ft-lb (113 N·m)'), q('Socket', '21 mm')];
P('lugsFront', 'Front lug nuts', 'lugs_front', 'Hold the wheel. Tighten them in a star pattern, in two or three rounds.', { anchor: [8.67, 3.19, -0.1], axis: [1, 0, 0], holds: ['wheelFront'], specs: lug });
P('lugsRear', 'Rear lug nuts', 'lugs_rear', 'Hold the wheel. Tighten them in a star pattern, in two or three rounds.', { anchor: [8.7, 3.14, -35.51], axis: [1, 0, 0], holds: ['wheelRear'], specs: lug });
P('spareWheel', 'Spare wheel', 'spare_wheel', 'A full-size spare on a steel rim, under the bed.', { on: ['spareCarrier'], specs: [q('Pressure', '30 psi, cold')] });

// ---------------- body
P('hood', 'Hood', 'hood', 'Opens over the engine bay.', { on: ['hoodHinge'], specs: [q('Hinge bolts', '10 ft-lb (13 N·m)')] });
P('hoodInsulation', 'Hood insulation', 'hood_insulation', 'Keeps engine heat and noise off the hood.', { on: ['hood'] });
P('hoodHinge', 'Hood hinge', 'hood_hinge', 'Joins the hood to the body.', { on: ['innerFender'] });
P('hoodProp', 'Hood prop', 'hood_prop', 'The rod that holds the hood open. Put its end in the slot of the hood.', { on: ['radiatorSupport'] });
P('fender', 'Front fender', 'fender', 'The painted panel over the front wheel.', { on: ['innerFender'] });
P('overFenderFront', 'Front fender flare', 'over_fender_front', 'Plastic flare that catches stones.', { on: ['fender'] });
P('overFenderRear', 'Rear fender flare', 'over_fender_rear', 'Plastic flare that catches stones.', { on: ['bedSide'] });
P('fenderLinerFront', 'Front fender liner', 'fender_liner_front', 'Keeps mud and water out of the engine bay.', { on: ['fender'] });
P('fenderLinerRear', 'Rear fender liner', 'fender_liner_rear', 'Protects the bed from stones.', { on: ['bedSide'] });
P('mudGuardFront', 'Front mud guard', 'mud_guard_front', 'Stops what the front tire throws up.', { on: ['fender'] });
P('mudGuardRear', 'Rear mud guard', 'mud_guard_rear', 'Stops what the rear tire throws up.', { on: ['bedSide'] });
P('frontBumper', 'Front bumper cover', 'front_bumper', 'Painted plastic over the steel bumper beam.');
P('lowerGrille', 'Lower grille', 'lower_grille', 'Lets air through to the radiator.', { on: ['frontBumper'] });
P('airDam', 'Air dam', 'air_dam', 'Leads the air around the underside. Scrapes first on a steep ramp.', { on: ['frontBumper'] });
P('grille', 'Grille', 'grille', 'Lets air in to the radiator.', { on: ['grilleFrame'] });
P('grilleFrame', 'Grille frame', 'grille_frame', 'The frame around the grille.', { on: ['frontBumper'] });
P('headlight', 'Headlight', 'headlight', 'Low and high beam, daytime light and turn signal.', { on: ['radiatorSupport'] });
P('fogLamp', 'Fog lamp', 'fog_lamp', 'Lights the road’s edges low down.', { on: ['frontBumper'] });
P('windshield', 'Windshield', 'windshield windshield_band', 'Glued in, and part of what keeps the cab stiff.');
P('wipers', 'Wipers', 'wipers', 'Lift them off the glass to change the blades.', { on: ['cowl'] });
P('roof', 'Roof', 'roof', 'The top of the cab.');
P('roofStrip', 'Roof strip', 'roof_strip', 'Covers the seam between the roof and the side.', { on: ['roof'] });
P('antenna', 'Roof antenna', 'antenna', 'Receives satellite radio and GPS.', { on: ['roof'] });
P('cabSide', 'Cab side', 'cab_side', 'Pillars and roof rail around the doors.');
P('cabBack', 'Cab rear wall', 'cab_back', 'Closes the cab in front of the bed.');
P('rearWindow', 'Rear window', 'rear_window', 'Its middle part slides.', { on: ['cabBack'] });
P('highBrakeLamp', 'High brake lamp', 'high_brake_lamp', 'The third brake light, and a lamp for the bed.', { on: ['cabBack'] });
P('doorFront', 'Front door', 'door_front door_front_belt', 'The pressure label for the tires is on its frame, on the driver’s side.', { on: ['cabSide'] });
P('doorRear', 'Rear door', 'door_rear door_rear_belt', 'The rear door of the Double Cab.', { on: ['cabSide'] });
P('doorFrontHandle', 'Front door handle', 'door_front_handle', 'Opens the front door.', { on: ['doorFront'] });
P('doorRearHandle', 'Rear door handle', 'door_rear_handle', 'Opens the rear door.', { on: ['doorRear'] });
P('doorFrontTrim', 'Front door panel', 'door_front_trim door_front_inner_belt', 'Covers the window and lock parts inside the door.', { on: ['doorFront'], area: 'cabin' });
P('doorRearTrim', 'Rear door panel', 'door_rear_trim door_rear_inner_belt', 'Covers the window and lock parts inside the door.', { on: ['doorRear'], area: 'cabin' });
P('windowFront', 'Front door window', 'window_front', 'Slides down into the door.', { on: ['doorFront'] });
P('windowRear', 'Rear door window', 'window_rear', 'Slides down into the door.', { on: ['doorRear'] });
P('mirror', 'Door mirror', 'mirror', 'Folds back if something hits it.', { on: ['doorFront'] });
P('sill', 'Side sill', 'sill', 'Painted panel under the doors. It is thin: never jack or set a stand here.');
P('bedSide', 'Bed side', 'bed_side', 'Outer panel of the 6-foot bed.');
P('bedRail', 'Bed rail cap', 'bed_rail', 'Protects the top edge of the bed.', { on: ['bedSide'] });
P('bed', 'Bed', 'bed_floor bed_wall bed_front bed_well', 'Composite bed, 6 feet long. It has tie-down rails on three sides.', { on: ['frame'] });
P('fuelDoor', 'Fuel door', 'fuel_door', 'Regular unleaded, 87 octane.', { on: ['bedSide'] });
P('tailgate', 'Tailgate', 'tailgate', 'Swings down. It lifts off when half open.', { on: ['bed'] });
P('tailgateHandle', 'Tailgate handle and camera', 'tailgate_handle', 'Opens the tailgate. The backup camera sits in it.', { on: ['tailgate'] });
P('tailLamp', 'Tail lamp', 'tail_lamp', 'Tail, brake, turn and backup light.', { on: ['bedSide'] });
P('rearBumper', 'Rear bumper', 'rear_bumper', 'Steel bumper with a step on top.', { on: ['frame'] });
P('licensePlate', 'License plate', 'license_plate', 'Your plate.', { on: ['rearBumper'] });
P('towHitch', 'Hitch receiver', 'tow_hitch', 'Takes a tow bar. Trucks with the towing package have an oil cooler and need 0.1 quart more engine oil.', { on: ['frame'], specs: [q('On your truck', 'Not confirmed', 1)] });

// ---------------- inside
P('dashboard', 'Dashboard', 'dashboard', 'Holds the instruments, vents, radio and glove box.');
P('instruments', 'Instruments', 'instruments instrument_needles gear_display', 'Speed, engine speed and the display between them. The D in the display is the light to watch when you set the transmission fluid level.', { on: ['dashboard'] });
P('radio', 'Radio', 'radio', 'Touch screen for sound, phone and the backup camera.', { on: ['dashboard'] });
P('climateControls', 'Heater and A/C controls', 'climate_controls', 'Fan, temperature and where the air comes out.', { anchor: [-.41, 10.1, -9.68], on: ['dashboard'] });
P('airVents', 'Air vents', 'air_vents', 'Weak air from them is a sign of a clogged cabin filter.', { on: ['dashboard'] });
P('steeringWheel', 'Steering wheel', 'steering_wheel', 'An airbag is inside it.', { on: ['steeringColumn'], axis: [0, .42, -.9] });
P('steeringColumn', 'Steering column', 'steering_column', 'Carries the steering wheel and the switch levers.', { on: ['dashboard'] });
P('ignition', 'Start switch', 'ignition', 'Starts and stops the engine.', { on: ['dashboard'] });
P('brakePedal', 'Brake pedal', 'brake_pedal', 'Keep your foot on it whenever the engine runs during a job.');
P('gasPedal', 'Gas pedal', 'gas_pedal', 'Tells the engine computer how much power you want.');
P('parkingBrakeLever', 'Parking brake lever', 'parking_brake_lever parking_brake_boot', 'Pulls a cable to each rear drum. The nut that sets its travel is under the console.', { on: ['console'], specs: [q('Travel', '5 to 7 clicks at 45 lb (200 N)')] });
P('obdPort', 'Diagnostic port', 'obd_port', 'Under the dash on the driver’s side. Joining terminals 4 and 13 starts the fluid temperature check of the transmission.', { on: ['dashboard'] });
P('obdJumper', 'Jumper wire', 'obd_jumper', 'Joins terminals 4 and 13 while you set the transmission fluid level.', { spare: true, on: ['obdPort'] });
P('gloveBox', 'Glove box', 'glove_box', 'The cabin air filter is behind it.', { on: ['dashboard'] });
P('gloveBoxBin', 'Glove box bin', 'glove_box_bin', 'Stays in the dashboard when the lid is open.', { on: ['dashboard'] });
P('gloveBoxTray', 'Glove box tray', 'glove_box_tray', 'A shelf that slides out.', { on: ['gloveBoxBin'] });
P('gloveBoxCover', 'Glove box back cover', 'glove_box_cover', 'The back wall of the glove box. It slides up and out.', { on: ['gloveBoxBin'] });
P('blowerHousing', 'Blower housing', 'blower_housing', 'Blows the air through the filter to the vents.', { on: ['dashboard'] });
P('cabinFilterCover', 'Cabin filter cover', 'cabin_filter_cover', 'Snaps in with a tab at each end.', { on: ['blowerHousing'] });
P('cabinFilter', 'Cabin air filter', 'cabin_filter', 'Cleans the air that comes into the cab.', { number: '88508-01010', on: ['blowerHousing'] });
P('console', 'Center console', 'console', 'Cup holders, tray and armrest.');
P('shifter', 'Shifter', 'shifter gear_marks', 'P, R, N, D and S.', { on: ['console'] });
P('seat', 'Front seat', 'seat', 'Slides and tilts.');
P('rearSeat', 'Rear seat', 'rear_seat', 'The jack and the tools are under its cushion.');
P('floor', 'Cab floor', 'floor', 'Carpet over the steel floor.');
P('headliner', 'Headliner', 'headliner', 'Lining under the roof.', { on: ['roof'], area: 'cabin' });
P('insideMirror', 'Inside mirror', 'inside_mirror', 'Shows what is behind you.', { on: ['windshield'], area: 'cabin' });

// ---------------- shop gear: only there while a step uses it
const jack = 'Lifts one end of the truck. It never holds the truck while someone is under it.';
P('jackFront', 'Floor jack', 'jack_front', jack, { spare: true }); P('jackFrontArm', 'Floor jack arm', 'jack_front_arm', 'Swings up as you pump the handle.', { spare: true }); P('jackFrontSaddle', 'Floor jack saddle', 'jack_front_saddle', 'Carries the truck at the front crossmember.', { spare: true }); P('jackFrontHandle', 'Floor jack handle', 'jack_front_handle', 'Pump it to lift. Turn it to lower.', { spare: true });
P('jackRear', 'Floor jack', 'jack_rear', jack, { spare: true }); P('jackRearArm', 'Floor jack arm', 'jack_rear_arm', 'Swings up as you pump the handle.', { spare: true }); P('jackRearSaddle', 'Floor jack saddle', 'jack_rear_saddle', 'Carries the truck at the rear differential.', { spare: true }); P('jackRearHandle', 'Floor jack handle', 'jack_rear_handle', 'Pump it to lift. Turn it to lower.', { spare: true });
P('standFront', 'Front jack stands', 'stand_front stand_front_r', 'Hold the front of the truck up while you work under it.', { anchor: [5.12, 2.4, -6.27], spare: true, specs: [q('Quantity', '2'), q('Rating', '3 tons or more'), q('Place', 'Under the frame, behind the front wheels'), q('Reach', 'About 21 in')] });
P('standRear', 'Rear jack stands', 'stand_rear stand_rear_r', 'Hold the rear of the truck up while you work under it.', { anchor: [4.07, 3.7, -39.32], spare: true, specs: [q('Quantity', '2'), q('Rating', '3 tons or more'), q('Place', 'Under the frame, behind the rear axle'), q('Reach', 'About 28 in')] });
P('chocksFront', 'Front wheel chocks', 'chocks_front chocks_front_r', 'Keep the truck from rolling while its rear is up.', { spare: true, specs: [q('Quantity', '2 per wheel')] });
P('chocksRear', 'Rear wheel chocks', 'chocks_rear chocks_rear_r', 'Keep the truck from rolling while you work at the front.', { spare: true, specs: [q('Quantity', '2 per wheel')] });
for (const [id, node, what] of [['panEngine', 'pan_engine', 'oil'], ['panFilter', 'pan_filter', 'oil from the filter'], ['panFrontDiff', 'pan_front_diff', 'gear oil'], ['panTrans', 'pan_trans', 'transmission fluid'], ['panTransfer', 'pan_transfer', 'gear oil'], ['panRearDiff', 'pan_rear_diff', 'gear oil'], ['panRadiator', 'pan_radiator', 'coolant']]) P(id, 'Drain pan', node, `Catches the ${what}.`, { spare: true });
