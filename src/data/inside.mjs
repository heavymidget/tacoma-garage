// What is inside the engine and the transmission. I(id, name, objects, what it does, { specs, on, holds, around, twin })
// twin: the part outside that is the same thing, so that the search shows it once
export const parts = {}; let file = 'engineIn';
const I = (id, name, nodes, does, more = {}) => { parts[id] = { name, nodes: nodes.split(' '), does, spare: true, inside: file, ...more }; };

// ---------------- engine: Toyota's 2GR-FKS
I('inBlock', 'Engine block', 'in_block', 'Cast aluminum. It holds two rows of three cylinders, 60 degrees apart, and the crankshaft below them. Coolant flows through the gaps around the cylinders.', { twin: 'engineBlock', specs: [['Displacement', '3,456 cc'], ['Bore and stroke', '94.0 × 83.0 mm'], ['Compression', '11.8 to 1']] });
I('inLiners', 'Cylinder liners', 'in_liners', 'Thin iron sleeves cast into the aluminum block. The piston rings slide on them.', { on: ['inBlock'] });
I('inCrankshaft', 'Crankshaft', 'in_crankshaft', 'Turns the pistons’ up and down into rotation. Its heavy webs balance the pistons and rods.', { on: ['inBlock'], specs: [['Firing order', '1-2-3-4-5-6'], ['Main bearings', '4']] });
I('inMainBearings', 'Main bearings', 'in_main_bearings', 'Thin shells in which the crankshaft floats on a film of oil. Without oil pressure they are ruined in seconds.', { on: ['inBlock'], around: ['inCrankshaft'] });
I('inMainCaps', 'Main bearing caps', 'in_main_caps', 'Hold the crankshaft in the block from below. Bolts from the sides stiffen them.', { holds: ['inMainBearings'] });
I('inRods', 'Connecting rods', 'in_rod', 'Join each piston to the crankshaft. The caps at the lower end are bolted on.', { on: ['inCrankshaft'] });
I('inRodBearings', 'Rod bearings', 'in_rod_bearing', 'Shells between rod and crankshaft. A deep knock that follows the engine’s speed often comes from here.', { on: ['inRods'] });
I('inPistons', 'Pistons', 'in_piston', 'Burning fuel pushes them down. The shallow pockets in the top make room for the valves.', { on: ['inRods'], specs: [['Stroke', '83.0 mm']] });
I('inPistonRings', 'Piston rings', 'in_piston_rings', 'The upper two keep the pressure above the piston, the lowest one scrapes oil off the cylinder. Worn rings burn oil.', { on: ['inPistons'] });
I('inPistonPins', 'Piston pins', 'in_piston_pin', 'The joints between pistons and rods.', { holds: ['inPistons'] });
I('inHeads', 'Cylinder heads', 'in_head_a in_head_b', 'Close the cylinders from above. Air comes in from the valley between the two rows. The exhaust manifold is part of the casting: on the outside the ports of a head meet in it and leave through one opening.', { twin: 'cylinderHead', on: ['inBlock'] });
I('inHeadGaskets', 'Head gaskets', 'in_head_gaskets_a in_head_gaskets_b', 'Seal the cylinders, the coolant and the oil between block and heads. Overheating can ruin them.', { on: ['inBlock'] });
I('inHeadBolts', 'Head bolts', 'in_head_bolts_a in_head_bolts_b', 'Clamp the heads to the block, through the gaskets.', { holds: ['inHeads'] });
I('inCamsIn', 'Intake camshafts', 'in_cam_in_a in_cam_in_b', 'Open the intake valves. They turn at half the crankshaft’s speed.', { on: ['inHeads'] });
I('inCamsEx', 'Exhaust camshafts', 'in_cam_ex_a in_cam_ex_b', 'Open the exhaust valves. The one on the passenger’s side also drives the high-pressure fuel pump at its rear end.', { on: ['inHeads'] });
I('inCamCaps', 'Camshaft bearing caps', 'in_cam_caps_a in_cam_caps_b', 'Hold the camshafts down in their bearings.', { holds: ['inCamsIn', 'inCamsEx'] });
I('inVvtIn', 'Intake cam timing gears', 'in_vvt_in_a in_vvt_in_b', 'Driven by the long chain. Oil pressure inside turns the camshaft a little against the gear, so the valves open earlier or later.', { on: ['inCamsIn'] });
I('inVvtEx', 'Exhaust cam timing gears', 'in_vvt_ex_a in_vvt_ex_b', 'Do the same for the exhaust valves. A short chain from the intake gear drives each one.', { on: ['inCamsEx'] });
I('inValvesIn', 'Intake valves', 'in_valve_in', 'Let the air into the cylinders, two for each.', { on: ['inHeads'], specs: [['Quantity', '12']] });
I('inValvesEx', 'Exhaust valves', 'in_valve_ex', 'Let the burned gas out, two for each cylinder. They are a bit smaller than the intake valves.', { on: ['inHeads'], specs: [['Quantity', '12']] });
I('inSprings', 'Valve springs', 'in_spring', 'Push the valves shut.', { holds: ['inValvesIn', 'inValvesEx'] });
I('inRockers', 'Rocker arms', 'in_rocker', 'The camshaft presses on the roller in the middle, and the arm opens the valve.', { on: ['inLash'] });
I('inLash', 'Lash adjusters', 'in_lash', 'Small oil-filled plungers under the rocker arms. They take up all play, so the valves never need adjusting.', { on: ['inHeads'] });
I('inTimingChain', 'Timing chain', 'in_timing_chain in_link_a in_link_b', 'Drives both intake camshafts from the crankshaft. It runs in oil and has no replacement interval.', { around: ['inCrankGear', 'inIdler', 'inVvtIn'] });
I('inCamChains', 'Camshaft chains', 'in_cam_chain_a in_cam_chain_b', 'Two short chains that pass the drive on from the intake to the exhaust camshafts.', { around: ['inVvtIn', 'inVvtEx'] });
I('inCrankGear', 'Crankshaft timing gear', 'in_crank_gear', 'Pulls the timing chain.', { on: ['inCrankshaft'] });
I('inIdler', 'Idler gear', 'in_idler in_idler_shaft', 'Leads the chain down between the two rows of cylinders, so it wraps farther around the camshaft gears.', { on: ['inBlock'] });
I('inChainGuides', 'Chain guides', 'in_chain_guide in_chain_guides_v', 'Plastic rails that keep the chain from whipping.', { on: ['inBlock'] });
I('inChainArm', 'Chain tensioner arm', 'in_chain_slipper', 'Presses on the slack side of the chain.', { on: ['inBlock'] });
I('inTensioner', 'Chain tensioner', 'in_tensioner', 'A spring and oil pressure push its plunger out and keep the chain tight. A rattle right after a cold start can come from here.', { on: ['inBlock'] });
I('inCamTensioners', 'Camshaft chain tensioners', 'in_cam_tensioners_a in_cam_tensioners_b', 'Keep the two short chains tight.', { on: ['inHeads'] });
I('inOilPump', 'Oil pump', 'in_oil_rotor in_oil_rotor_outer in_oil_pump_cover', 'Sits in the timing chain cover, right on the crankshaft. The two rotors turn at different speeds, and the gaps between them carry the oil along.', { on: ['inTimingCover'] });
I('inStrainer', 'Oil strainer', 'in_strainer', 'Draws the oil from the bottom of the pan and keeps large bits out of the pump.', { on: ['inOilPump'] });
I('inBaffle', 'Oil baffle plate', 'in_baffle', 'Keeps the oil in the pan from splashing against the crankshaft.', { on: ['inOilPan'] });
I('inTimingCover', 'Timing chain cover', 'in_timing_cover', 'Closes the front of the engine over the chains and holds the oil pump.', { twin: 'timingCover', on: ['inBlock'] });
I('inValveCovers', 'Valve covers', 'in_cover_a in_cover_b', 'Keep the oil in on top of the camshafts.', { twin: 'valveCover', on: ['inHeads'] });
I('inOilPan', 'Oil pan, upper', 'in_pan', 'The aluminum half of the oil pan.', { twin: 'oilPan', on: ['inBlock'] });
I('inOilSump', 'Oil pan, lower', 'in_sump', 'The steel half, where the oil collects.', { twin: 'oilSump', on: ['inOilPan'] });
I('inPlugs', 'Spark plugs', 'in_plugs_a in_plugs_b', 'Light the fuel and air. They sit deep in the middle of the heads, under the coils.', { on: ['inHeads'], specs: [['Type', 'Denso FK20HBR8'], ['Gap', '0.8 mm'], ['Torque', '13 ft-lb (18 N·m)']] });
I('inCoils', 'Ignition coils', 'in_coils_a in_coils_b', 'Make the spark, one for each plug.', { twin: 'ignitionCoils', on: ['inPlugs'] });
I('inInjectors', 'Direct fuel injectors', 'in_injectors_a in_injectors_b', 'Spray gasoline straight into the cylinders. A second set in the intake ports, not shown here, helps at low load.', { on: ['inHeads'], ends: ['inFuelRails'] });
I('inFuelRails', 'High-pressure fuel rails', 'in_fuel_rails_a in_fuel_rails_b', 'Feed the direct injectors. The pressure in them is high enough to cut skin, even with the engine off.');
I('inFlexplate', 'Drive plate', 'in_flexplate', 'Joins the crankshaft to the torque converter. The starter turns the engine by the teeth on its rim.', { on: ['inCrankshaft'] });
I('inPulley', 'Crankshaft pulley', 'in_pulley', 'Drives the belt at the front of the engine.', { twin: 'crankPulley', on: ['inCrankshaft'] });
I('inActuators', 'Cam timing actuators', 'in_actuators_a in_actuators_b', 'Tell the timing gears how far to turn the camshafts.', { twin: 'camActuators', on: ['inTimingCover'] });
I('inWaterPump', 'Water pump', 'in_water_pump in_water_impeller', 'The belt turns its wheel, which pushes the coolant through block and heads.', { twin: 'waterPump', on: ['inTimingCover'] });
I('inFilterHousing', 'Oil filter housing', 'in_filter_housing in_filter_cap', 'Hangs at the front of the engine. The oil comes in around the filter, passes through the paper to the middle and goes on into the engine. The cap comes off from below.', { twin: 'oilFilterHousing', on: ['inTimingCover'] });
I('inFilter', 'Oil filter', 'in_filter', 'Pleated paper that holds back dirt and metal dust. It is replaced with every oil change.', { twin: 'oilFilter', on: ['inFilterHousing'] });
I('inThermostat', 'Thermostat housing', 'in_thermostat', 'Cooled coolant comes back from the radiator here. The thermostat in it stays shut until the engine is warm.', { twin: 'thermostatHousing', on: ['inTimingCover'] });
I('inWaterOutlet', 'Water outlet', 'in_water_outlet', 'Collects the hot coolant from both heads and sends it to the radiator.', { twin: 'waterOutlet', on: ['inBlock'] });
I('inFrontSeal', 'Front oil seal', 'in_front_seal', 'Keeps the oil in where the crankshaft comes out at the front. It can be replaced once the pulley is off.', { on: ['inTimingCover'], around: ['inCrankshaft'] });
I('inRearSeal', 'Rear oil seal', 'in_rear_seal', 'Keeps the oil in at the rear end of the crankshaft. The transmission has to come out to replace it.', { on: ['inBlock'], around: ['inCrankshaft'] });

