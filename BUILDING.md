# How it is built

`app/` is the page. `src/` makes what the page shows: Python modules build every part of the truck, data files describe parts, jobs and the service plan, and tests look at the result.

All commands run in `src/`, after `bash setup.sh` once in the folder above it.

```
python3 export.py                         # the 3D files, about 2 min. "python3 export.py chassis" makes one of them
node data/gen.mjs                         # writes data and 3D files into ../app
node test/check-data.mjs ../app/truck     # must end with "all right"
node test/see.mjs                         # is the part of every step visible? about 15 s
node test/inside.mjs                      # does the view inside turn as it should? about 20 s
W=390 H=760 TOUCH=1 DPR=2 node test/look.mjs /tmp/p 'garage.home()' "garage.guide('oilChange',3)"
```

`look.mjs` writes one picture per piece of code. Useful code: `garage.home()`, `garage.guide(job, step)`, `garage.check(job)`. Jobs with versions are named `job/version`.

# A guide for another truck or car

## Order of work

1. **Start from the vehicle's own records**: the maintenance log, what is due, what is changed on it. Find out the exact version and body, engine and gearbox, color, wheels and modifications before modeling.
2. **Put its name in**: `car` in `src/data/rest.mjs` holds the name, the words the page uses ("truck" or "car"), the size and the sources. `gen.mjs` writes them into the page.
3. **Pick 10 to 16 jobs.** What is due comes first, then regular service. Leave out what a home garage should not do.
4. **Collect the facts, each with its source.** Fluids and amounts for this exact version, torque in both units, part numbers, plug and bolt sizes, jack points, order of steps, warnings. Good sources: the owner's manual, service manual pages, part catalogs, long threads in owners' forums, illustrated DIY guides. Two sources for anything that could break the vehicle or hurt someone. What stays open gets `'check'`, and the page shows "Check on truck" beside it. Never fill a gap with a guess, and never keep a value of the Tacoma.
5. **Collect dimensions**: length, width, height, wheelbase, track, ground clearance, tire size, engine drawings, belt routing. Scale side, front and top photos to them.
6. **Model it**, one module per area, looking at pictures after each part. Start with `dims.py`. Another pickup on a frame can start from this one's frame, axles, springs and driveshafts and change their shapes and places. Body, engine and cab are quicker to write new.
7. **Write the data**: parts, then procedures, then jobs, checks and the service plan.
8. **Check every step in a picture** (see below), then click through the page at phone size.
9. **Write down what is estimated**: shapes that are not from a scan, and steps that nobody has tried.
10. **The view inside comes last, or not at all.** It needs a lot of numbers about one engine and one transmission, and no job depends on it. Until you have them, take it out (see [The view inside](#the-view-inside)), or the page shows the inside of a Tacoma.

## What differs from vehicle to vehicle

- **Jack points and stands**: take them from the manual. Unibody cars have no frame: a wrong point bends the car. `shop.py` holds the poses, `raiseFront`, `raiseRear` and `raiseAll` in `procedures.mjs` the steps.
- **Engine not in front**: move the `bay` area's camera to the back and make `hood` in `rest.mjs` the engine lid with its own hinge. For lids at both ends add the second one as `hood.more`, with the `area` it belongs to. The buttons then say "Open lids".
- **Hybrid or electric**: the engine can start by itself while the vehicle is on. Every job starts with it switched off and the key well away. Leave out anything behind orange cables or a high-voltage label, and say so in the app. The 12-volt battery is often not under the hood.
- **Diesel, manual gearbox, 2WD**: other fluids, filters and jobs. Take out parts and steps that the vehicle doesn't have instead of leaving them unused.
- **Unknown mileage**: `odometer: { miles: 120000, at: '...', about: true }` in `app/mine.js` accepts a lower first reading.

# Reference

## The model

Units are mm in Python and 10 cm in the page. Axes: x to the vehicle's left (driver's side in the US), y up, z forward. 0,0,0 is the middle of the front axle on the ground. `dims.py` holds the fixed points: wheelbase, axle heights, engine position and tilt, pulleys.

Every module fills a `P = Parts()`: `P.put('node_name', mesh, mesh, ...)`. Passenger-side copies come from `P.twin('node')` and are called `node_r`; the data only names the driver's side. `python3 chassis.py` and the others write preview pictures to /tmp.

- `geo.py`: `rbox` box with round edges, `cyl`, `cone`, `ball`, `ring`, `lathe` (profile turned round an axis), `tube` along `bend` (corners) or `spline` (smooth), `plate` / `side` / `flat` / `front` (outline with thickness), `panel` (curved sheet metal: an outline laid on a surface function, edges folded back), `bolt`, `nut`, `socket_head`, `spring`, `bellows`, `clamp`, `worm_clamp`, `belt`, `pulley`, `text`. Methods: `.t` move, `.r` turn, `.mirror()`, `.of(material)`.
- `sdf.py`: solid shapes for castings, melted together with `U(radius, ...)`, cut with `D(radius, body, ...)`, turned into a mesh with `skin(shape, resolution, triangles, material)`.
- `brakes.py`: both brakes, each around the middle of its own wheel, for the outside and for the view inside. `chassis.py` puts them on the axles, `drums.py` makes what lies inside the drums. For discs at the rear, or drums of another kind, write new ones.
- `mats.py`: materials. `pv.py`: quick pictures without a browser: `Shot(P, hide).pic(eye, at, out, size, fov)`.
- `export.py`: which module goes into which 3D file (`FILES`). Bakes the shading of gaps into the vertices and writes `out/*.glb.txt` and `out/info.json`, the middle and size of every object, which the cameras use. Parts that come off or open belong in `OFF`, so that they leave no shadow behind.

What worked:

- Body panels, wheel faces and dashboards: `panel`, never `skin`. Castings, housings, covers: `skin`. Bolts, hoses, brackets: plain shapes.
- Panels that meet share one surface function, or gaps and overlaps show.
- Model what the steps touch in detail (plugs, clips, clamps, connectors), and everything else only as far as it helps to find the way.
- Keep all 3D files together under about 16 MB as text, so that they load on a phone. The Tacoma has 480 objects in 12 MB. Parts that only one job needs, like what is inside the rear drums, sit in a file of their own that only this job loads. The view inside has 14 MB more in eight files, each of which loads only when somebody opens it.
- No logos, emblems or brand lettering.

## The data (`src/data/`)

- `parts.mjs`: `P(id, name, 'nodes', what it does, { number, specs, axis, holds, on, ends, anchor })`. `axis` is the way out of the thread, needed for anything that turns. `anchor` is the point a label goes to, for groups like four bolts.
- `procedures.mjs`: blocks of steps that several jobs share. `S(part, text, { tools, specs, view, motion, removes, fits, with, seeThrough, pose, label, keep, stuck })`.
  - `view: V(part or [x,y,z], direction, distance, offset)` places the camera.
  - `motion`: `off()` / `on()` for threads, `pull` / `fit` for sliding, `{ kind: 'swing', pivot, axis, deg }`, `loosen` / `tight` for a short turn. Positive degrees loosen.
  - `removes` / `fits`: what is off or on the vehicle from then on. A step that names no `side` counts for both.
  - `seeThrough`: what this step fades. Parts from 3D files that the job does not list in `files` fade by themselves when they are in the way. `keep` stops that for one part.
  - `pose` holds a part somewhere else. A part that also moves in the same step must have got its pose in an earlier step.
  - `stuck`: hints shown behind the "Stuck?" button.
  - Step texts: one action, everyday words, under about 90 characters. Numbers go in `specs`. A tool with `?` at the end means that its size is not confirmed.
- `rest.mjs`: the vehicle (`car`), camera areas, 3D files, safety notes, jobs, the menu, questions that find a fault (`checks`), choices such as factory or changed parts (`fitted`), and `service`, the plan of what is done how often.
- `gen.mjs` turns these into the files the page reads.
- `app/mine.js` is the owner's own record, read by the page directly. Names under `last` and `now` are those of `service.items`.

## The view inside

The button "Look inside" opens the engine, the automatic transmission, the 4WD drivetrain (transfer case and both differentials), the power steering and the brakes. To leave it out, make `export const parts = {}, files = {}, areas = {}, views = {};` the whole of `src/data/inside.mjs`, set `INSIDE = {}` in `export.py`, delete the files in `app/truck/model/` whose names end in `In.glb.txt`, and run `gen.mjs`. The button is gone then. To leave out one of them, take its parts, file, area and view out of `inside.mjs` and its line out of `INSIDE`.

How it works:

- `engine_in.py`, `trans_in.py`, `transfer_in.py` and `axles_in.py` make the shapes, with the gears, splines and chains of `gears.py`. The first three work in the engine's own space (`dims.py`), each differential in one of its own. `P` holds what stays or turns as a whole, `KIT` shapes that are there several times, like pistons, valves and planet gears, and `RIG` how all of it moves. The housings are the outside ones of `engine.py` and `chassis.py`, made hollow.
- `steer_in.py` makes the inside of the power steering, pump and steering gear, in the space of the truck. Its hoses are the ones of the outside.
- `brake_in.py` makes the inside of one front and one rear brake, with the shapes of `brakes.py`. Caliper and wheel cylinder are the outside ones made hollow, pistons, seals, hub and bearing are added.
- `drive_in.py` has no shapes: the view of the whole drivetrain is made of copies of what is on the truck anyway (`copy`), with some of it always see-through (`ghost`).
- `data/inside.mjs` holds names, texts and tabs. A tab is one machine, or several in `units`. `twin` names the part outside that is the same thing, so that the search shows it once. `mode` is how it is opened at first, `corner: 'left'` moves the button for the tour if it would cover something at the right. A job can lead to a view inside: put it into its `related` in `rest.mjs`, with what is to run through it, as `psLeak` does.
- `app/js/inside.js` moves it. The kind `piston` fits row and V engines with four valves per cylinder and roller rockers: `cylinders` says where each one sits, where its crank pin stands and when it fires, `lean` how far a row leans outwards. The kind `planetary` fits automatics made of simple planetary sets: `sets` names the teeth and who turns with whom, `joins` what a clutch joins or a brake holds, `gears` what is closed in each gear. The speeds are worked out from that. A manual gearbox, a CVT or other valve gear needs code of its own there. The kind `drive` (`app/js/drive.js`) is the drivetrain of a part-time 4WD truck: `turn` says what turns about which line and with which member, `slide` what a sleeve or fork does, `spiders` where the gears of a differential sit. `rates()` works out how fast every member turns, `drives()` where the drive goes. Teeth, wheelbase and the limits of the locker stand at the top of that file. The kind `steer` (`app/js/steer.js`) is a rack with a turning valve and a vane pump: `rack` is the way to one side, `turns` the angle of the pinion for it, `slide` what goes along, `stretch` the boots, `cylinder` the room that the piston moves in. The valve twists while the wheel is being turned, and that decides where the pressure goes. The kind `brake` (`app/js/brake.js`) is a disc with a fixed caliper (`type: 'disc'`) or a drum with a leading and a trailing shoe (`type: 'drum'`), drawn with the brake on. `stroke` is the gap at rest, `pads`, `linings` and `rooms` go with the pistons, `seals` bend with them. In a drum `swing` says about which points the shoes turn and what one tooth of the star wheel makes up for, `moves` which objects follow which motion. Gaps are drawn larger than they are, or nobody would see them.
- `RIG['cut']` lists what is cut open, by kind of metal. Each kind has its color in `FACES`. What is in `whole` is cut to the middle only and closes again when the housings are gone. A mesh that gets cut has to be closed, or the cut shows metal where there is none: `seal()` puts lids on openings.
- `RIG['clear']` is the X-ray: layers of objects that turn see-through one after the other. `RIG['apart']` is the exploded view: how far every object goes, `[x, y, z, from, to]` in 10 cm and in places of the slider. What moves first gets the lower numbers. Shapes that are there several times go along the axes of their row of cylinders.
- `RIG['flow']` holds what runs through the machine: lines of points that small darts follow (`app/js/flow.js`), such as air, oil or the drive. A line can be on only while a valve is open (`gate`), in some gears (`on`) or while the drive or the pressure goes there (`by`), and `flat` lines lie in the plane of the cut. How far the darts run comes from the turning of the main shaft, or from `runs.step` where nothing turns, like the fluid in a brake. The words for the buttons are `flow` in `views`. `marks` names the parts that light up while a flow is on show, like the seals that can leak.
- `tour` in `views` is the guided tour. Every stop has a title, a text and what the picture shows: `cut`, `clear` or `out` (how it is opened), `from` (where the camera looks from), `fit` or `near` (what is in the picture), `lit` (what lights up), `names` (what gets a name), `off` (what is left out), `gear`, `road` (drivetrain), `helm` (steering) or `brake`, `flow`, `speed` and `turn` (the angle to run to first).

`node test/inside.mjs` compares the ratios with the published ones in `views`, runs through all gears and looks whether teeth and chain stay in mesh, turns the steering wheel and looks whether the pressure comes from the right side, presses the brake pedal and measures the gap between linings and disc or drum, opens every part and looks whether it can be seen, takes everything apart and puts it together again, goes through the tours, and checks that the vehicle is as before afterwards.

What is estimated in the Tacoma's:

| | From a source | Estimated |
|---|---|---|
| Engine, 2GR-FKS | Bore, stroke, spacing and offset of the cylinders, firing order, compression, journals of crankshaft and camshafts, number of balance weights, rod length, length, size and lift of the valves, pitch and way of the chains, the exhaust manifold cast into the heads. From Toyota's "New Features" book for this engine (regulations.gov, NHTSA-2018-0067-12577), its service manual, and owners' forums for the rod and the manifold | Angle and timing of the valves, height of the pistons, teeth of the chain gears, rotors of the oil pump, place of injectors, fuel rails and exhaust openings, which webs carry the weights, everything inside the castings |
| Transfer case, VF2CM | Low range of 2.57 to 1, the parts and their order, chain drive to the front, synchronizer for 4H but not for 4L. From Toyota's data and its repair manual | Teeth of the low range (53, 15 and 83 give 2.566), size and teeth of the chain, all shapes |
| Differentials | 43 to 11 teeth, size of the ring gears, the disconnect in the front axle, the locker with a coil, a cam ring and a lock plate inside the rear differential. From Toyota's parts catalogs and data | Teeth of the side and spider gears, on which side the locker sits, all shapes |
| Power steering | A vane pump with a flow control valve behind the hose fitting, a rack with its cylinder and a turning valve, where pump, hoses and gear sit, and that the seals of the rack are known to leak. From Toyota's repair manuals and owners' forums | Ten vanes, as in the pumps of other Toyotas, all teeth, the way of the rack, the turns of the wheel, the openings of the valve, all shapes |
| Brakes | Size of discs, drums and linings, new and worn out. Four pistons in the front caliper, and what holds the pads. All parts of the rear brake and where they sit, from the drawing in Toyota's repair manual. That the pedal, not the parking brake, works the star wheel, from a test that an owner filmed on this kind of brake | Size of the pistons, channels in the caliper, the inside of the wheel cylinder, bearing and seal of the axle, depth of every part in the drum, pitch of the star wheel, all castings |
| Transmission, AC60F | Teeth of the three planetary sets, ratios, what closes in which gear, number of discs, sizes of drums and discs. From Gears Magazine (October 2020) and makers of rebuild parts | Teeth of the pump, blades of the converter, channels of the valve body, splines, everything inside the housings |

## Checking

`node test/steps.mjs /tmp/st job job` takes a picture of every step and `python3 test/sheet.py /tmp/st 20` puts them on sheets. Look at every sheet: a step is good when the part is large, lit and obviously the one the text means. All 400 pictures take about 12 minutes, so do it per job. `SKIP='raiseAll|lowerAll'` leaves out blocks that many jobs share.

- `see.mjs` lists steps whose part is hidden or too small. `node test/find.mjs 'job#stepIndex' distance` prints the clearest camera directions for one.
- `dots.mjs` lists steps whose label points beside its part, with a better point for `anchor`. A few pixels off are fine.
- `click.mjs` taps buttons by what they say and complains about buttons that are missing or covered. `PLAN=/tmp/plan.mjs node test/click.mjs /tmp/c` runs your own plan (`export default async ({ g, tap, text, shot, say, has }) => { ... }`). `W`, `H`, `DARK=1` and `DESKTOP=1` set the screen: try 390 and 360 px wide, sideways (812 x 375), dark, and a desktop.
- `pages.mjs` opens every page once, every row of the list of jobs, every job, check and part, and complains if one fails or comes up empty. It takes two minutes. Run it after every change to the page.
- `account.mjs` tests that progress is kept in the person's account.
- `cover.mjs ../app/cover.png` takes the picture for the artifact's card.

Go through the page like a person once: start a job, finish it, enter a wrong and a right odometer, see the due list change, take a check to its end, open a part, hide it and bring it back.

## Putting it on claude.ai

The page runs from any web server. As a claude.ai artifact it also keeps finished jobs and the odometer in the person's Claude account. Claude publishes the files of `app/` with its artifact tools (`publish_files`, `index.html` at the top) and declares the capabilities `db` and `user` in the first call. `app/mine.js` belongs in a private artifact only: leave it out when the page is shared. Fonts come from Google Fonts, everything else from the page's own files.
