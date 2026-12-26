// ===================== the ten cars: numbers, manners, crews =====================
// stats: top km/h, acc 0..1, grip 0..1, steer 0..1, mass 0..1, gears, engine voice.
// the drift pose: how far the car rolls onto its outside wheels and how its springs answer, how far the nose swings,
// the cartoon stretch and smear, the hop as the tyres let go, what comes off the tyres, how the passengers are thrown
const POSE_DEFAULT = { rollK: 1, springK: 150, springC: 6.5, yawK: 1, swingK: 70, swingC: 8, lag: 0, hop: 1, chatter: 1, stretchX: 0.06, squashY: 0.06, smear: 0, wobble: 0, shimmy: 0, smokeK: 1, smokeKind: 'smoke', outerOnly: false, leanK: 1, driftV: 26 };
const POSES = {
  rosso: { rollK: 0.55, yawK: 1.1, stretchX: 0.1, smear: 0.35, smokeK: 1.4 },                                        // the flat four-wheel slide behind a wall of smoke
  vespa: { rollK: 0.8, springK: 240, springC: 5, yawK: 1.4, swingK: 130, swingC: 6, stretchX: 0.18, smear: 0.7, hop: 0.8, smokeK: 0.9, outerOnly: true, driftV: 30 },   // the snap: nose right out, over and back
  argento: { rollK: 0.85, springK: 55, springC: 4.5, yawK: 0.7, swingK: 36, swingC: 6, hop: 0.6, chatter: 0.3, stretchX: 0.02, squashY: 0.02, smokeK: 0.3, leanK: 1.8, driftV: 22 },   // soft springs: it leans like a boat
  ballena: { rollK: 0.35, springK: 90, springC: 7, yawK: 0.85, swingK: 48, swingC: 7, hop: 1.3, chatter: 1.4, stretchX: 0.14, squashY: 0.12, smokeK: 2, leanK: 0.8, driftV: 32 },   // heavy: squats, bounces, burns rubber
  bamboo: { rollK: 1.15, springK: 200, springC: 5.5, yawK: 1.2, hop: 1.8, chatter: 1.6, stretchX: 0.04, squashY: 0.04, smokeK: 0.5, driftV: 18 },   // light: up on two wheels, hopping
  blanco: { rollK: 0.65, springK: 180, springC: 8, yawK: 1.0, hop: 0.9, stretchX: 0.08, smear: 0.25, smokeK: 0.7, driftV: 22 },   // neat and quick
  adler: { rollK: 0.75, springK: 140, springC: 6, yawK: 1.3, swingK: 60, swingC: 4.5, lag: 0.9, hop: 1.0, stretchX: 0.1, smear: 0.4, smokeK: 1.1, outerOnly: false, driftV: 28 },   // the pendulum: the tail hangs back, then swings right out
  raiden: { rollK: 0.1, springK: 200, springC: 10, yawK: 1.1, hop: 0, chatter: 0, stretchX: 0.24, squashY: 0.02, smear: 1, smokeKind: 'sparks', smokeK: 1.5, leanK: 0.6, driftV: 34 },   // flat as a hovercraft, a smear of light and sparks
  arancia: { rollK: 1.1, springK: 170, springC: 3.5, yawK: 1.0, wobble: 0.08, shimmy: 2, hop: 1.2, chatter: 1.3, stretchX: 0.05, smokeKind: 'dirt', smokeK: 1.2, driftV: 20 },   // nervous: rolls, wobbles and shimmies
  oro: { rollK: 0.8, springK: 45, springC: 4, yawK: 0.6, swingK: 32, swingC: 5, hop: 0.5, chatter: 0.4, stretchX: 0.03, squashY: 0.08, smokeK: 0.4, leanK: 2.0, driftV: 24 },   // a lazy ocean liner of a roll
};
const CARS = [
  { id: 'rosso', name: 'ROSSO GT', en: 'Italian wedge GT', color: 0xd8141c, color2: 0xf4f2ec, top: 296, acc: 0.72, grip: 0.72, steer: 0.7, mass: 0.6, gears: 6, engine: 'v12',
    desc: '八〇年代楔形 GT，平衡好開，最好上手。' },
  { id: 'vespa', name: 'HORNET', en: 'Mid-engine supercar', color: 0xf2c21a, color2: 0x111111, top: 318, acc: 0.88, grip: 0.64, steer: 0.56, mass: 0.5, gears: 6, engine: 'v12',
    desc: '中置引擎超跑，極速和加速都強，但很難控制。' },
  { id: 'argento', name: 'SILVER FOX', en: '1960s classic roadster', color: 0xa9b5c2, color2: 0xf4f2ec, top: 258, acc: 0.52, grip: 0.82, steer: 0.82, mass: 0.45, gears: 4, engine: 'i6',
    desc: '六〇年代長車頭古典敞篷，彎道很穩，直線慢一點。' },
  { id: 'ballena', name: 'BLUEWHALE 427', en: 'American muscle', color: 0x1a46b0, color2: 0xffffff, top: 270, acc: 0.9, grip: 0.56, steer: 0.5, mass: 0.95, gears: 4, engine: 'v8',
    desc: '美式肌肉車，一踩就飛，又重又難轉，撞車不吃虧。' },
  { id: 'bamboo', name: 'BAMBOO MK2', en: 'British lightweight', color: 0x1e7a4a, color2: 0xf4f2ec, top: 236, acc: 0.6, grip: 0.92, steer: 0.95, mass: 0.3, gears: 4, engine: 'i4',
    desc: '英式小跑車，輕巧靈活，過彎幾乎不用煞車。' },
  { id: 'blanco', name: 'NAMI RS', en: 'Japanese roadster', color: 0xf2f2ee, color2: 0xf4f2ec, top: 250, acc: 0.64, grip: 0.86, steer: 0.88, mass: 0.35, gears: 5, engine: 'i4',
    desc: '日系輕量敞篷，翻燈很可愛，甩尾的好幫手。' },
  { id: 'adler', name: 'ADLER TURBO', en: 'Rear-engine GT', color: 0x18181c, color2: 0xf4f2ec, top: 300, acc: 0.75, grip: 0.84, steer: 0.7, mass: 0.7, gears: 6, engine: 'flat6',
    desc: '德系後置引擎 GT，抓地力好，高速很穩。' },
  { id: 'raiden', name: 'RAIDEN X', en: 'Future racer', color: 0x6a2ab8, color2: 0x3af0ff, top: 330, acc: 0.84, grip: 0.68, steer: 0.62, mass: 0.45, gears: 6, engine: 'turbo',
    desc: '沒有擋風玻璃的未來感競速車，極速最高。' },
  { id: 'arancia', name: 'ARANCIA 7', en: '1960s racing barchetta', color: 0xf2701a, color2: 0xffffff, top: 262, acc: 0.62, grip: 0.88, steer: 0.86, mass: 0.4, gears: 4, engine: 'v8',
    desc: '六〇年代賽車場上的圓弧小車，車頭編號 7。' },
  { id: 'oro', name: 'ORO IMPERIAL', en: 'Luxury cruiser', color: 0xd8b874, color2: 0xf4f2ec, top: 290, acc: 0.6, grip: 0.74, steer: 0.6, mass: 0.85, gears: 3, engine: 'v12',
    desc: '豪華大型敞篷，又長又重，高速巡航最舒服。' },
];
for (const c of CARS) c.pose = Object.assign({}, POSE_DEFAULT, POSES[c.id] || {});
const carById = (id) => CARS.find((c) => c.id === id) || CARS[0];
const CREW = {
  rosso: [{ name: '阿凱' }, { name: '小晴' }],
  vespa: [{ name: '杰森' }, { name: '莉娜' }],
  argento: [{ name: '王伯伯' }, { name: '秀琴阿嬤' }],
  ballena: [{ name: '大熊' }, { name: '阿弟' }],
  bamboo: [{ name: '小安' }, { name: '佳佳' }],
  blanco: [{ name: '浪仔' }, { name: '阿妹' }],
  adler: [{ name: '林警官' }, { name: '小陳' }],
  raiden: [{ name: 'Z-93' }, { name: 'K-07' }],
  arancia: [{ name: 'Sofia' }, { name: '豆豆', dog: true }],
  oro: [{ name: '新郎' }, { name: '新娘' }],
};
