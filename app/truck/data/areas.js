// Where the camera stands, and which model file holds what
export const areas = {
  car: {name: 'Truck', view: {from: [40, 19, 36], at: [0, 7.4, -19.5], wide: true}, light: {at: [0, 6, -20], turn: 0, reach: 33}},
  bay: {name: 'Engine bay', view: {from: [0, 27, 17], at: [0, 8.8, 0.6], wide: true}, light: {at: [0, 8, 1], turn: 0, reach: 11}},
  under: {name: 'Underside', view: {from: [22, -9, 14], at: [0, 4, -10], wide: true}, light: {at: [0, 4, -14], turn: 0, reach: 26}},
  cabin: {name: 'Cab', view: {from: [0.6, 15.6, -20], at: [0, 9.6, -9], wide: true}, light: {at: [0, 9, -13], turn: 180, reach: 13}},
};
export const files = {
  base: {name: 'the engine', area: 'bay', model: 'model/base.glb.txt'},
  body: {name: 'the body', area: 'car', model: 'model/body.glb.txt', shell: true},
  wheels: {name: 'the wheels', area: 'car', model: 'model/wheels.glb.txt'},
  chassis: {name: 'the underside', area: 'under', model: 'model/chassis.glb.txt'},
  cabin: {name: 'the cab', area: 'cabin', model: 'model/cabin.glb.txt'},
  shop: {name: 'jack and stands', area: 'under', model: 'model/shop.glb.txt'},
};
export const first = ['body', 'wheels', 'base', 'chassis'];
