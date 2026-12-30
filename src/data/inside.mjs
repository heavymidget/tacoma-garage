// What is inside the engine, the transmission and the drivetrain. I(id, name, objects, what it does, { specs, on, holds, around, twin })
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

// ---------------- transfer case: Toyota's VF2CM, part-time 4WD with a low range
file = 'transferIn';
I('tiCaseFront', 'Transfer case, front half', 'ti_case_front', 'Bolted to the transmission. It holds the low range.', { twin: 'transferCase' });
I('tiCaseRear', 'Transfer case, rear half', 'ti_case_rear', 'Closes the case behind the chain. The fill and drain plugs are in it.', { on: ['tiCaseFront'] });
I('tiInput', 'Input shaft', 'ti_input', 'Turns with the transmission’s output shaft. The sun gear of the low range is part of it.', { on: ['tiBearings'] });
I('tiPlanets', 'Low range planet gears', 'ti_planet', 'Run between the sun gear on the input shaft and the ring gear in the case.', { on: ['tiCarrier'], specs: [['Low range', '2.57 to 1']] });
I('tiCarrier', 'Low range carrier', 'ti_carrier', 'Carries the planet gears and turns 2.57 times slower than the input shaft. In high range nothing hangs on it.');
I('tiRing', 'Low range ring gear', 'ti_ring', 'Fixed in the case. The planet gears roll around inside it.', { on: ['tiCaseFront'] });
I('tiRangeSleeve', 'High and low sleeve', 'ti_range_sleeve', 'Slides on the rear output shaft. In high range it joins that shaft to the input shaft, in low range to the carrier.', { on: ['tiOutput'] });
I('tiRangeFork', 'High and low fork', 'ti_range_fork', 'Moves the sleeve between high and low. There is no synchronizer here, so the truck has to stand still.', { ends: ['tiRangeSleeve', 'tiMotor'] });
I('tiOutput', 'Rear output shaft', 'ti_output', 'Drives the rear driveshaft, in 2WD and in 4WD.', { on: ['tiBearings'] });
I('tiFrontSleeve', 'Front drive sleeve', 'ti_front_sleeve ti_front_hub', 'Slides back in 4WD and locks the sprocket to the output shaft.', { on: ['tiOutput'] });
I('tiSynchro', 'Synchronizer ring', 'ti_synchro', 'Rubs the sprocket up to the speed of the shaft before the sleeve engages. That is why you can switch to 4H while you drive.', { on: ['tiFrontSleeve'] });
I('tiFrontFork', 'Front drive fork', 'ti_front_fork', 'Moves the front drive sleeve.', { ends: ['tiFrontSleeve', 'tiMotor'] });
I('tiSprocket', 'Drive sprocket', 'ti_sprocket', 'Runs free on the output shaft in 2WD. In 4WD it pulls the chain.', { around: ['tiOutput'] });
I('tiChain', 'Chain', 'ti_chain ti_link_a ti_link_b', 'Brings the drive down to the front output shaft. In 2WD it stands still.', { around: ['tiSprocket', 'tiFrontOutput'] });
I('tiFrontOutput', 'Front output shaft', 'ti_front_output ti_front_flange', 'Drives the front driveshaft.', { twin: 'transferFlangeFront', on: ['tiBearings'] });
I('tiRearFlange', 'Rear output flange', 'ti_rear_flange', 'The rear driveshaft bolts to it.', { twin: 'transferFlangeRear', on: ['tiOutput'] });
I('tiPump', 'Oil pump', 'ti_pump ti_pump_ring ti_pump_plate', 'Turns with the rear output shaft and lifts oil to the gears and bearings above it.', { on: ['tiCaseRear'], around: ['tiOutput'] });
I('tiBearings', 'Bearings', 'ti_bearings', 'Carry the input shaft and both output shafts.', { on: ['tiCaseFront', 'tiCaseRear'] });
I('tiSeals', 'Output shaft seals', 'ti_seals', 'Keep the oil in where the driveshafts join. If a flange is wet, look here first.', { on: ['tiCaseFront', 'tiCaseRear'], around: ['tiFrontOutput', 'tiRearFlange'] });
I('tiMagnet', 'Magnet', 'ti_magnet', 'Catches metal dust from the oil.', { on: ['tiCaseRear'] });
I('tiMotor', 'Transfer case motor', 'ti_motor', 'Moves the two forks when you turn the 4WD knob.', { twin: 'transferActuator', on: ['tiCaseRear'] });
I('tiPlugs', 'Fill and drain plug', 'ti_plugs', 'Oil goes in at the upper one until it runs out again.', { twin: 'transferFill', on: ['tiCaseRear'] });

