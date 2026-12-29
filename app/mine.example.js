// Your own record: the odometer, when things were last done, and what needs attention.
// Copy this file to mine.js, beside it, and put in your numbers. Git ignores mine.js, so your record stays off GitHub.
// Without mine.js the guide works too: it starts empty and fills up as you finish jobs in it.
export default {
  odometer: { miles: 60000, at: '2026-01-15' }, // add about: true if it is only a guess
  // when each thing was last done. The names are those of the service plan, in src/data/rest.mjs
  last: {
    oil: { miles: 57500, at: '2025-10-01' },
    rotation: { miles: 55000 },
  },
  // seen on your vehicle and needs doing, whatever the mileage: a name from the plan, and a few words
  now: {
    // ps: 'Low, find the leak',
  },
};
