// ===================== roadside life for the new ground types, so the plain and the high country are not empty =====================
Object.assign(LIFE, {
  paddy: { near: [9, ['betel', 'banyan', 'palm'], [1.0, 3]], under: [0.2, ['tuft', 'tuft', 'flowers'], [0.3, 3]], mid: [40, ['farmhouse', 'tinhouse', 'betel', 'egrets'], [12, 50], [1, 3]], far: [10, ['betel', 'banyan', 'casuarina'], [50, 150]], hill: [20, ['banyan', 'casuarina'], [150, 400]] },
  cane: { near: [9, ['betel', 'banana', 'mango'], [1.0, 3]], under: [0.3, ['tuft', 'tuft'], [0.3, 4]], mid: [36, ['farmhouse', 'banana', 'betel'], [12, 44], [1, 3]], far: [12, ['betel', 'banyan'], [40, 140]] },
  pineapple: { near: [9, ['mango', 'betel', 'banana'], [1.0, 3]], under: [0.28, ['tuft', 'flowers'], [0.3, 4]], mid: [36, ['farmhouse', 'tinhouse', 'mango'], [12, 44], [1, 3]], far: [11, ['mango', 'banyan'], [40, 140]], hill: [16, ['banyan', 'mango'], [140, 400]] },
  salt: { near: [13, ['casuarina', 'bush'], [1.0, 3]], under: [0.14, ['tuft', 'reeds'], [0.3, 4]], mid: [44, ['tinhouse', 'casuarina'], [22, 60], [1, 2]], far: [20, ['casuarina'], [60, 160]] },
  milkfish: { near: [10, ['betel', 'palm', 'casuarina'], [1.0, 3]], under: [0.26, ['tuft', 'reeds'], [0.3, 4]], far: [14, ['betel', 'banyan'], [80, 170]] },
  tea: { near: [8, ['casuarina', 'bush', 'hemlock'], [1.0, 3]], under: [0.3, ['tuft', 'bush'], [0.3, 4]], mid: [40, ['stonehouse', 'casuarina'], [10, 36], [1, 2]], far: [8, ['casuarina', 'banyan'], [40, 120]], hill: [8, ['casuarina', 'banyan'], [120, 380]] },
  daylily: { near: [9, ['casuarina', 'betel', 'bush'], [1.0, 3]], under: [0.3, ['tuft', 'flowers', 'flowers'], [0.3, 5]], mid: [30, ['stonehouse', 'tinhouse', 'casuarina'], [10, 36], [1, 2]], far: [8, ['casuarina', 'banyan'], [40, 120]], hill: [8, ['casuarina', 'banyan'], [120, 380]] },
  cabbage: { near: [9, ['casuarina', 'bush', 'rock'], [1.0, 3]], under: [0.3, ['tuft', 'rock'], [0.3, 5]], mid: [34, ['tinhouse', 'farmhouse', 'casuarina'], [10, 36], [1, 2]], far: [8, ['casuarina'], [40, 120]], hill: [8, ['casuarina'], [120, 380]] },
  highland: { near: [9, ['rock', 'bush', 'hemlock'], [1.0, 3]], under: [0.4, ['tuft', 'rock', 'tuft'], [0.3, 7]], mid: [18, ['rock', 'hemlock', 'bush'], [6, 26], [2, 4]], far: [10, ['hemlock', 'cypress'], [30, 120]], hill: [10, ['hemlock'], [120, 380]] },
  gorge: { near: [10, ['rock', 'rock', 'bush'], [0.8, 2.5]], under: [0.4, ['rock', 'tuft', 'bush'], [0.2, 3]], mid: [22, ['rock', 'rock', 'hemlock'], [4, 12], [2, 4]] },
  lake: { near: [9, ['casuarina', 'banyan', 'bush'], [0.8, 2.5]], under: [0.2, ['tuft', 'reeds'], [0.3, 3]], far: [16, ['banyan', 'casuarina'], [160, 300]], hill: [12, ['banyan', 'casuarina'], [200, 460]] },
  pebble: { near: [12, ['casuarina', 'pandanus', 'palm'], [0.8, 3]], under: [0.2, ['tuft', 'rock'], [0.3, 4]] },
  mudflat: { near: [16, ['casuarina', 'bush', 'pandanus'], [0.8, 3]], under: [0.16, ['tuft', 'reeds', 'rock'], [0.3, 6]] },
  river: { near: [9, ['banyan', 'casuarina', 'betel', 'bush'], [1.0, 3]], under: [0.3, ['tuft', 'reeds', 'rock'], [0.3, 4]], far: [12, ['banyan', 'casuarina'], [130, 260]], hill: [12, ['banyan', 'casuarina'], [260, 460]] },
});
for (const t of ['paddy', 'cane', 'pineapple', 'salt', 'milkfish', 'tea', 'daylily', 'cabbage', 'river', 'mudflat', 'lake', 'pebble']) { POLE_TYPES.add(t); POST_TYPES.add(t); }
for (const t of ['highland', 'gorge']) POST_TYPES.add(t);