// ---------------- front differential
file = 'frontIn'; const ratio = { specs: [['Teeth', '43 to 11'], ['Ratio', '3.909 to 1']] };
I('fiHousing', 'Front differential housing', 'fx_housing', 'Holds the pinion and the driver’s side of the differential.', { twin: 'frontDiff' });
I('fiTube', 'Front axle tube', 'fx_tube', 'Closes the housing on the passenger’s side and carries the long shaft there.', { twin: 'frontDiffTube', on: ['fiHousing'] });
I('fiPinion', 'Drive pinion', 'fx_pinion', 'The front driveshaft turns it, and it turns the ring gear.', { on: ['fiPinionBearings'], ...ratio });
I('fiFlange', 'Driveshaft flange', 'fx_flange', 'The front driveshaft bolts to it.', { twin: 'frontDiffFlange', on: ['fiPinion'] });
I('fiRing', 'Ring gear', 'fx_ring fx_ring_bolts', 'Turns the drive to the side and slows it down 3.9 times. It is bolted to the differential case.', { on: ['fiCase'], ...ratio });
I('fiCase', 'Differential case', 'fx_case', 'Turns with the ring gear and takes the spider gears around.', { on: ['fiBearings'] });
I('fiSpiders', 'Spider gears', 'fx_spider fx_cross', 'Push both side gears with the same force. When one wheel has a longer way, they turn on their pin and let it run ahead.', { on: ['fiCase'] });
I('fiSideL', 'Side gear, driver’s side', 'fx_side_l', 'Turns the shaft to the left front wheel.', { on: ['fiStub'] });
I('fiSideR', 'Side gear, passenger’s side', 'fx_side_r', 'Turns the long shaft on the passenger’s side.', { on: ['fiShaftIn'] });
I('fiStub', 'Shaft, driver’s side', 'fx_stub', 'The left front axle shaft sits on it. It always turns with the wheel.', { on: ['fiBearings'] });
I('fiShaftIn', 'Inner shaft, passenger’s side', 'fx_shaft_in', 'Ends at the disconnect sleeve. In 2WD it runs backward and moves nothing.');
I('fiShaftOut', 'Outer shaft, passenger’s side', 'fx_shaft_out', 'Turns with the right front wheel. In 4WD the sleeve joins it to the inner shaft.', { on: ['fiBearings'] });
I('fiSleeve', 'Disconnect sleeve', 'fx_sleeve', 'Joins the inner and the outer shaft in 4WD. In 2WD it is open, so ring gear, driveshaft and chain can stand still. Toyota calls it A.D.D.', { on: ['fiShaftOut'] });
I('fiFork', 'Sleeve fork', 'fx_fork', 'Moves the disconnect sleeve.', { ends: ['fiSleeve', 'fiMotor'] });
I('fiMotor', 'Front axle motor', 'fx_motor', 'Moves the fork when you switch to 4WD.', { twin: 'frontAxleActuator', on: ['fiTube'] });
I('fiBearings', 'Side bearings', 'fx_bearings', 'Carry the differential case and the outer shaft.', { on: ['fiHousing', 'fiTube'] });
I('fiPinionBearings', 'Pinion bearings', 'fx_pinion_bearings', 'Two tapered roller bearings. Worn ones whine or growl at speed.', { on: ['fiHousing'] });
I('fiPinionSeal', 'Pinion seal', 'fx_seal', 'Keeps the oil in where the driveshaft joins.', { on: ['fiHousing'], around: ['fiFlange'] });
I('fiSeals', 'Axle shaft seals', 'fx_shaft_seals', 'Oil around the inner end of a front axle shaft means that one of them leaks.', { on: ['fiHousing', 'fiTube'], around: ['fiStub', 'fiShaftOut'] });
I('fiPlugs', 'Fill and drain plug', 'fx_plugs', 'Reached from the driver’s side. Open the upper one first.', { twin: 'frontDiffFill', on: ['fiHousing'] });

// ---------------- rear differential with its locker: BD22AN
file = 'rearIn';
I('riHousing', 'Rear axle housing', 'rx_axle', 'Holds the oil and carries the truck. Its two tubes lead to the wheels.', { twin: 'rearAxle' });
I('riCarrier', 'Differential carrier', 'rx_carrier', 'Holds the pinion, the ring gear and the case. It comes out toward the front with all of them in it.', { twin: 'rearDiffCarrier', on: ['riHousing'] });
I('riPinion', 'Drive pinion', 'rx_pinion', 'The rear driveshaft turns it, and it turns the ring gear.', { on: ['riPinionBearings'], ...ratio });
I('riFlange', 'Driveshaft flange', 'rx_flange', 'The rear driveshaft bolts to it.', { twin: 'rearDiffFlange', on: ['riPinion'] });
I('riRing', 'Ring gear', 'rx_ring rx_ring_bolts', 'Turns the drive to the side and slows it down 3.9 times.', { on: ['riCase'], specs: [...ratio.specs, ['Size', '8.75 in']] });
I('riCase', 'Differential case', 'rx_case', 'Turns with the ring gear and takes the spider gears around.', { on: ['riBearings'] });
I('riSpiders', 'Spider gears', 'rx_spider rx_cross', 'Push both side gears with the same force. When one wheel has a longer way, they turn on their pins and let it run ahead.', { on: ['riCase'] });
I('riSideL', 'Side gear, driver’s side', 'rx_side_l', 'Turns the left axle shaft.', { on: ['riShafts'] });
I('riSideR', 'Side gear, passenger’s side', 'rx_side_r', 'Turns the right axle shaft. The teeth on its back are for the locker.', { on: ['riShafts'] });
I('riShafts', 'Axle shafts', 'rx_shaft_l rx_shaft_r', 'Lead to the rear wheels.', { on: ['riHousing'] });
I('riCoil', 'Locker coil', 'rx_coil', 'An electromagnet that stands still. Switched on, it drags on the cam ring. The truck allows that only in 4L.', { on: ['riCarrier'], ends: ['riWiring'] });
I('riCam', 'Locker cam ring', 'rx_cam', 'Turns with the case. While the coil drags on it, its slopes push the lock ring sideways.', { on: ['riCase'] });
I('riLock', 'Lock ring', 'rx_lock', 'Its teeth grip the side gear and lock it to the case. Then both rear wheels turn at the same speed.', { on: ['riCase'] });
I('riWiring', 'Locker wiring', 'rx_wiring', 'The plug of the coil, and the switch that tells the dash when the locker is in.', { twin: 'rearLockerWiring', on: ['riCarrier'] });
I('riBearings', 'Side bearings', 'rx_bearings', 'Carry the differential case.', { on: ['riCarrier'] });
I('riPinionBearings', 'Pinion bearings', 'rx_pinion_bearings', 'Two tapered roller bearings. Worn ones whine or growl at speed.', { on: ['riCarrier'] });
I('riSeal', 'Pinion seal', 'rx_seal', 'Keeps the oil in where the driveshaft joins. Oil thrown around under the bed can come from here.', { on: ['riCarrier'], around: ['riFlange'] });
I('riPlugs', 'Fill and drain plug', 'rx_plugs', 'Open the upper one first, on the back of the housing.', { twin: 'rearDiffFill', on: ['riHousing'] });