// ---------------- transmission: Toyota's AC60F, six gears from three planetary sets
file = 'transIn'; const teeth = n => ({ specs: [['Teeth', String(n)]] });
I('trCase', 'Transmission case', 'tr_case', 'Holds everything and joins the transmission to the engine. Its inner splines keep the plates of the brakes from turning.', { twin: 'transCase' });
I('trPan', 'Transmission pan', 'tr_pan', 'Holds the fluid.', { twin: 'transPan', on: ['trCase'] });
I('trFlexplate', 'Drive plate', 'tr_flexplate', 'Bolted to the crankshaft. It turns the torque converter.', { twin: 'inFlexplate', holds: ['trConverter'] });
I('trConverter', 'Torque converter', 'tr_conv_cover tr_conv_pump', 'Turns with the engine. The blades in its rear half throw fluid at the turbine in front, so the engine can keep running while the truck stands still.', { on: ['trFlexplate'] });
I('trTurbine', 'Converter turbine', 'tr_turbine', 'Driven by the fluid that the converter throws at it. It turns the input shaft.', { on: ['trInputShaft'] });
I('trStator', 'Converter stator', 'tr_stator tr_stator_clutch', 'Turns the returning fluid around so that it helps to push. That adds pull when you drive off. A one-way clutch lets it run along later.', { on: ['trOilPump'] });
I('trLockup', 'Lock-up clutch', 'tr_lockup', 'Joins the engine straight to the input shaft at steady speed, so nothing slips in the converter. Its springs swallow the engine’s pulses.', { on: ['trTurbine'] });
I('trOilPump', 'Fluid pump', 'tr_pump_body tr_pump_cover tr_pump_gear tr_pump_ring', 'A small gear turns inside a larger one, always at engine speed. It makes the pressure that closes clutches and brakes.', { on: ['trCase'] });
I('trInputShaft', 'Input shaft', 'tr_input_shaft', 'Brings the drive from the converter to the drums of C1 and C2.', { on: ['trOilPump'] });
I('trC1', 'Clutch C1', 'tr_C1_discs tr_C1_plates', 'Joins the input shaft to the center and rear sun gears.', { on: ['trC1Drum'], specs: [['Closed in', '1st to 4th gear'], ['Friction discs', '5']] });
I('trC1Drum', 'Drum and piston of C1', 'tr_C1_drum tr_C1_piston', 'Turns with the input shaft. Fluid pressure behind the piston squeezes the discs together, springs push it back.', { on: ['trInputShaft'] });
I('trC1Hub', 'Hub of C1', 'tr_C1_hub', 'Passes the drive on from the discs to the intermediate shaft.', { on: ['trMidShaft'] });
I('trC2', 'Clutch C2', 'tr_C2_discs tr_C2_plates', 'Joins the input shaft to the center carrier and the rear ring gear.', { on: ['trC2Drum'], specs: [['Closed in', '4th to 6th gear'], ['Friction discs', '5']] });
I('trC2Drum', 'Drum and piston of C2', 'tr_C2_drum tr_C2_piston', 'Turns with the input shaft, around the drum of C1. It also drives the front sun gear.', { on: ['trInputShaft'] });
I('trC2Hub', 'Hub of C2', 'tr_C2_hub', 'Passes the drive on through a hollow shaft to the center carrier.', { on: ['trCarrierC'] });
I('trB1', 'Brake B1', 'tr_B1_discs tr_B1_plates', 'Holds the front carrier and the center ring gear still.', { on: ['trCase'], specs: [['Closed in', '2nd and 6th gear'], ['Friction discs', '5']] });
I('trB3', 'Brake B3', 'tr_B3_discs tr_B3_plates', 'Holds the front ring gear still.', { on: ['trCase'], specs: [['Closed in', '3rd, 5th and reverse'], ['Friction discs', '4']] });
I('trB2', 'Brake B2', 'tr_B2_discs tr_B2_plates', 'Holds the center carrier and the rear ring gear still.', { on: ['trCase'], specs: [['Closed in', 'Reverse, and 1st held by hand'], ['Friction discs', '7']] });
I('trF1', 'One-way clutch F1', 'tr_F1 tr_F1_inner', 'Lets the rear ring gear turn in one direction only. In 1st gear it holds it still, without any pressure.', { on: ['trCase'], specs: [['Holds in', '1st gear']] });
I('trBrakePistons', 'Brake pistons', 'tr_brake_piston_1 tr_brake_piston_3 tr_brake_piston_2', 'Fluid pressure pushes them against the discs of the brakes.', { on: ['trCase'] });
I('trSunShell', 'Sun shell', 'tr_sun_shell', 'Carries the drive from the drum of C2 to the front sun gear.', { on: ['trC2Drum'], holds: ['trSunF'] });
I('trSunF', 'Front sun gear', 'tr_sun_f', 'Always turns with the input shaft.', teeth(46));
I('trPlanetsF', 'Front planet gears', 'tr_planet_f', 'Run between the front sun gear and the front ring gear.', { on: ['trCarrierF'], ...teeth(16) });
I('trCarrierF', 'Front carrier', 'tr_carrier_f tr_B1_hub', 'Carries the front planet gears. The center ring gear hangs on it, and B1 can hold it.');
I('trRingF', 'Front ring gear', 'tr_ring_f', 'Surrounds the front planet gears, with its teeth on the inside. B3 can hold it.', teeth(78));
I('trSunC', 'Center sun gear', 'tr_sun_c', 'Driven by C1, together with the rear sun gear.', { on: ['trMidShaft'], ...teeth(30) });
I('trPlanetsC', 'Center planet gears', 'tr_planet_c', 'Run between the center sun gear and the center ring gear.', { on: ['trCarrierC'], ...teeth(24) });
I('trCarrierC', 'Center carrier', 'tr_carrier_c', 'Carries the center planet gears and turns together with the rear ring gear.', { holds: ['trRingR'] });
I('trRingC', 'Center ring gear', 'tr_ring_c', 'Surrounds the center planet gears and turns together with the front carrier.', { on: ['trCarrierF'], ...teeth(78) });
I('trSunR', 'Rear sun gear', 'tr_sun_r', 'Driven by C1, together with the center sun gear.', { on: ['trMidShaft'], ...teeth(30) });
I('trPlanetsR', 'Rear planet gears', 'tr_planet_r', 'Run between the rear sun gear and the rear ring gear and push the output shaft around.', { on: ['trCarrierR'], ...teeth(24) });
I('trCarrierR', 'Rear carrier', 'tr_carrier_r', 'Carries the rear planet gears. It is one piece with the output shaft, so every gear ends here.', { on: ['trOutput'] });
I('trRingR', 'Rear ring gear', 'tr_ring_r', 'Surrounds the rear planet gears and turns together with the center carrier. B2 and F1 can hold it.', teeth(78));
I('trMidShaft', 'Intermediate shaft', 'tr_mid_shaft', 'Joins C1 to the center and the rear sun gear.');
I('trOutput', 'Output shaft', 'tr_output', 'Leads to the transfer case.', { on: ['trBearing'] });
I('trBearing', 'Output shaft bearing', 'tr_bearing', 'Carries the output shaft at the rear of the case.', { on: ['trCase'] });
I('trParkGear', 'Parking gear', 'tr_park_gear', 'In P the pawl drops into one of its gaps and locks the output shaft.', { on: ['trOutput'], specs: [['Teeth', '12']] });
I('trPawl', 'Parking pawl', 'tr_pawl', 'The one tooth that holds the truck in P. That is why the parking brake should take the load on a slope.', { on: ['trCase'] });
I('trPawlRod', 'Parking rod', 'tr_pawl_rod', 'Moves with the shift lever. In P its cone pushes the pawl into the parking gear.', { on: ['trCase'] });
I('trValveBody', 'Valve body', 'tr_valve_body', 'A maze of channels that sends the fluid to the right clutches and brakes.', { on: ['trCase'] });
I('trSolenoids', 'Solenoid valves', 'tr_solenoids', 'Let the transmission’s computer set the pressure in the valve body.', { on: ['trValveBody'], specs: [['Quantity', '7']] });
I('trStrainer', 'Fluid strainer', 'tr_strainer', 'Draws the fluid from the pan and keeps bits out of the pump.', { on: ['trValveBody'] });

