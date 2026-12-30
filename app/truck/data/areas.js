// Where the camera stands, and which model file holds what
export const areas = {
  car: {name: 'Truck', view: {from: [40, 19, 36], at: [0, 7.4, -19.5], wide: true}, light: {at: [0, 6, -20], turn: 0, reach: 33}},
  bay: {name: 'Engine bay', view: {from: [0, 27, 17], at: [0, 8.8, 0.6], wide: true}, light: {at: [0, 8, 1], turn: 0, reach: 11}},
  under: {name: 'Underside', view: {from: [22, -9, 14], at: [0, 4, -10], wide: true}, light: {at: [0, 4, -14], turn: 0, reach: 26}},
  cabin: {name: 'Cab', view: {from: [0.6, 15.6, -20], at: [0, 9.6, -9], wide: true}, light: {at: [0, 9, -13], turn: 180, reach: 13}},
  engineIn: {name: 'Inside the engine', view: {from: [14, 14, 18], at: [0, 8, 1], wide: true}, light: {at: [0, 8, 1], turn: 0, reach: 11}},
  transIn: {name: 'Inside the transmission', view: {from: [16, 12, -2], at: [0, 5.5, -5.5], wide: true}, light: {at: [0, 6, -5], turn: 0, reach: 11}},
  driveIn: {name: 'The drivetrain', view: {from: [22, 16, 10], at: [0, 4, -17], wide: true}, light: {at: [0, 4, -17], turn: 0, reach: 24}},
  transferIn: {name: 'Inside the transfer case', view: {from: [8, 14, -6], at: [1, 5, -10.5], wide: true}, light: {at: [1, 5, -10.5], turn: 0, reach: 8}},
  frontIn: {name: 'Inside the front differential', view: {from: [4, 14, -8], at: [0, 4, -1], wide: true}, light: {at: [0, 4, -1], turn: 0, reach: 8}},
  rearIn: {name: 'Inside the rear differential', view: {from: [5, 14, -28], at: [0, 4, -35], wide: true}, light: {at: [0, 4, -35], turn: 0, reach: 8}},
  steerIn: {name: 'Inside the power steering', view: {from: [2, 10, 24], at: [0, 6, 3], wide: true}, light: {at: [0, 6, 3], turn: 0, reach: 9}},
};
export const files = {
  base: {name: 'the engine', area: 'bay', model: 'model/base.glb.txt'},
  body: {name: 'the body', area: 'car', model: 'model/body.glb.txt', shell: true},
  wheels: {name: 'the wheels', area: 'car', model: 'model/wheels.glb.txt'},
  chassis: {name: 'the underside', area: 'under', model: 'model/chassis.glb.txt'},
  cabin: {name: 'the cab', area: 'cabin', model: 'model/cabin.glb.txt'},
  drums: {name: 'the rear brakes', area: 'under', model: 'model/drums.glb.txt'},
  shop: {name: 'jack and stands', area: 'under', model: 'model/shop.glb.txt'},
  engineIn: {name: 'the inside of the engine', area: 'engineIn', model: 'model/engineIn.glb.txt'},
  transIn: {name: 'the inside of the transmission', area: 'transIn', model: 'model/transIn.glb.txt'},
  transferIn: {name: 'the inside of the transfer case', area: 'transferIn', model: 'model/transferIn.glb.txt'},
  frontIn: {name: 'the inside of the front differential', area: 'frontIn', model: 'model/frontIn.glb.txt'},
  rearIn: {name: 'the inside of the rear differential', area: 'rearIn', model: 'model/rearIn.glb.txt'},
  driveIn: {name: 'the drivetrain', area: 'driveIn', needs: ['chassis', 'wheels']},
  steerIn: {name: 'the inside of the power steering', area: 'steerIn', model: 'model/steerIn.glb.txt'},
};
export const first = ['body', 'wheels', 'base', 'chassis'];