// ---------------- the whole drivetrain on the truck, made of copies
file = 'driveIn';
I('diTransfer', 'Transfer case', 'dr_transfer_case', 'Sends the drive to the rear, and in 4WD to the front too.', { twin: 'transferCase' });
I('diFrontDiff', 'Front differential', 'dr_front_diff', 'Splits the drive between the front wheels.', { twin: 'frontDiff' });
I('diRearAxle', 'Rear axle and differential', 'dr_rear_axle dr_rear_carrier', 'Splits the drive between the rear wheels. The locker can join them.', { twin: 'rearAxle' });
I('diFrontShaft', 'Front driveshaft', 'dr_front_shaft', 'Turns only in 4WD.', { twin: 'frontDriveshaft', ends: ['diTransfer', 'diFrontDiff'] });
I('diRearShaft', 'Rear driveshaft', 'dr_rear_shaft dr_rear_shaft_2 dr_center_bearing', 'Two pieces with a bearing in the middle.', { twin: 'rearDriveshaft', ends: ['diTransfer', 'diRearAxle'] });
I('diCv', 'Front axle shafts', 'dr_cv dr_cv_r', 'Turn the front wheels. Their joints let the wheels steer and move up and down.', { twin: 'cvShaft', ends: ['diFrontDiff', 'diWheelFL', 'diWheelFR'] });
I('diWheelFL', 'Front left wheel', 'dr_wheel_fl', 'Driver’s side.', { twin: 'wheelFront' });
I('diWheelFR', 'Front right wheel', 'dr_wheel_fr', 'Passenger’s side.', { twin: 'wheelFront' });
I('diWheelRL', 'Rear left wheel', 'dr_wheel_rl', 'Driver’s side.', { twin: 'wheelRear', on: ['diRearAxle'] });
I('diWheelRR', 'Rear right wheel', 'dr_wheel_rr', 'Passenger’s side.', { twin: 'wheelRear', on: ['diRearAxle'] });