export const files = { engineIn: { name: 'the inside of the engine', area: 'engineIn', model: 'model/engineIn.glb.txt' }, transIn: { name: 'the inside of the transmission', area: 'transIn', model: 'model/transIn.glb.txt' } };
export const areas = {
  engineIn: { name: 'Inside the engine', view: { from: [14, 14, 18], at: [0, 8, 1], wide: true }, light: { at: [0, 8, 1], turn: 0, reach: 11 } },
  transIn: { name: 'Inside the transmission', view: { from: [16, 12, -2], at: [0, 5.5, -5.5], wide: true }, light: { at: [0, 6, -5], turn: 0, reach: 11 } },
};
// the first cylinder, cut through the middle of its front valves. What lies in front of it is left out
const first = { cut: .427, speed: .16, from: [.08, .14, 1], near: [-1.15, 2.05, -2.3, 2], off: ['inTimingChain', 'inCamChains', 'inVvtIn', 'inVvtEx', 'inCrankGear', 'inIdler', 'inChainGuides', 'inChainArm', 'inTensioner', 'inCamTensioners', 'inPulley', 'inWaterPump', 'inOilPump', 'inActuators', 'inFrontSeal', 'inTimingCover', 'inFilterHousing', 'inFilter', 'inThermostat', 'inWaterOutlet'] };
// flow: what can be shown running through it, names: what gets a name first while it is exploded, fromOut: where the camera looks from then, in a tall and in a wide picture
// tour: one stop after the other. cut, clear, out: how far it is cut away, how many layers are see-through, how far it is taken apart. fit: what has to be in the picture, lit: what lights up, names: what gets a name
// the tabs of the view inside. of: the parts outside that lead there, from: where the camera looks from first, open: how far it is cut then, speed: how fast it turns at most, in degrees a second, note: what is estimated
export const views = {
  engineIn: { name: 'Engine', of: ['engineBlock', 'cylinderHead', 'valveCover', 'timingCover', 'oilPan', 'oilSump', 'ignitionCoils', 'camActuators'], from: [.95, .42, .62], open: .5, speed: 720,
    groups: [['Crankshaft and pistons', ['inCrankshaft', 'inMainBearings', 'inMainCaps', 'inRods', 'inRodBearings', 'inPistons', 'inPistonRings', 'inPistonPins', 'inLiners', 'inFlexplate']], ['Valves', ['inCamsIn', 'inCamsEx', 'inCamCaps', 'inVvtIn', 'inVvtEx', 'inValvesIn', 'inValvesEx', 'inSprings', 'inRockers', 'inLash']], ['Timing chains', ['inTimingChain', 'inCamChains', 'inCrankGear', 'inIdler', 'inChainGuides', 'inChainArm', 'inTensioner', 'inCamTensioners']], ['Oil', ['inOilPump', 'inStrainer', 'inFilter', 'inFilterHousing', 'inBaffle', 'inFrontSeal', 'inRearSeal']], ['Cooling', ['inWaterPump', 'inThermostat', 'inWaterOutlet']], ['Fuel and spark', ['inPlugs', 'inCoils', 'inInjectors', 'inFuelRails']], ['Housings', ['inBlock', 'inHeads', 'inHeadGaskets', 'inHeadBolts', 'inValveCovers', 'inTimingCover', 'inOilPan', 'inOilSump', 'inPulley', 'inActuators']]],
    flow: { gas: 'Air and fuel', oil: 'Oil', coolant: 'Coolant' }, fromOut: [[.62, .3, .9], [.62, .3, .9]],
    names: ['inPistons', 'inCrankshaft', 'inHeads', 'inBlock', 'inCamsIn', 'inValvesEx', 'inTimingChain', 'inOilPan', 'inTimingCover', 'inValveCovers', 'inRods', 'inWaterPump', 'inPulley', 'inCoils', 'inRockers', 'inValvesIn', 'inSprings', 'inPlugs', 'inHeadGaskets', 'inMainCaps', 'inVvtIn', 'inVvtEx', 'inOilSump', 'inFuelRails', 'inInjectors', 'inOilPump', 'inStrainer', 'inFlexplate', 'inCamsEx', 'inCamCaps', 'inHeadBolts', 'inActuators', 'inMainBearings', 'inPistonRings', 'inTensioner', 'inChainGuides', 'inIdler', 'inFilter', 'inThermostat', 'inWaterOutlet', 'inBaffle', 'inFrontSeal', 'inRearSeal'],
    tour: [
      { title: 'A V6, cut open', text: 'You look at the driver’s side, the belts are at the front of the truck. Two rows of three cylinders lean away from each other. The crankshaft runs below them, through the whole engine.', cut: .5, from: [.95, .42, .62], names: ['inPistons', 'inCrankshaft', 'inTimingCover', 'inOilPan', 'inFlexplate'] },
      { title: 'Air and fuel come in', text: 'This is the first cylinder, cut open from the front. The piston goes down and draws air in past the open intake valves, on the right. The blue darts are the air. Fuel, in green, is sprayed straight into the cylinder.', ...first, flow: 'gas', turn: 385, lit: ['inValvesIn'], names: ['inValvesIn', 'inPistons', 'inInjectors'] },
      { title: 'Squeeze, then spark', text: 'With all valves shut, the piston comes up and squeezes the mixture to about a twelfth of its volume. The spark plug lights it, and the burning gas pushes the piston down. Of the four strokes only this one gives power.', ...first, cut: .4545, turn: 610, lit: ['inPlugs'], names: ['inPlugs', 'inPistons', 'inCoils'] },
      { title: 'The burned gas goes out', text: 'The exhaust valves on the left open, and the piston pushes the gas out. The three ports of a head meet inside the casting and leave through one opening, straight into the catalytic converter.', ...first, flow: 'gas', turn: 165, lit: ['inValvesEx'], names: ['inValvesEx', 'inPistons', 'inHeads'] },
      { title: 'Up and down becomes round', text: 'The connecting rods turn the crankshaft. The cylinders fire one after the other, 1-2-3-4-5-6, one every third of a turn. So there is always a piston that pushes.', cut: 1, speed: .3, from: [.8, .1, .75], fit: ['inCrankshaft', 'inPistons'], lit: ['inRods', 'inCrankshaft'] },
      { title: 'What opens the valves', text: 'Four camshafts press on small rocker arms, and each arm opens a valve. Springs push the valves shut again. The camshafts turn once while the crankshaft turns twice.', cut: 1, speed: .25, from: [.55, .5, .8], fit: ['inCamsIn', 'inCamsEx', 'inValvesIn', 'inValvesEx'], lit: ['inCamsIn', 'inCamsEx', 'inRockers'], names: ['inCamsIn', 'inRockers', 'inSprings', 'inValvesIn', 'inValvesEx', 'inLash'] },
      { title: 'The chains keep them in step', text: 'One long chain drives the two intake camshafts, two short ones pass the drive on to the exhaust camshafts. With oil pressure, each timing gear can turn its camshaft a little against the chain.', cut: 1, speed: .25, from: [.22, .16, 1], fit: ['inTimingChain', 'inCamChains'], lit: ['inTimingChain', 'inCamChains'], names: ['inTimingChain', 'inCamChains', 'inVvtIn', 'inVvtEx', 'inCrankGear', 'inTensioner', 'inIdler'] },
      { title: 'Oil keeps metal apart', text: 'The pump on the crankshaft draws oil from the pan and pushes it through the filter, then to the bearings of the crankshaft and up to the camshafts. From there it runs back down by itself.', clear: 2, flow: 'oil', from: [.85, .25, .6], names: ['inOilPump', 'inStrainer', 'inFilter', 'inCrankshaft', 'inCamsIn'] },
      { title: 'Coolant takes the heat away', text: 'The water pump pushes coolant around the cylinders and up into the heads. The hot coolant leaves for the radiator and comes back in at the thermostat.', clear: 2, flow: 'coolant', from: [.75, .35, .8], names: ['inWaterPump', 'inLiners', 'inThermostat', 'inWaterOutlet'] },
      { title: 'Everything in its order', text: 'This is how it is built together, from the pan at the bottom to the coils on top. Press Finish, choose Exploded, and put it back together with the slider. Tap any part to read about it.', out: 1, from: [.62, .3, .9], speed: .2 },
    ],
    note: 'Bore, stroke, spacing, bearings and valves follow Toyota’s service data. The shapes of the castings and channels are estimated.' },
  transIn: { name: 'Transmission', of: ['transCase', 'transPan'], from: [.8, .42, .58], open: .5, speed: 360, first: '1',
    order: ['P', 'R', 'N', '1', '2', '3', '4', '5', '6'], packs: { C1: 'trC1', C2: 'trC2', B1: 'trB1', B2: 'trB2', B3: 'trB3', F1: 'trF1' }, // the buttons for gears, and for clutches and brakes
    ratios: { 1: 3.600, 2: 2.090, 3: 1.488, 4: 1.000, 5: .687, 6: .580, R: 3.732 }, // as published. The tooth counts have to give the same, test/inside.mjs checks it
    gears: {
      P: 'The pawl holds the output shaft. All clutches and brakes are open.',
      R: 'B3 holds the front ring gear, B2 the rear one. The center set turns the drive around.',
      N: 'All clutches and brakes are open. Nothing reaches the output shaft.',
      1: 'C1 drives the center and rear sun gears. F1 holds the rear ring gear, so the output shaft turns slowly and with the most force.',
      2: 'C1 stays closed. B1 holds the center ring gear, and the rear ring gear begins to turn along.',
      3: 'C1 stays closed. B3 holds the front ring gear instead, and the center ring gear turns along too.',
      4: 'C1 and C2 are both closed. The center and rear sets turn as one piece, at the speed of the input shaft.',
      5: 'C2 drives the rear ring gear, B3 holds the front one. The output shaft turns faster than the input shaft.',
      6: 'C2 stays closed. B1 holds the center ring gear, and the output shaft turns fastest.',
    },
    groups: [['Torque converter', ['trConverter', 'trTurbine', 'trStator', 'trLockup', 'trFlexplate']], ['Clutches and brakes', ['trC1', 'trC2', 'trB1', 'trB2', 'trB3', 'trF1', 'trC1Drum', 'trC2Drum', 'trC1Hub', 'trC2Hub', 'trBrakePistons']], ['Planetary gears', ['trSunShell', 'trSunF', 'trPlanetsF', 'trCarrierF', 'trRingF', 'trSunC', 'trPlanetsC', 'trCarrierC', 'trRingC', 'trSunR', 'trPlanetsR', 'trCarrierR', 'trRingR']], ['Shafts and parking lock', ['trInputShaft', 'trMidShaft', 'trOutput', 'trBearing', 'trParkGear', 'trPawl', 'trPawlRod']], ['Fluid', ['trOilPump', 'trValveBody', 'trSolenoids', 'trStrainer']], ['Housings', ['trCase', 'trPan']]],
    flow: { power: 'Power', fluid: 'Fluid' }, fromOut: [[.44, .64, .63], [.74, .42, .52]],
    names: ['trConverter', 'trTurbine', 'trOilPump', 'trC2Drum', 'trC1Drum', 'trC1', 'trC2', 'trSunShell', 'trB1', 'trRingF', 'trB3', 'trRingC', 'trMidShaft', 'trPlanetsC', 'trRingR', 'trB2', 'trPlanetsR', 'trOutput', 'trCase', 'trPan', 'trValveBody', 'trStrainer', 'trFlexplate', 'trLockup', 'trStator', 'trInputShaft', 'trC1Hub', 'trC2Hub', 'trSunF', 'trPlanetsF', 'trF1', 'trParkGear', 'trSunC', 'trSunR', 'trCarrierF', 'trCarrierC', 'trCarrierR', 'trSolenoids', 'trBrakePistons', 'trPawl'],
    tour: [
      { title: 'Six gears in one row', text: 'The engine is on the left, the transfer case follows on the right. Everything lies on one line: the torque converter, two clutches, and three sets of planetary gears with the brakes around them.', cut: .5, gear: '1', from: [.9, .3, .3], names: ['trConverter', 'trC1', 'trC2', 'trPlanetsF', 'trPlanetsC', 'trPlanetsR', 'trValveBody', 'trOutput'] },
      { title: 'The torque converter', text: 'The engine turns the outer shell. Its blades throw fluid at the turbine, and the turbine turns the input shaft. Nothing joins them firmly, so the engine can keep running while the truck stands still.', cut: .5, gear: '1', flow: 'fluid', from: [.9, .25, .35], fit: ['trTurbine', 'trStator', 'trLockup'], lit: ['trTurbine'], names: ['trConverter', 'trTurbine', 'trStator', 'trLockup'] },
      { title: 'Two clutches', text: 'C1 joins the input shaft to the center and rear sun gears, C2 joins it to the center carrier. Fluid pressure squeezes their discs together. The ones that are closed glow.', cut: .5, gear: '4', from: [.9, .3, .3], fit: ['trC2Drum', 'trC1Drum'], names: ['trC1', 'trC2', 'trC1Drum', 'trC2Drum'] },
      { title: 'Three brakes, one one-way clutch', text: 'The brakes hold a part of the gear sets still against the case. F1 does it without any pressure, but in one direction only. Every gear closes just two of these six.', cut: .5, gear: '2', from: [.9, .3, .2], fit: ['trB1', 'trB2', 'trB3', 'trF1'], names: ['trB1', 'trB2', 'trB3', 'trF1'] },
      { title: 'Planetary gears', text: 'The rear set, seen from behind. The sun gear in the middle drives, the ring gear is held. So the planets roll around and take their carrier along slowly. Hold another part, and the set turns faster or backward.', cut: .336, gear: '1', from: [.3, .22, -1], near: [0, 0, -11.1, .8], off: ['trCarrierR', 'trOutput', 'trParkGear', 'trPawl', 'trPawlRod', 'trBearing', 'trBrakePistons'], names: ['trSunR', 'trPlanetsR', 'trRingR'] },
      { title: '1st gear', text: 'C1 drives the rear sun gear, and F1 holds the rear ring gear. The planets roll around inside it and take the output shaft along, 3.6 times slower than the input shaft and with 3.6 times the force.', cut: .5, gear: '1', flow: 'power', from: [.9, .3, .25], fit: ['trC2Drum', 'trRingR', 'trB2'], names: ['trC1', 'trF1', 'trSunR', 'trPlanetsR', 'trOutput'] },
      { title: '4th gear', text: 'C1 and C2 are both closed. The center and rear sets turn as one piece, so the output shaft turns as fast as the input shaft.', cut: .5, gear: '4', flow: 'power', from: [.9, .3, .25], fit: ['trC2Drum', 'trRingR', 'trB2'], names: ['trC1', 'trC2', 'trOutput'] },
      { title: '6th gear', text: 'C2 drives the rear ring gear while B1 holds the center one. Now the output shaft turns 1.7 times for every turn of the input shaft, and the engine runs slowly at highway speed.', cut: .5, gear: '6', flow: 'power', from: [.9, .3, .25], fit: ['trC2Drum', 'trRingR', 'trB2'], names: ['trC2', 'trB1', 'trRingC', 'trRingR', 'trOutput'] },
      { title: 'Reverse', text: 'B2 and B3 hold, and the center planets turn the drive around. The rear sun gear, and with it the output shaft, runs backward.', cut: .5, gear: 'R', flow: 'power', from: [.9, .3, .25], fit: ['trC2Drum', 'trRingR', 'trB2'], names: ['trB2', 'trB3', 'trPlanetsC', 'trSunR', 'trOutput'] },
      { title: 'Park', text: 'In P a single tooth, the pawl, drops into a gap of the parking gear and locks the output shaft. Set the parking brake first on a slope, so that the pawl does not carry the truck.', cut: 1, gear: 'P', from: [-.8, .3, -.5], fit: ['trParkGear', 'trPawl'], lit: ['trPawl'], names: ['trPawl', 'trParkGear', 'trPawlRod'] },
      { title: 'The fluid does the work', text: 'The pump behind the converter always turns with the engine. It draws fluid through the strainer in the pan. The valve body sends it on to the clutches and brakes that this gear needs.', clear: 1, gear: '3', flow: 'fluid', from: [.85, .1, .4], names: ['trOilPump', 'trValveBody', 'trStrainer', 'trSolenoids'] },
      { title: 'Everything in its order', text: 'In a repair all of this comes out of the case toward the front, one part after the other. Press Finish, choose Exploded, and put it back together with the slider. Tap any part to read about it.', out: 1, gear: '1', from: [[.44, .64, .63], [.74, .42, .52]], speed: .2 },
    ],
    note: 'Tooth counts, ratios and the sizes of drums and discs are the published ones, so every gear turns at its true ratio. The other shapes are estimated.' },
};
