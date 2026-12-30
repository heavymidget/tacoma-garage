# Tacoma garage

A 3D repair guide for one truck, and a template for making one for yours. Turn the truck, open the hood, tap a part for its name, part number and torque, or follow a job step by step beside the 3D view. Or look inside the engine, the transmission, the 4WD drivetrain, the power steering and the brakes: cut them open, see through them, take them apart, follow the oil or the power through them, or take the guided tour. It works on a phone in the garage.

![The start page: the truck in 3D beside the list of what is due](docs/home.jpg)

![Three steps on a phone: draining the front differential, fitting the oil filter, locking the belt tensioner](docs/steps.jpg)

![Look inside: the engine cut open, the transmission taken apart, the rear differential with its locker on, the power steering seen through while the wheel turns left, the front brake with the pedal pressed, the rear drum brake with the parking brake on](docs/inside.jpg)

The example is a 2018 Toyota Tacoma TRD Off-Road, Double Cab with the 6-ft bed, V6, automatic, 4WD: 347 parts and 18 jobs with 406 steps, and 247 more parts inside the engine, the transmission, the transfer case, the differentials, the power steering and the brakes.

**Before you trust it:** the shapes come from published dimensions and photos, not from a scan, and the steps have not been tried on the truck. Values marked "Check on truck" are not confirmed. In the view inside, many shapes are estimated; [BUILDING.md](BUILDING.md#the-view-inside) says which. The torques, fluids and part numbers are for this one truck only.

## Try it

```
cd app
python3 -m http.server 8000
```

Then open http://localhost:8000. There is nothing to install or build. Finished jobs and the odometer are kept in your browser.

## Make one for your truck

1. Press **Use this template** at the top of this page, then **Create a new repository**. If the button isn't there, fork the repo instead.
2. Open the new repo in Claude Code, or connect it to a chat on claude.ai, and paste this with your truck filled in:

   ```
   Turn this repo into a 3D repair guide for my truck: [year, make, model, trim, cab and bed, engine, transmission, 2WD or 4WD, color, anything changed on it].
   Read CLAUDE.md and BUILDING.md first. The Tacoma in it is the worked example.
   Ask me only what you can't look up.
   ```

3. Copy `app/mine.example.js` to `app/mine.js` and fill in your odometer and what was last done when. Git ignores that file, so it stays off GitHub.

You can do it by hand too. [BUILDING.md](BUILDING.md) has the order of work and explains the model, the data and the checks. Either way it is a big job: most of it goes into the 3D model and into finding the right values.

| Keep | Replace |
|---|---|
| `app/js/`, `app/lib/`, `app/app.css`, `app/index.html`: the page | `src/dims.py`: size, axles, where the engine sits |
| `src/geo.py`, `sdf.py`, `gears.py`, `pv.py`, `export.py`, `geo_c/`: the tools that make shapes | `src/chassis.py`, `brakes.py`, `drums.py`, `wheels.py`, `engine.py`, `bay.py`, `body.py`, `cabin.py`: the truck |
| `src/shop.py`: jack, stands and pans | `src/engine_in.py`, `trans_in.py`, `transfer_in.py`, `axles_in.py`, `drive_in.py`, `steer_in.py`, `brake_in.py`: the view inside. It can be left out |
| `src/test/`: the checks | `src/data/`: name, parts, steps, jobs and service plan |
| | `app/cover.png`, `docs/`: pictures |

## Change something

| What | Where | Then |
|---|---|---|
| Name, words and size of the vehicle | `car` in `src/data/rest.mjs` | `cd src && node data/gen.mjs` |
| Texts, torques, part numbers, steps | `src/data/parts.mjs`, `procedures.mjs`, `rest.mjs` | the same |
| The 3D model | `src/*.py` | `bash setup.sh` once, then `cd src && python3 export.py && node data/gen.mjs` |
| The page itself | `app/js/`, `app/app.css` | nothing |
| Your own service record | `app/mine.js` | nothing |

Don't edit `app/truck/` by hand: `gen.mjs` writes it.

The model builder and the checks need Python, Node, a C compiler and Chrome. They were run on Linux. On a Mac they are untested.

## Credits and license

The app is a changed copy of [garage by iprotsiuk](https://github.com/iprotsiuk/garage). `src/data/known-tools.mjs` and parts of `src/test/` come from there too. This repo is under the same MIT license, see [LICENSE](LICENSE). The libraries in `app/lib/` are listed in [app/THIRD-PARTY.md](app/THIRD-PARTY.md). The truck, its data and its texts were made with Claude.

Toyota, Tacoma and TRD belong to their owners. This project is not connected with them. Work on a truck can injure you: check values against the service manual before you rely on them.