// ---------------- power steering: a vane pump, and a rack with a turning valve
file = 'steerIn';
I('siReservoir', 'Power steering reservoir', 'si_reservoir si_fluid', 'Holds the fluid. All of it passes through here again and again, and air bubbles rise out of it.', { twin: 'psReservoir' });
I('siCap', 'Power steering cap', 'si_cap', 'Closes the reservoir and lets it breathe.', { twin: 'psCap', on: ['siReservoir'] });
I('siSupply', 'Power steering supply hose', 'si_supply', 'Leads the fluid down to the pump. The pump draws on it, so a loose clamp here can let air in as well as fluid out.', { twin: 'psSupplyHose', ends: ['siReservoir', 'siPumpBody'] });
I('siPressure', 'Power steering pressure hose', 'si_pressure', 'The only hose under high pressure. Its rubber part gives a little and takes up the pulses of the pump.', { twin: 'psPressureHose', ends: ['siUnion', 'siHousing'] });
I('siReturn', 'Power steering return hose', 'si_return', 'Brings the fluid back to the reservoir, with hardly any pressure.', { twin: 'psReturnHose', ends: ['siHousing', 'siReservoir'] });
I('siPumpBody', 'Power steering pump', 'si_pump_body si_pump_lid', 'The housing of the pump. The fluid comes in at the top, runs into the ring from both sides and leaves through the flow control valve.', { twin: 'psPump' });
I('siPumpPulley', 'Power steering pump pulley', 'si_pump_pulley', 'The belt turns it whenever the engine runs.', { twin: 'psPumpPulley', on: ['siPumpShaft'] });
I('siPumpShaft', 'Pump shaft', 'si_pump_shaft', 'Turns the rotor.', { on: ['siPumpBearing'] });
I('siRotor', 'Pump rotor', 'si_pump_rotor', 'Turns inside the cam ring and carries the vanes in its slots.', { on: ['siPumpShaft'], around: ['siCamRing'] });
I('siVanes', 'Pump vanes', 'si_vane', 'Thin steel plates that slide in the slots of the rotor. They are thrown outward against the ring and push the fluid along in front of them.', { on: ['siRotor'] });
I('siCamRing', 'Cam ring', 'si_pump_ring', 'Its hole is slightly oval. So the gaps between the vanes grow and shrink twice in every turn: growing, they draw fluid in, shrinking, they press it out.', { on: ['siPumpBody'] });
I('siSidePlate', 'Side plate', 'si_pump_plate', 'Closes the ring from the side. Its openings let the fluid in and out.', { on: ['siPumpBody'] });
I('siFlowValve', 'Flow control valve', 'si_flow_valve', 'A small piston and a spring behind the hose fitting. When the engine turns fast, it lets the surplus go round inside the pump. It also opens when the pressure gets too high.', { on: ['siPumpBody'] });
I('siPumpBearing', 'Pump bearing', 'si_pump_bearing', 'Carries the shaft against the pull of the belt.', { on: ['siPumpBody'] });
I('siPumpSeal', 'Pump shaft seal', 'si_pump_seal', 'Keeps the fluid in where the shaft comes out. When it leaks, the back of the pulley gets wet and the belt throws the fluid around.', { on: ['siPumpBody'], around: ['siPumpShaft'] });
I('siPumpRing', 'Pump housing O-ring', 'si_pump_oring', 'Seals the rear half of the pump against the front half.', { on: ['siPumpBody'] });
I('siUnion', 'Pressure hose union bolt', 'si_union', 'The hollow bolt that joins the pressure hose to the pump. A gasket on each side of the hose keeps it tight. They are used once.', { twin: 'psPressureUnion', holds: ['siPressure'] });
I('siHousing', 'Steering gear housing', 'si_housing', 'One long casting: a cylinder on the passenger’s side, the pinion with the valve on the driver’s side.', { twin: 'steeringGear' });
I('siRack', 'Rack', 'si_rack', 'A steel bar with teeth. The pinion moves it to the side, the fluid helps, and its ends push and pull the wheels.', { on: ['siHousing'] });
I('siPiston', 'Piston', 'si_piston', 'Sits firmly on the rack, inside the cylinder. The fluid presses on one of its sides, and a ring keeps it from slipping past.', { on: ['siRack'] });
I('siSealIn', 'Cylinder seal, driver’s side', 'si_seal_in', 'Keeps the pressure out of the room with the teeth. When it wears, fluid creeps along the rack into the driver’s side boot.', { on: ['siHousing'], around: ['siRack'] });
I('siSealOut', 'Cylinder seal, passenger’s side', 'si_seal_out', 'Closes the other end of the cylinder. When it wears, fluid creeps along the rack into the passenger’s side boot.', { on: ['siBushing'], around: ['siRack'] });
I('siBushing', 'End bushing', 'si_bushing', 'Carries the passenger’s end of the rack and holds the seal behind it.', { on: ['siHousing'], around: ['siRack'] });
I('siPinion', 'Pinion', 'si_pinion', 'The small gear that your steering wheel turns. It moves the rack even when the pump doesn’t help.', { on: ['siValveBearings'] });
I('siTorsion', 'Torsion bar', 'si_torsion', 'A thin spring of steel between the steering shaft and the pinion. The harder you turn, the more it twists, and that opens the valve.', { ends: ['siValveRotor', 'siPinion'] });
I('siValveRotor', 'Input shaft of the valve', 'si_valve_rotor', 'Turns with the steering wheel. Its lower end has grooves and is the inner half of the valve.', { ends: ['siTorsion'] });
I('siValveSleeve', 'Valve sleeve', 'si_valve_sleeve', 'The outer half of the valve. It turns with the pinion. When the shaft inside it runs a few degrees ahead, one side of the piston gets pressure and the other one can drain.', { on: ['siPinion'], around: ['siValveRotor'] });
I('siValveSeal', 'Upper seal of the valve', 'si_valve_seal', 'Keeps the fluid in where the steering shaft goes in. When it leaks, the housing is wet from the top down.', { on: ['siHousing'], around: ['siValveRotor'] });
I('siValveBearings', 'Bearings of the valve', 'si_valve_bearings', 'Carry the pinion at the bottom and the valve at the top.', { on: ['siHousing'] });
I('siGuide', 'Rack guide', 'si_guide si_guide_cap', 'A spring presses it against the back of the rack, so there is no play between the teeth. The cap sets how hard.', { on: ['siHousing'], around: ['siRack'] });
I('siClamps', 'Hose clamps', 'si_clamps', 'Spring clamps on the hoses to and from the reservoir. The one at the pump is a known place for leaks on this truck.', { holds: ['siSupply', 'siReturn'] });
I('siFittings', 'Pipe fittings', 'si_fittings', 'Flare nuts where the pipes and hoses join the steering gear.', { holds: ['siPipes', 'siPressure', 'siReturn'] });
I('siPipes', 'Steering gear pipes', 'si_pipe_r si_pipe_l', 'Two pipes from the valve to the two ends of the cylinder. Each one brings pressure in one direction and takes fluid back in the other.', { twin: 'steeringGearPipes', ends: ['siValveSleeve', 'siHousing'] });
I('siTieRods', 'Tie rods', 'si_tie_l si_tie_r', 'Ball joints on the ends of the rack, and the rods that turn the wheels.', { twin: 'tieRod', on: ['siRack'] });
I('siBoots', 'Steering gear boots', 'si_boot_l si_boot_r si_boot_clamps', 'Keep water and dirt off the rack. They have no fluid in them. If you find some, a seal behind them leaks.', { twin: 'rackBoot', on: ['siHousing'] });

