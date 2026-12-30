# For Claude

Read BUILDING.md before you change the model, the data or the page. README.md says what to keep and what to replace for another vehicle.

Rules that matter most:

- **Values.** Every torque, fluid, amount, size and part number needs a source for this exact vehicle, two if a wrong one could break something or hurt someone. Without one, mark the value `'check'`. Never carry a value of the Tacoma over to another vehicle, not even as a placeholder.
- **Private data.** The owner's odometer, service dates and problems go in `app/mine.js` only. Git ignores it. Never commit it, and never copy its content into another file.
- **Generated files.** Don't edit `app/truck/`, `app/cars/index.js`, or the title and description in `app/index.html`. Change `src/data/` or the model, then run `node data/gen.mjs` in `src/`.
- **Checks.** After a change to data or model run, in `src/`: `node test/check-data.mjs ../app/truck` and `node test/see.mjs`, `node test/inside.mjs` if the view inside changed, and `node test/pages.mjs` if the page changed. Then take pictures of the changed steps with `node test/steps.mjs` and look at them.
- **No logos**, emblems or brand lettering on the model.
- Keep `LICENSE`, `app/LICENSE.txt`, `app/THIRD-PARTY.md` and the credit under "About" in the app.
- **Look inside.** The engine, the transmission, the drivetrain, the power steering and the brakes that open up are the Tacoma's. For another vehicle take that view out until it has its own, BUILDING.md says how.
- Say plainly what is estimated: shapes that are not from a scan, and steps that nobody has tried.