export const files = { engineIn: { name: 'the inside of the engine', area: 'engineIn', model: 'model/engineIn.glb.txt' }, transIn: { name: 'the inside of the transmission', area: 'transIn', model: 'model/transIn.glb.txt' },
  transferIn: { name: 'the inside of the transfer case', area: 'transferIn', model: 'model/transferIn.glb.txt' }, frontIn: { name: 'the inside of the front differential', area: 'frontIn', model: 'model/frontIn.glb.txt' }, rearIn: { name: 'the inside of the rear differential', area: 'rearIn', model: 'model/rearIn.glb.txt' },
  driveIn: { name: 'the drivetrain', area: 'driveIn', needs: ['chassis', 'wheels'] }, steerIn: { name: 'the inside of the power steering', area: 'steerIn', model: 'model/steerIn.glb.txt' } }; // needs: no file of its own, made of copies of what is in these
export const areas = {
  engineIn: { name: 'Inside the engine', view: { from: [14, 14, 18], at: [0, 8, 1], wide: true }, light: { at: [0, 8, 1], turn: 0, reach: 11 } },
  transIn: { name: 'Inside the transmission', view: { from: [16, 12, -2], at: [0, 5.5, -5.5], wide: true }, light: { at: [0, 6, -5], turn: 0, reach: 11 } },
  driveIn: { name: 'The drivetrain', view: { from: [22, 16, 10], at: [0, 4, -17], wide: true }, light: { at: [0, 4, -17], turn: 0, reach: 24 } },
  transferIn: { name: 'Inside the transfer case', view: { from: [8, 14, -6], at: [1, 5, -10.5], wide: true }, light: { at: [1, 5, -10.5], turn: 0, reach: 8 } },
  frontIn: { name: 'Inside the front differential', view: { from: [4, 14, -8], at: [0, 4, -1], wide: true }, light: { at: [0, 4, -1], turn: 0, reach: 8 } },
  rearIn: { name: 'Inside the rear differential', view: { from: [5, 14, -28], at: [0, 4, -35], wide: true }, light: { at: [0, 4, -35], turn: 0, reach: 8 } },
  steerIn: { name: 'Inside the power steering', view: { from: [2, 10, 24], at: [0, 6, 3], wide: true }, light: { at: [0, 6, 3], turn: 0, reach: 9 } },
};
// the first cylinder, cut through the middle of its front valves. What lies in front of it is left out
const first = { cut: .427, speed: .16, from: [.08, .14, 1], near: [-1.15, 2.05, -2.3, 2], off: ['inTimingChain', 'inCamChains', 'inVvtIn', 'inVvtEx', 'inCrankGear', 'inIdler', 'inChainGuides', 'inChainArm', 'inTensioner', 'inCamTensioners', 'inPulley', 'inWaterPump', 'inOilPump', 'inActuators', 'inFrontSeal', 'inTimingCover', 'inFilterHousing', 'inFilter', 'inThermostat', 'inWaterOutlet'] };
// flow: what can be shown running through it, names: what gets a name first while it is exploded, fromOut: where the camera looks from then, in a tall and in a wide picture
// tour: one stop after the other. cut, clear, out: how far it is cut away, how many layers are see-through, how far it is taken apart. fit: what has to be in the picture, lit: what lights up, names: what gets a name
// the tabs of the view inside. of: the parts outside that lead there, from: where the camera looks from first, open: how far it is cut then, speed: how fast it turns at most, in degrees a second, note: what is estimated
// corner: where the button for the tour sits, if its usual place at the right would cover something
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
  drive: { name: '4WD', corner: 'left', speed: 1080, start: 'power', flow: { power: 'Power' },
    // what each choice does, in words. The wheels work it out for themselves, see app/js/drive.js
    ways: { straight: 'Straight', turn: 'Turning', air: 'Wheels in the air' },
    says: {
      straight: { '2H': 'Only the rear wheels drive. The chain and the front driveshaft stand still, because the front axle is open on the passenger’s side.', '4H': 'The transfer case locks the two driveshafts together, so both axles drive.', '4L': 'As in 4H, but through the low gears: the wheels turn 2.57 times slower, with 2.57 times the force.', lock: 'Low range, and both rear wheels locked together. This is the most pull the truck has.' },
      turn: { '2H': 'The outer wheels have a longer way. The spider gears in the rear differential let the right one run ahead.', '4H': 'The front wheels have a longer way than the rear ones, but both driveshafts turn at the same speed. Loose ground lets the tires slip a little. On dry pavement everything binds up, so use 2H there.', '4L': 'The front wheels have a longer way than the rear ones, but both driveshafts turn at the same speed. Loose ground lets the tires slip a little. Don’t use it on dry pavement.', lock: 'Both rear wheels are forced to the same speed, so the truck pushes straight ahead. Switch the locker off to turn.' },
      air: { '2H': 'The left rear wheel has no grip and takes all of the motion. The truck stands still.', '4H': 'The left rear and the right front wheel have no grip. Each one takes all of the motion of its axle, and the truck stands still.', '4L': 'The left rear and the right front wheel have no grip. Each one takes all of the motion of its axle, and the truck stands still. Try the rear locker.', lock: 'The locker turns both rear wheels together. The one on the ground drives, and the truck moves.' },
    },
    units: {
      driveIn: { short: 'Truck', name: '4WD', of: [], from: [[.42, .74, .62], [.72, .58, .42]], groups: [['Drivetrain', ['diTransfer', 'diFrontShaft', 'diRearShaft', 'diFrontDiff', 'diRearAxle', 'diCv']], ['Wheels', ['diWheelFL', 'diWheelFR', 'diWheelRL', 'diWheelRR']]], note: 'The speeds of the wheels follow from the gears and from a turn about 43 ft wide. Traction control, which brakes a wheel that spins, is not shown.' },
      transferIn: { short: 'Transfer case', name: 'Transfer case', of: ['transferCase', 'transferActuator', 'transferFlangeFront', 'transferFlangeRear'], from: [.5, .95, .55], open: .5, fromOut: [[.5, .62, .6], [.72, .5, .5]],
        names: ['tiChain', 'tiPlanets', 'tiInput', 'tiRing', 'tiOutput', 'tiCaseFront', 'tiCaseRear', 'tiRangeSleeve', 'tiFrontSleeve', 'tiSprocket', 'tiFrontOutput', 'tiCarrier', 'tiMotor', 'tiPump', 'tiRangeFork', 'tiFrontFork', 'tiSynchro', 'tiRearFlange', 'tiSeals', 'tiMagnet'],
        groups: [['High and low', ['tiInput', 'tiPlanets', 'tiCarrier', 'tiRing', 'tiRangeSleeve', 'tiRangeFork']], ['Drive to the front', ['tiFrontSleeve', 'tiSynchro', 'tiFrontFork', 'tiSprocket', 'tiChain', 'tiFrontOutput']], ['Drive to the rear', ['tiOutput', 'tiRearFlange']], ['Oil, bearings and seals', ['tiPump', 'tiBearings', 'tiSeals', 'tiMagnet', 'tiPlugs']], ['Housings', ['tiCaseFront', 'tiCaseRear', 'tiMotor']]],
        note: 'The low range of 2.57 to 1 is the published one, and so is the order of the parts. Tooth counts, the chain and all shapes are estimated.' },
      frontIn: { short: 'Front', name: 'Front differential', of: ['frontDiff', 'frontDiffTube', 'frontAxleActuator', 'frontDiffFlange'], from: [-.3, 1, -.5], open: .5, fromOut: [[-.45, .6, -.65], [-.35, .55, -.76]],
        names: ['fiRing', 'fiPinion', 'fiSpiders', 'fiCase', 'fiSleeve', 'fiHousing', 'fiTube', 'fiShaftIn', 'fiShaftOut', 'fiStub', 'fiMotor', 'fiSideL', 'fiSideR', 'fiFlange', 'fiPinionBearings', 'fiFork', 'fiBearings', 'fiSeals', 'fiPinionSeal', 'fiPlugs'],
        groups: [['Gears', ['fiPinion', 'fiRing', 'fiCase', 'fiSpiders', 'fiSideL', 'fiSideR']], ['Shafts and disconnect', ['fiStub', 'fiShaftIn', 'fiShaftOut', 'fiSleeve', 'fiFork', 'fiMotor', 'fiFlange']], ['Bearings and seals', ['fiBearings', 'fiPinionBearings', 'fiPinionSeal', 'fiSeals']], ['Housings', ['fiHousing', 'fiTube', 'fiPlugs']]],
        note: 'Ring gear and pinion have their real tooth counts. The other gears and all shapes are estimated.' },
      rearIn: { short: 'Rear', name: 'Rear differential', of: ['rearAxle', 'rearDiffCarrier', 'rearDiffFlange', 'rearLockerWiring'], from: [.3, 1, .5], open: .5, fromOut: [[.45, .6, .65], [.35, .55, .76]],
        names: ['riRing', 'riPinion', 'riSpiders', 'riCase', 'riLock', 'riCoil', 'riCam', 'riCarrier', 'riHousing', 'riShafts', 'riSideL', 'riSideR', 'riFlange', 'riPinionBearings', 'riBearings', 'riSeal', 'riWiring', 'riPlugs'],
        groups: [['Gears', ['riPinion', 'riRing', 'riCase', 'riSpiders', 'riSideL', 'riSideR']], ['Locker', ['riCoil', 'riCam', 'riLock', 'riWiring']], ['Shafts, bearings and seals', ['riShafts', 'riFlange', 'riBearings', 'riPinionBearings', 'riSeal']], ['Housings', ['riCarrier', 'riHousing', 'riPlugs']]],
        note: 'Ring gear and pinion have their real tooth counts, and the locker works the way Toyota’s parts lists show it. The other gears, the side that the locker sits on, and all shapes are estimated.' },
    },
    tour: [
      { in: 'driveIn', title: 'From the transmission to the wheels', text: 'The transfer case sits behind the transmission and turns two driveshafts. Each one ends at a differential, which splits the drive between two wheels.', road: { range: '4H' }, flow: 'power', speed: .35, from: [[.42, .74, .62], [.72, .58, .42]], names: ['diTransfer', 'diFrontDiff', 'diRearAxle', 'diFrontShaft', 'diRearShaft'] },
      { in: 'transferIn', title: '2H, for the road', text: 'A sleeve joins the input shaft straight to the rear output shaft. The sprocket for the chain runs free, so nothing goes to the front.', road: {}, cut: .5, flow: 'power', from: [.35, 1, .3], names: ['tiInput', 'tiRangeSleeve', 'tiOutput', 'tiSprocket', 'tiFrontOutput'] },
      { in: 'transferIn', title: '4H, the chain joins in', text: 'The front drive sleeve slides back and locks the sprocket to the shaft. A synchronizer brings both to the same speed first, so you can switch while you drive.', road: { range: '4H' }, cut: .5, flow: 'power', from: [.35, 1, .3], names: ['tiFrontSleeve', 'tiSynchro', 'tiChain', 'tiFrontOutput'] },
      { in: 'transferIn', title: '4L, slow and strong', text: 'The other sleeve slides back to the carrier of the planetary gears. Everything behind it now turns 2.57 times slower, with 2.57 times the force. There is no synchronizer here, so stop first.', road: { range: '4L' }, cut: .5, flow: 'power', speed: .4, from: [.2, 1, .35], fit: ['tiCarrier', 'tiRangeSleeve', 'tiRing'], names: ['tiPlanets', 'tiCarrier', 'tiRangeSleeve', 'tiRing'] },
      { in: 'frontIn', title: 'Why the front rests in 2H', text: 'The wheels still turn both shafts of the front axle. But a sleeve in the right one is open. So the left side gear only turns the right one backward, and the ring gear and the driveshaft stand still.', road: {}, cut: .5, speed: .45, from: [-.12, 1, -.32], names: ['fiSleeve', 'fiRing', 'fiSideL', 'fiSideR', 'fiShaftIn'] },
      { in: 'frontIn', title: 'The front axle joins in', text: 'In 4WD a small motor slides the sleeve over the joint. Now both front wheels are tied to the differential and get their share.', road: { range: '4H' }, cut: .5, flow: 'power', speed: .45, from: [-.12, 1, -.32], names: ['fiSleeve', 'fiMotor', 'fiRing', 'fiPinion'] },
      { in: 'rearIn', title: 'Around the corner', text: 'The pinion has 11 teeth, the ring gear 43. So the drive turns to the side, 3.9 times slower than the driveshaft and with 3.9 times the force.', road: {}, cut: 1, speed: .45, from: [-.6, .5, .62], fit: ['riRing', 'riPinion'], lit: ['riPinion'], off: ['riHousing', 'riCarrier', 'riWiring', 'riPlugs'], names: ['riRing', 'riPinion', 'riCase', 'riShafts'] },
      { in: 'rearIn', title: 'What a differential is for', text: 'In a turn the outer wheel has a longer way than the inner one. The spider gears turn on their pins and let it run ahead, while both wheels still get the same force.', road: { way: 'turn' }, cut: .5, flow: 'power', speed: .6, from: [.1, 1, .35], fit: ['riCase', 'riSpiders'], lit: ['riSpiders'], names: ['riSpiders', 'riSideL', 'riSideR', 'riCase'] },
      { in: 'rearIn', title: 'Where it fails', text: 'With one wheel in the air, the spider gears just roll around on the side that stands. The other wheel spins with all of the motion, and the truck goes nowhere.', road: { range: '4L', way: 'air' }, cut: .5, flow: 'power', speed: .75, from: [.1, 1, .35], fit: ['riCase', 'riSpiders', 'riRing'], names: ['riSpiders', 'riSideL', 'riSideR'] },
      { in: 'rearIn', title: 'The rear locker', text: 'In 4L you can switch it on. A coil drags on the cam ring, whose slopes push the lock ring into the side gear. Now both wheels turn together, and the one with grip pulls the truck out.', road: { range: '4L', way: 'air', lock: true }, cut: .5, flow: 'power', speed: .75, from: [-.2, 1, .32], fit: ['riCoil', 'riCam', 'riLock', 'riSideR', 'riSpiders'], lit: ['riLock'], names: ['riCoil', 'riCam', 'riLock', 'riSideR'] },
      { in: 'rearIn', title: 'Everything in its order', text: 'The whole differential comes out of the axle toward the front, with the axle shafts pulled first. Press Finish, choose Exploded, and put it back together with the slider.', road: {}, out: 1, speed: .3, from: [[.45, .6, .65], [.35, .55, .76]] },
    ] },
  steerIn: { name: 'Steering', of: ['steeringGear', 'psPump', 'psPumpPulley', 'steeringGearPipes', 'rackBoot'], from: [[.16, .5, -1], [.12, .32, -1]], fromOut: [[.62, .5, -.8], [.5, .36, -.85]], open: .5, mode: 'xray', corner: 'left', speed: 900, start: 'fluid', flow: { fluid: 'Fluid', leak: 'Places that leak' },
    says: {
      off: 'The engine is off and the pump stands still. The pinion still moves the rack, but all of the force has to come from your arms.',
      still: 'You hold the wheel still. The valve is open in the middle, and the fluid runs straight back to the reservoir with hardly any pressure.',
      left: 'You turn left. The valve sends pressure, in red, to the passenger’s side of the piston, which pushes the rack to the driver’s side. The other side drains, in blue.',
      right: 'You turn right. The valve sends pressure, in red, to the driver’s side of the piston, which pushes the rack to the passenger’s side. The other side drains, in blue.',
    },
    marks: { leak: ['siSealOut', 'siSealIn', 'siValveSeal', 'siPumpSeal', 'siUnion', 'siClamps', 'siFittings', 'siPumpRing'] }, // lit and named while that flow is on show
    names: ['siRack', 'siPiston', 'siHousing', 'siPumpBody', 'siRotor', 'siCamRing', 'siPumpPulley', 'siReservoir', 'siPinion', 'siValveSleeve', 'siValveRotor', 'siTorsion', 'siSealIn', 'siSealOut', 'siBushing', 'siTieRods', 'siBoots', 'siGuide', 'siPipes', 'siPumpShaft', 'siSidePlate', 'siFlowValve', 'siUnion', 'siPressure', 'siReturn', 'siSupply', 'siPumpSeal', 'siPumpBearing', 'siPumpRing', 'siValveSeal', 'siValveBearings', 'siVanes', 'siCap', 'siClamps', 'siFittings'],
    groups: [['Pump', ['siPumpBody', 'siPumpPulley', 'siPumpShaft', 'siRotor', 'siVanes', 'siCamRing', 'siSidePlate', 'siFlowValve', 'siPumpBearing']], ['Valve', ['siValveRotor', 'siTorsion', 'siValveSleeve', 'siPinion', 'siValveBearings']], ['Rack and piston', ['siRack', 'siPiston', 'siHousing', 'siBushing', 'siGuide', 'siTieRods', 'siBoots']], ['Hoses and pipes', ['siReservoir', 'siCap', 'siSupply', 'siPressure', 'siReturn', 'siPipes']], ['Places that leak', ['siSealOut', 'siSealIn', 'siValveSeal', 'siPumpSeal', 'siUnion', 'siClamps', 'siFittings', 'siPumpRing']]],
    tour: [
      { title: 'Round and round', text: 'You look at it from the driver’s seat, so left is left. The pump on the engine pushes fluid down to the steering gear, and the fluid comes back up to the reservoir. This goes on all the time while the engine runs.', helm: {}, clear: 2, flow: 'fluid', from: [[.16, .5, -1], [.12, .32, -1]], names: ['siReservoir', 'siPumpBody', 'siPressure', 'siReturn', 'siHousing'] },
      { title: 'The pump', text: 'The belt turns the rotor. Its vanes slide along a ring with an oval hole, so the gaps between them grow and shrink twice in every turn. Growing, they draw fluid in. Shrinking, they press it out.', helm: {}, cut: .5, flow: 'fluid', speed: .17, from: [.3, .2, -1], near: [-2.17, 7.75, 2.75, .62], names: ['siRotor', 'siVanes', 'siCamRing'] },
      { title: 'Never too much', text: 'The faster the engine runs, the more the pump delivers. A small piston with a spring, right behind the hose fitting, lets the surplus go around in a circle. So the steering feels the same at any speed.', helm: {}, clear: 1, speed: .3, from: [-.35, .35, -1], near: [-2.45, 8.05, 2.95, .62], lit: ['siFlowValve'], names: ['siFlowValve', 'siUnion', 'siPumpBearing'] },
      { title: 'The valve feels your hand', text: 'Only a thin bar joins the steering shaft to the pinion. When you turn the wheel, it twists by a few degrees. The shaft then runs a little ahead of the sleeve around it, and that opens the valve to one side.', helm: { sweep: true }, clear: 3, from: [.25, .2, -1], near: [2.3, 4.62, 2.3, .85], lit: ['siTorsion'], names: ['siTorsion', 'siValveSleeve', 'siPinion', 'siValveRotor'] },
      { title: 'Turning', text: 'The valve sends the pressure, in red, to one side of the cylinder and lets the other side drain, in blue. The piston between them sits firmly on the rack and pushes it along. Your hands only add the rest.', helm: { sweep: true }, clear: 2, flow: 'fluid', from: [.1, .3, -1], fit: ['siPipes', 'siPinion', 'siPiston'], names: ['siRack', 'siPinion', 'siPipes'] },
      { title: 'Without the engine', text: 'The pump stands still, but the pinion still sits right in the teeth of the rack. You can always steer. It just takes all of the force from your arms, most of all at low speed.', helm: { to: .5 }, cut: .5, speed: 0, from: [.2, .25, -1], near: [2.3, 4.05, 2.6, .95], lit: ['siPinion'], names: ['siPinion', 'siRack', 'siGuide'] },
      { title: 'The seals of the rack', text: 'A seal at each end of the cylinder holds back the full pressure. This is the one on the passenger’s side. On these trucks they are known to leak. The fluid creeps along the rack into the rubber boot.', helm: {}, cut: .5, flow: 'leak', from: [-.1, .16, -1], near: [-2.95, 3.95, 2.72, 1.45], lit: ['siSealOut'], names: ['siSealOut', 'siBushing', 'siBoots'] },
      { title: 'Leaks higher up', text: 'Fluid runs down, so start at the top. Look at the hose clamps, the union bolt with its two gaskets, the shaft seal behind the pulley, the seal on top of the valve and the pipe fittings below it.', helm: {}, clear: 2, flow: 'leak', from: [[.16, .5, -1], [.12, .32, -1]], lit: ['siClamps', 'siUnion', 'siPumpSeal', 'siValveSeal', 'siFittings', 'siPumpRing'], names: ['siClamps', 'siUnion', 'siPumpSeal', 'siValveSeal', 'siFittings', 'siPumpRing'] },
      { title: 'Everything in its order', text: 'Press Finish, choose Exploded, and put it back together with the slider. If your truck loses fluid, open the job “Power steering leak”. It leads you from the wet spot to the cause.', helm: {}, out: 1, speed: .2, from: [[.62, .5, -.8], [.5, .36, -.85]] },
    ],
    note: 'Pump, hoses and steering gear sit where they are on the truck. What is in them is drawn from how Toyota builds such pumps and steering gears. Sizes, teeth and shapes are estimated.' },
};
