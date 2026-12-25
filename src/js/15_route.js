// ===================== the route: 高雄港 out across the island, a fork at the end of every stage =====================
// section: len (m), k peak curvature (1/m, + turns right), dy rise (m), roll [amp, waves] rollers inside the section,
// lanes, L / R side types, tags: what the scenery builder places along it. Forks: children [left, right].
// The tree is OutRunners': 1 → 2 → 4 → 5 → 10, the middle stages of each row reached from two parents.
// One clock for every stage: the first is straight and quiet, so the same seconds get tighter as the road climbs,
// twists and fills up — the way the arcade did it
const STAGE_TIME = 95;
const STAGES = {
  // ---------------------------------------------------------------- row 1 ----------------------------------------------------------------
  s1: {
    label: '高雄・港都出發', name: '高雄港', en: 'KAOHSIUNG HARBOR', tod: ['day', 'day'], pano: 'kaohsiung', clouds: 11, time: STAGE_TIME + 10,
    traffic: { per100: 1.3, mix: { scooter: 5, sedan: 3, taxi: 2, bus: 1, bluetruck: 1, suv: 1, wagon: 1 } },
    children: ['s2n', 's2s'],
    sign: { L: ['北上・台南', '台1線', '橋頭糖廠・赤崁樓'], R: ['南下・旗津', '過港隧道', '東港・屏東'] },
    sections: [
      { len: 420, k: 0, lanes: 4, sh: 2.6, shl: 2.2, L: 'city', R: 'harbor', tags: ['start', 'qilou', 'kerbtrees', 'promenade', 'cranes', 'ships', 'tower85sign'] },
      { len: 560, k: 0.0028, dy: 5, L: 'city', R: 'harbor', tags: ['qilou', 'kerbtrees', 'pier2', 'kpmc', 'harborbridge', 'cranes'] },
      { len: 460, k: -0.0036, dy: -5, L: 'city', R: 'harbor', tags: ['citytower', 'lightrail', 'lrtstop', 'dome', 'promenade', 'ships'] },
      { len: 220, k: 0, dy: -10, L: 'cut', R: 'cut', tags: ['underpass', 'underpasssign'] },
      { len: 140, k: 0, L: 'cut', R: 'cut', tags: ['underpass', 'deck'] },
      { len: 220, k: 0.0012, dy: 10, L: 'cut', R: 'cut', tags: ['underpass'] },
      { len: 320, k: 0.0045, L: 'city', R: 'industrial', tags: ['qilou', 'containers', 'lamps'] },
      { len: 360, k: -0.002, dy: 20, L: 'city', R: 'industrial', tags: ['overpass', 'containers', 'lamps', 'weiwuying'] },
      { len: 380, k: 0.0032, dy: -20, L: 'water', R: 'grass', tags: ['pagodas', 'lamps', 'airport'] },
      { len: 700, k: -0.0035, dy: 8, roll: [5, 2], L: 'town', R: 'grass', tags: ['airport', 'plane', 'betelstand', 'palmgroup'] },
      { len: 620, k: 0.005, dy: -8, L: 'industrial', R: 'industrial', tags: ['refinery', 'chimney', 'lamps'] },
      { len: 520, k: -0.0028, dy: 4, L: 'grass', R: 'grass', tags: ['palmgroup'] },
    ],
  },
  // ---------------------------------------------------------------- row 2 ----------------------------------------------------------------
  // 北上: the sugar line through 橋頭, the plain of 台南, 關廟 pineapples, into the old capital
  s2n: {
    label: '台南・台1線北上', name: '台南', en: 'TAINAN', tod: ['day', 'day'], pano: 'tainan', clouds: 17, time: STAGE_TIME,
    traffic: { per100: 1.7, mix: { scooter: 3, sedan: 3, bluetruck: 3, pickup: 1, bus: 1, gravel: 1, wagon: 1 } },
    children: ['s3w', 's3m'],
    sign: { L: ['海線・北門鹽水', '台17', '鹿港'], R: ['山線・嘉義', '台3', '阿里山'] },
    sections: [
      { len: 320, k: 0, lanes: 3, sh: 2.4, L: 'town', R: 'industrial', tags: ['checkpoint', 'townhouse', 'lamps', 'okgoat'] },
      { len: 520, k: 0.0026, dy: 4, L: 'cane', R: 'cane', tags: ['sugarfactory', 'sugartrain', 'betelstand'] },
      { len: 460, k: -0.0034, dy: -4, roll: [4, 2], L: 'farm', R: 'cane', tags: ['farmhouse', 'tomato', 'temple'] },
      { len: 480, k: 0.0048, dy: 10, L: 'pineapple', R: 'pineapple', tags: ['pineapples', 'farmhouse', 'betel'] },
      { len: 440, k: -0.0045, dy: -10, L: 'paddy', R: 'farm', tags: ['paddies', 'bigtemple', 'betelstand'] },
      { len: 420, k: 0.001, dy: 6, L: 'town', R: 'town', tags: ['townhouse', 'parade_xigang', 'lamps'] },
      { len: 480, k: -0.0052, dy: -6, roll: [5, 2], L: 'farm', R: 'milkfish', tags: ['farmhouse', 'ponds', 'mango'] },
      { len: 480, k: 0.0042, L: 'city', R: 'city', tags: ['qilou', 'chikan', 'lamps', 'kerbtrees'] },
      { len: 420, k: -0.003, L: 'city', R: 'grass', tags: ['qilou', 'confucius', 'lamps'] },
      { len: 300, k: 0, L: 'grass', R: 'farm', tags: ['palmgroup', 'betelstand'] },
    ],
  },
  // 南下: through the harbour tunnel to 旗津, the church and the windmills, the Linyuan stacks, down to 東港
  s2s: {
    label: '旗津・台17海線', name: '旗津海線', en: 'CIJIN COAST', tod: ['day', 'day'], pano: 'coast', clouds: 23, time: STAGE_TIME,
    traffic: { per100: 1.7, mix: { scooter: 3, sedan: 3, bluetruck: 2, gravel: 2, bus: 1, pickup: 1, suv: 1, rebar: 1 } },
    children: ['s3sm', 's3se'],
    sign: { L: ['山線・沿山公路', '三地門・大武山', '南迴'], R: ['海線・東港', '大鵬灣', '枋山'] },
    sections: [
      { len: 300, k: 0, lanes: 3, sh: 2.4, L: 'town', R: 'harbor', tags: ['checkpoint', 'townhouse', 'tunnelsign', 'lamps'] },
      { len: 300, k: 0.0008, dy: -12, L: 'cut', R: 'cut', tags: ['tunnel', 'portal'] },
      { len: 300, k: -0.0008, dy: 12, L: 'cut', R: 'cut', tags: ['tunnel'] },
      { len: 420, k: -0.0025, roll: [4, 2], L: 'grass', R: 'beach', tags: ['cijin', 'bathers', 'lamps'] },
      { len: 440, k: 0.0045, dy: 6, L: 'harbor', R: 'bay', tags: ['rainbowchurch', 'windmills', 'bathers', 'ferry', 'seafood'] },
      { len: 420, k: 0.0012, dy: 16, L: 'water', R: 'water', bridge: 'girder', tags: ['bridgelamps', 'sandbars'] },
      { len: 420, k: -0.0055, dy: -22, L: 'industrial', R: 'industrial', tags: ['refinery', 'chimney', 'lamps'] },
      { len: 440, k: 0.0055, L: 'farm', R: 'fishpond', tags: ['farmhouse', 'ponds', 'betelstand'] },
      { len: 420, k: -0.003, dy: 10, roll: [6, 2], L: 'water', R: 'beach', tags: ['mangrove', 'sailboat', 'palmgroup', 'circuit'] },
      { len: 480, k: 0.0048, dy: -10, L: 'town', R: 'harbor', tags: ['townhouse', 'templegate', 'fishboats', 'seafood', 'lamps'] },
      { len: 320, k: -0.002, L: 'grass', R: 'grass', tags: ['palmgroup', 'betelstand'] },
    ],
  },
  // ---------------------------------------------------------------- row 3 ----------------------------------------------------------------
  // 西海岸: salt pans and fish ponds, the crystal church, 布袋 harbour, up into 鹿港's old streets
  s3w: {
    label: '北門・鹿港海線', name: '鹿港', en: 'LUKANG COAST', tod: ['day', 'day'], pano: 'tainan', clouds: 29, time: STAGE_TIME,
    traffic: { per100: 1.8, mix: { scooter: 3, sedan: 3, bluetruck: 3, gravel: 2, bus: 1, pickup: 2, logs: 1 } },
    children: ['s4a', 's4b'],
    sign: { L: ['台中・大甲', '台1', '高美濕地'], R: ['南投・集集', '台16', '日月潭'] },
    sections: [
      { len: 320, k: 0, lanes: 3, sh: 2.4, L: 'milkfish', R: 'salt', tags: ['checkpoint', 'ponds', 'lamps'] },
      { len: 560, k: 0.003, dy: 3, L: 'salt', R: 'salt', tags: ['saltmountain', 'saltworks'] },
      { len: 480, k: -0.0045, dy: -3, roll: [3, 2], L: 'water', R: 'milkfish', tags: ['crystalchurch', 'ponds', 'oysters'] },
      { len: 420, k: 0.005, L: 'town', R: 'town', tags: ['townhouse', 'beehive', 'wangye', 'lamps'] },
      { len: 560, k: -0.0052, dy: 8, L: 'harbor', R: 'fishpond', tags: ['budai', 'fishboats', 'oysters', 'seafood'] },
      { len: 520, k: 0.0036, dy: -8, roll: [5, 3], L: 'paddy', R: 'paddy', tags: ['paddies', 'farmhouse', 'temple'] },
      { len: 480, k: -0.006, dy: 6, L: 'farm', R: 'milkfish', tags: ['farmhouse', 'ponds', 'betelstand'] },
      { len: 560, k: 0.0045, dy: -6, L: 'town', R: 'town', tags: ['townhouse', 'lukang', 'lamps'] },
      { len: 400, k: 0, L: 'grass', R: 'farm', tags: ['palmgroup'] },
    ],
  },
  // 嘉義・阿里山: the fountain and chicken rice, then up through tea, 奮起湖, the railway and the great cypresses in cloud
  s3m: {
    label: '嘉義・阿里山公路', name: '阿里山', en: 'ALISHAN', tod: ['day', 'day'], pano: 'alishan', clouds: 31, time: STAGE_TIME,
    traffic: { per100: 1.6, mix: { scooter: 2, sedan: 3, bus: 3, bluetruck: 2, pickup: 1, suv: 2, logs: 2 } },
    children: ['s4b', 's4c'],
    sign: { L: ['南投・日月潭', '台21', '集集'], R: ['花東縱谷', '南迴・台9', '台東'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.4, L: 'city', R: 'city', tags: ['checkpoint', 'qilou', 'fountain', 'chickenrice', 'lamps'] },
      { len: 520, k: 0.0028, dy: 12, L: 'farm', R: 'paddy', tags: ['paddies', 'parade_xingang', 'farmhouse'] },
      { len: 560, k: -0.0048, dy: 30, roll: [5, 2], L: 'tea', R: 'hills', tags: ['teafarm', 'betel'] },
      { len: 480, k: 0.0062, dy: 36, lanes: 2, sh: 1.2, shl: 1.2, track: true, train: 'ali', L: 'mountain', R: 'tea', tags: ['ontracks', 'teafarm', 'stonehouse'] },
      { len: 440, k: -0.0066, dy: 24, lanes: 3, sh: 2.4, shl: 1.6, L: 'town', R: 'mountain', tags: ['fenqihu', 'townhouse', 'lamps'] },
      { len: 520, k: 0.0055, dy: 42, L: 'mountain', R: 'mountain', tags: ['sakura', 'alitrain', 'coffee'] },
      { len: 560, k: -0.006, dy: -20, roll: [7, 2], L: 'mountain', R: 'cliff', tags: ['cypress', 'guardR'] },
      { len: 480, k: 0.0048, dy: -40, L: 'mountain', R: 'mountain', tags: ['cypress', 'sakura'] },
      { len: 400, k: 0, dy: -16, L: 'mountain', R: 'tea', tags: ['cypress'] },
    ],
  },
  // 屏東山線: the mountain road under 大武山, 佛光山, the cable bridge, the glass bridge, then the pass at 壽卡
  s3sm: {
    label: '屏東・沿山公路', name: '沿山公路', en: 'MOUNTAIN ROAD', tod: ['day', 'day'], pano: 'mountain', clouds: 37, time: STAGE_TIME,
    traffic: { per100: 1.7, mix: { scooter: 3, sedan: 2, bluetruck: 3, pickup: 2, gravel: 2, logs: 2, suv: 1 } },
    children: ['s4c', 's4d'],
    sign: { L: ['花東縱谷', '南迴・多良', '台東'], R: ['恆春半島', '199縣道', '牡丹・旭海'] },
    sections: [
      { len: 300, k: 0, lanes: 3, sh: 2.4, L: 'grass', R: 'grass', tags: ['checkpoint', 'betel', 'dawu'] },
      { len: 560, k: 0.0028, dy: 15, roll: [8, 2], L: 'orchard', R: 'grass', tags: ['buddha', 'ferris', 'mangogroup', 'betelstand'] },
      { len: 480, k: 0.001, dy: 30, lanes: 3, sh: 3, L: 'riverbed', R: 'riverbed', bridge: 'cable', tags: ['bridgelamps', 'gaoping'] },
      { len: 560, k: 0.0038, dy: -39, lanes: 3, sh: 2.4, L: 'farm', R: 'farm', tags: ['betelgrove', 'banana', 'farmhouse', 'betelstand', 'wanluan'] },
      { len: 440, k: -0.0055, dy: 27, sh: 1.8, L: 'hills', R: 'farm', tags: ['betelgrove', 'temple', 'banana'] },
      { len: 460, k: 0.0065, dy: 48, L: 'mountain', R: 'hills', tags: ['tribalgate', 'stonehouse', 'betel', 'coffee'] },
      { len: 440, k: -0.006, dy: -48, L: 'mountain', R: 'orchard', tags: ['totem', 'mangogroup', 'stonehouse'] },
      { len: 320, k: 0, dy: 9, L: 'riverbed', R: 'riverbed', bridge: 'girder', tags: ['bridgelamps', 'glassbridge'] },
      { len: 480, k: 0.005, dy: 36, roll: [10, 2], L: 'mountain', R: 'orchard', tags: ['mangogroup', 'betel', 'coffee', 'shouka'] },
      { len: 340, k: -0.004, dy: -30, L: 'hills', R: 'orchard', tags: ['mangogroup', 'betelstand', 'temple'] },
    ],
  },
  // 屏東海線: 東港's bluefin and the king boat, the bay bridge, 林邊 wax apples, 佳冬's Hakka house, 枋寮, 枋山 mangoes
  s3se: {
    label: '東港・台17海線', name: '東港海線', en: 'DONGGANG COAST', tod: ['day', 'day'], pano: 'coast', clouds: 41, time: STAGE_TIME,
    traffic: { per100: 1.8, mix: { scooter: 3, sedan: 3, bluetruck: 2, gravel: 2, bus: 2, pickup: 1, suv: 1, rebar: 1 } },
    children: ['s4d', 's4e'],
    sign: { L: ['恆春半島', '199縣道', '牡丹・旭海'], R: ['墾丁', '台26', '恆春・墾丁大街'] },
    sections: [
      { len: 320, k: 0, lanes: 3, sh: 2.4, L: 'town', R: 'harbor', tags: ['checkpoint', 'townhouse', 'templegate', 'fishboats', 'tuna', 'lamps'] },
      { len: 460, k: 0.0032, dy: 4, L: 'town', R: 'harbor', tags: ['parade_donggang', 'seafood', 'townhouse', 'lamps'] },
      { len: 300, k: 0, dy: 14, L: 'water', R: 'water', bridge: 'bascule', tags: ['bridgelamps', 'sailboat', 'dapeng'] },
      { len: 340, k: -0.006, dy: -24, L: 'water', R: 'beach', tags: ['mangrove', 'palmgroup', 'liuqiu'] },
      { len: 460, k: 0.0048, dy: 8, roll: [4, 2], L: 'orchard', R: 'fishpond', tags: ['waxapple', 'linbian', 'ponds'] },
      { len: 480, k: -0.0052, dy: -8, L: 'town', R: 'farm', tags: ['hakka', 'townhouse', 'farmhouse'] },
      { len: 480, k: 0.0036, dy: 12, L: 'harbor', R: 'beach', tags: ['station', 'fishboats', 'tetrapods', 'oysters'] },
      { len: 500, k: -0.0062, dy: -12, L: 'slope', R: 'shore', tags: ['mangostall', 'railway', 'mangogroup'] },
      { len: 440, k: 0.0045, dy: 6, roll: [6, 2], L: 'orchard', R: 'shore', tags: ['mangostall', 'mangogroup', 'guardR'] },
      { len: 300, k: 0, L: 'town', R: 'town', tags: ['townhouse', 'junction', 'betelstand', 'fuan', 'sichongxi'] },
    ],
  },
  // ---------------------------------------------------------------- row 4 ----------------------------------------------------------------
  // 台中・大甲: the great Buddha of 八卦山, the windmills on the mudflats of 高美, 鎮瀾宮 and the Mazu procession, 三義's carvers
  s4a: {
    label: '台中・大甲', name: '台中', en: 'TAICHUNG', tod: ['day', 'golden'], pano: 'taichung', clouds: 43, time: STAGE_TIME,
    traffic: { per100: 2.1, mix: { scooter: 3, sedan: 4, bus: 2, bluetruck: 2, gravel: 1, suv: 2, wagon: 2, rebar: 1 } },
    children: ['s5a', 's5b'],
    sign: { L: ['淡水・台北', '台64', '台北101'], R: ['北海岸・野柳', '台2', '金山・女王頭'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.4, L: 'hills', R: 'town', tags: ['checkpoint', 'bagua', 'townhouse', 'lamps'] },
      { len: 520, k: 0.0034, dy: 10, L: 'city', R: 'city', tags: ['qilou', 'kerbtrees', 'lamps', 'overpass'] },
      { len: 480, k: -0.0048, dy: -10, roll: [4, 2], L: 'industrial', R: 'mudflat', tags: ['gaomei', 'windmills', 'boardwalk'] },
      { len: 480, k: 0.0058, L: 'farm', R: 'mudflat', tags: ['windmills', 'farmhouse', 'oysters'] },
      { len: 520, k: -0.0045, dy: 8, L: 'town', R: 'town', tags: ['zhenlan', 'parade_dajia', 'townhouse', 'lamps'] },
      { len: 560, k: 0.0064, dy: 24, roll: [6, 2], L: 'hills', R: 'orchard', tags: ['sanyi', 'farmhouse', 'tung'] },
      { len: 520, k: -0.006, dy: -22, L: 'hills', R: 'hills', tags: ['tung', 'hakkavillage', 'guardR'] },
      { len: 480, k: 0.004, dy: 6, L: 'farm', R: 'paddy', tags: ['paddies', 'farmhouse', 'betelstand'] },
      { len: 320, k: 0, L: 'grass', R: 'grass', tags: ['palmgroup'] },
    ],
  },
  // 南投・集集: the branch line's little train and its wooden station, the green tunnel, the snake kiln, bananas and plums
  s4b: {
    label: '南投・集集線', name: '南投', en: 'NANTOU', tod: ['day', 'golden'], pano: 'nantou', clouds: 47, time: STAGE_TIME,
    traffic: { per100: 1.9, mix: { scooter: 2, sedan: 3, bus: 3, bluetruck: 2, pickup: 2, suv: 2, logs: 2, gravel: 1 } },
    children: ['s5c', 's5d'],
    sign: { L: ['日月潭', '台21', '水社碼頭'], R: ['清境農場', '台14甲', '合歡山・武嶺'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.4, L: 'town', R: 'river', tags: ['checkpoint', 'townhouse', 'lamps', 'jiji'] },
      { len: 560, k: 0.003, dy: 12, lanes: 2, sh: 1.2, shl: 1.2, track: true, train: 'jiji', L: 'farm', R: 'river', tags: ['greentunnel', 'ontracks', 'banana'] },
      { len: 520, k: -0.005, dy: 20, roll: [5, 2], lanes: 3, sh: 2.4, shl: 1.6, L: 'orchard', R: 'orchard', tags: ['banana', 'plum', 'farmhouse', 'betelstand'] },
      { len: 480, k: 0.0062, dy: 30, L: 'town', R: 'hills', tags: ['snakekiln', 'townhouse', 'checheng'] },
      { len: 500, k: -0.0066, dy: -24, L: 'mountain', R: 'river', tags: ['betelgrove', 'guardR', 'temple'] },
      { len: 520, k: 0.0055, dy: 36, roll: [7, 2], L: 'tea', R: 'mountain', tags: ['teafarm', 'stonehouse', 'coffee'] },
      { len: 500, k: -0.006, dy: -30, L: 'mountain', R: 'hills', tags: ['betelgrove', 'bigtemple'] },
      { len: 480, k: 0.0045, dy: 18, L: 'hills', R: 'lake', tags: ['sailboat', 'palmgroup'] },
      { len: 340, k: 0, L: 'grass', R: 'grass', tags: ['palmgroup'] },
    ],
  },
  // 花東縱谷: over the 南迴 to 多良's red station on the sea, 金崙, 太麻里's daylilies, 台東, the balloons of 鹿野, 池上's avenue
  s4c: {
    label: '台東・花東縱谷', name: '台東', en: 'TAITUNG VALLEY', tod: ['day', 'golden'], pano: 'taitung', clouds: 53, time: STAGE_TIME + 8,
    traffic: { per100: 1.9, mix: { scooter: 2, sedan: 3, bus: 2, bluetruck: 3, pickup: 2, gravel: 2, logs: 1, suv: 1 } },
    children: ['s5e', 's5f'],
    sign: { L: ['花蓮・太魯閣', '台9', '長春祠'], R: ['蘇花・宜蘭', '台9', '清水斷崖・龜山島'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.4, L: 'mountain', R: 'cliff', tags: ['checkpoint', 'guardR', 'coastplants'] },
      { len: 520, k: 0.0048, dy: -30, L: 'slope', R: 'shore', tags: ['duoliang', 'railway', 'guardR'] },
      { len: 480, k: -0.0062, dy: 12, roll: [5, 2], L: 'town', R: 'river', tags: ['jinlun', 'townhouse', 'totem'] },
      { len: 500, k: 0.0055, dy: 36, L: 'daylily', R: 'daylily', tags: ['daylilies', 'stonehouse'] },
      { len: 520, k: -0.005, dy: -30, L: 'orchard', R: 'orchard', tags: ['sugarapple', 'farmhouse', 'betelstand'] },
      { len: 480, k: 0.0036, L: 'city', R: 'city', tags: ['qilou', 'tiehua', 'lamps', 'kerbtrees'] },
      { len: 420, k: 0.0040, dy: 12, L: 'slope', R: 'shore', tags: ['taitunglandmark', 'xiaoyeliu', 'guardR'] },
      { len: 440, k: -0.0050, dy: -12, L: 'slope', R: 'shore', tags: ['jinzun', 'sanxiantai', 'amis', 'guardR'] },
      { len: 500, k: -0.0045, dy: 20, roll: [6, 2], L: 'paddy', R: 'hills', tags: ['balloons', 'paddies', 'farmhouse'] },
      { len: 520, k: 0.0048, dy: -14, L: 'paddy', R: 'paddy', tags: ['brownave', 'paddies', 'chishang'] },
      { len: 340, k: 0, L: 'paddy', R: 'grass', tags: ['paddies'] },
    ],
  },
  // 恆春半島東: the 199 over the dam at 牡丹, the old battlefield, 旭海's grassland, the dunes at 港仔, down to 滿州
  s4d: {
    label: '牡丹・旭海', name: '旭海', en: 'MUDAN · XUHAI', tod: ['day', 'golden'], pano: 'southcoast', clouds: 59, time: STAGE_TIME,
    traffic: { per100: 1.8, mix: { scooter: 3, sedan: 3, bus: 1, bluetruck: 2, pickup: 2, suv: 2, gravel: 1, logs: 1 } },
    children: ['s5g', 's5h'],
    sign: { L: ['佳樂水・龍磐', '台26', '港口吊橋'], R: ['鵝鑾鼻', '台26', '社頂・燈塔'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.2, L: 'hills', R: 'farm', tags: ['checkpoint', 'betelstand', 'onion'] },
      { len: 480, k: 0.005, dy: 32, roll: [6, 2], L: 'mountain', R: 'river', tags: ['mudan', 'stonehouse', 'totem'] },
      { len: 480, k: -0.0062, dy: 18, L: 'hills', R: 'hills', tags: ['shimen', 'tribalgate', 'guardR'] },
      { len: 520, k: 0.0058, dy: -36, L: 'mountain', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 560, k: -0.0045, dy: -14, roll: [5, 2], L: 'highland', R: 'cliff', tags: ['xuhai', 'guardR'] },
      { len: 520, k: 0.0042, L: 'grass', R: 'beach', tags: ['gangzai', 'fishvillage', 'tetrapods'] },
      { len: 560, k: -0.0064, dy: 26, L: 'tea', R: 'hills', tags: ['manzhou', 'teafarm', 'totem'] },
      { len: 480, k: 0.0036, dy: -20, L: 'farm', R: 'farm', tags: ['onion', 'farmhouse', 'betelstand'] },
      { len: 320, k: 0, L: 'grass', R: 'grass', tags: ['palmgroup'] },
    ],
  },
  // 墾丁・恆春: 車城's temple and the hot spring, the dunes at 海口, the old town's gates, the fire at 出火, the night market
  s4e: {
    label: '恆春・墾丁大街', name: '恆春', en: 'HENGCHUN', tod: ['day', 'golden'], pano: 'hengchun', clouds: 61, time: STAGE_TIME,
    traffic: { per100: 2.2, mix: { scooter: 4, sedan: 3, bus: 2, taxi: 1, suv: 2, wagon: 1, gravel: 1 } },
    children: ['s5i', 's5j'],
    sign: { L: ['貓鼻頭・關山', '台26・西岸', '白沙灣'], R: ['南灣・船帆石', '台26', '墾丁'] },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.2, L: 'farm', R: 'beach', tags: ['checkpoint', 'onion', 'palmgroup'] },
      { len: 520, k: 0.0036, dy: 8, L: 'grass', R: 'beach', tags: ['haikou', 'tetrapods', 'coastplants'] },
      { len: 480, k: -0.0052, dy: -8, roll: [4, 2], L: 'farm', R: 'water', tags: ['aquarium', 'onion', 'farmhouse'] },
      { len: 560, k: 0.0048, dy: 6, L: 'hills', R: 'farm', tags: ['oldgate', 'palmgroup', 'betelstand'] },
      { len: 440, k: -0.006, dy: 20, L: 'town', R: 'town', tags: ['townhouse', 'lamps', 'chuhuo', 'hengchunstreet'] },
      { len: 560, k: 0.0056, dy: -20, roll: [6, 3], L: 'farm', R: 'water', tags: ['longluan', 'onion', 'egrets'] },
      { len: 520, k: -0.0045, L: 'town', R: 'town', tags: ['nightmarket', 'neon', 'lamps', 'kentingarch'] },
      { len: 480, k: 0.004, dy: 10, L: 'town', R: 'bay', tags: ['beachshops', 'palmgroup', 'bathers'] },
      { len: 320, k: 0, L: 'grass', R: 'grass', tags: ['palmgroup'] },
    ],
  },
  // ---------------------------------------------------------------- row 5: the goals ----------------------------------------------------------------
  // 淡水・台北: the river mouth under 觀音山, the red fort and the old street, the lovers' bridge, 關渡's red arch, into the city to 101
  s5a: {
    label: '淡水・台北101', name: '台北101', en: 'TAIPEI 101', tod: ['golden', 'sunset'], pano: 'taipei', clouds: 67, time: STAGE_TIME, goal: '台北101',
    traffic: { per100: 2.4, mix: { scooter: 5, sedan: 4, taxi: 3, bus: 3, suv: 2, wagon: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.2, L: 'town', R: 'river', tags: ['checkpoint', 'danshui', 'townhouse', 'lamps'] },
      { len: 520, k: 0.0045, dy: 6, L: 'town', R: 'river', tags: ['fortsandomingo', 'townhouse', 'lamps'] },
      { len: 480, k: -0.0058, dy: -6, L: 'harbor', R: 'river', tags: ['loversbridge', 'sailboat', 'lamps'] },
      { len: 300, k: 0, dy: 16, L: 'water', R: 'water', bridge: 'arch', tags: ['guandu', 'bridgelamps'] },
      { len: 520, k: 0.0062, dy: -16, roll: [4, 2], L: 'city', R: 'city', tags: ['qilou', 'kerbtrees', 'lamps', 'overpass'] },
      { len: 560, k: -0.006, dy: 8, L: 'city', R: 'city', tags: ['citytower', 'qilou', 'lamps', 'taipeimrt'] },
      { len: 520, k: 0.005, dy: -8, L: 'city', R: 'city', tags: ['qilou', 'kerbtrees', 'lamps', 'ximending'] },
      { len: 440, k: 0, L: 'plaza', R: 'plaza', tags: ['goal', 'taipei101', 'royalpalm'] },
    ],
  },
  // 北海岸: 淡金公路 along the cliffs, kites at 石門, the black-and-white lighthouse, 金山's old street, the queen's head at 野柳
  s5b: {
    label: '北海岸・野柳', name: '野柳', en: 'YEHLIU', tod: ['golden', 'sunset'], pano: 'northcoast', clouds: 71, time: STAGE_TIME, goal: '野柳女王頭',
    traffic: { per100: 2.0, mix: { scooter: 3, sedan: 4, bus: 3, bluetruck: 1, suv: 2, wagon: 1, gravel: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'hills', R: 'cliff', tags: ['checkpoint', 'guardR', 'coastplants'] },
      { len: 520, k: 0.0052, dy: 20, roll: [5, 2], L: 'slope', R: 'cliff', tags: ['kites', 'guardR'] },
      { len: 480, k: -0.006, dy: -16, L: 'hills', R: 'shore', tags: ['fuguijiao', 'tetrapods', 'fishboats'] },
      { len: 560, k: 0.0048, dy: 10, L: 'town', R: 'harbor', tags: ['jinshan', 'townhouse', 'seafood', 'fishboats', 'lamps'] },
      { len: 520, k: -0.0064, dy: 24, L: 'slope', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 560, k: 0.0058, dy: -30, roll: [6, 2], L: 'hills', R: 'shore', tags: ['yehliurocks', 'tetrapods'] },
      { len: 480, k: -0.004, dy: 6, L: 'town', R: 'harbor', tags: ['townhouse', 'fishboats', 'seafood', 'lamps'] },
      { len: 420, k: 0, L: 'plaza', R: 'cliff', tags: ['goal', 'queenhead', 'pavilion'] },
    ],
  },
  // 日月潭: round the lake under its hills — the gondolas overhead, 文武廟's red walls, the pier at 水社, boats on the water
  s5c: {
    label: '日月潭・環湖公路', name: '日月潭', en: 'SUN MOON LAKE', tod: ['golden', 'sunset'], pano: 'nantou', clouds: 73, time: STAGE_TIME, goal: '日月潭水社碼頭',
    traffic: { per100: 1.8, mix: { scooter: 2, sedan: 3, bus: 4, suv: 2, wagon: 2, pickup: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'hills', R: 'lake', tags: ['checkpoint', 'sailboat', 'lakeboats'] },
      { len: 520, k: 0.0055, dy: 18, roll: [5, 2], L: 'mountain', R: 'lake', tags: ['ropeway', 'guardR'] },
      { len: 480, k: -0.0064, dy: -12, L: 'hills', R: 'lake', tags: ['wenwu', 'lakeboats'] },
      { len: 560, k: 0.006, dy: 22, L: 'tea', R: 'lake', tags: ['teafarm', 'guardR', 'lakeboats'] },
      { len: 520, k: -0.0058, dy: -20, roll: [6, 2], L: 'mountain', R: 'lake', tags: ['sailboat', 'coffee'] },
      { len: 560, k: 0.0048, dy: 10, L: 'town', R: 'lake', tags: ['townhouse', 'lamps', 'lakeboats', 'itashao'] },
      { len: 480, k: -0.005, dy: -10, L: 'hills', R: 'lake', tags: ['xiangshan', 'guardR'] },
      { len: 420, k: 0, L: 'plaza', R: 'lake', tags: ['goal', 'shuishe', 'lakeboats'] },
    ],
  },
  // 清境・合歡山: hairpins up through cabbage fields and chalets, sheep on the meadows, bare rock and the marker at 武嶺
  s5d: {
    label: '清境・合歡山', name: '合歡山', en: 'HEHUANSHAN', tod: ['golden', 'sunset'], pano: 'cingjing', clouds: 79, time: STAGE_TIME, goal: '武嶺',
    traffic: { per100: 1.6, mix: { scooter: 1, sedan: 3, bus: 3, suv: 3, wagon: 2, pickup: 2, bluetruck: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'cabbage', R: 'mountain', tags: ['checkpoint', 'cabbages', 'farmhouse'] },
      { len: 480, k: 0.0068, dy: 40, L: 'cabbage', R: 'highland', tags: ['cabbages', 'guardR'] },
      { len: 460, k: -0.0072, dy: 38, L: 'mountain', R: 'highland', tags: ['chalet', 'guardR'] },
      { len: 520, k: 0.0064, dy: 42, roll: [6, 2], L: 'highland', R: 'highland', tags: ['sheep', 'chalet'] },
      { len: 480, k: -0.007, dy: 36, L: 'highland', R: 'highland', tags: ['sheep', 'guardR'] },
      { len: 520, k: 0.0066, dy: 44, L: 'mountain', R: 'highland', tags: ['guardR', 'hemlock'] },
      { len: 480, k: -0.0068, dy: 30, roll: [5, 2], L: 'highland', R: 'highland', tags: ['hemlock', 'guardR'] },
      { len: 420, k: 0, dy: 10, L: 'highland', R: 'highland', tags: ['goal', 'wuling', 'pavilion'] },
    ],
  },
  // 花蓮・太魯閣: the pebbles of 七星潭, the red gate, the gorge's marble walls, the tunnel at 燕子口, the shrine with its waterfall
  s5e: {
    label: '花蓮・太魯閣', name: '太魯閣', en: 'TAROKO', tod: ['golden', 'sunset'], pano: 'hualien', clouds: 83, time: STAGE_TIME, goal: '太魯閣長春祠',
    traffic: { per100: 1.9, mix: { scooter: 2, sedan: 3, bus: 4, gravel: 3, bluetruck: 2, suv: 1, logs: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.2, L: 'town', R: 'pebble', tags: ['checkpoint', 'qixingtan', 'townhouse', 'bathers'] },
      { len: 520, k: 0.0048, dy: 10, roll: [4, 2], L: 'farm', R: 'river', tags: ['farmhouse', 'betelstand', 'truku'] },
      { len: 460, k: -0.0058, dy: 12, L: 'town', R: 'river', tags: ['tarokogate', 'townhouse', 'lamps'] },
      { len: 520, k: 0.0066, dy: 30, L: 'gorge', R: 'gorge', tags: ['marble', 'guardR'] },
      { len: 300, k: 0.001, dy: 12, L: 'cut', R: 'cut', tags: ['tunnel', 'portal'] },
      { len: 520, k: -0.0068, dy: 24, roll: [4, 2], L: 'gorge', R: 'gorge', tags: ['marble', 'swallowgrotto', 'guardR'] },
      { len: 480, k: 0.0062, dy: 28, L: 'gorge', R: 'gorge', tags: ['marble', 'guardR'] },
      { len: 520, k: -0.0064, dy: 18, roll: [5, 2], L: 'gorge', R: 'gorge', tags: ['marble', 'guardR'] },
      { len: 440, k: 0, dy: 6, L: 'river', R: 'gorge', tags: ['goal', 'changchun', 'marble'] },
    ],
  },
  // 蘇花・宜蘭: 清水斷崖 hanging over the Pacific, 南方澳's harbour and its bridge, the cold spring, onions of 三星 on the plain, 龜山島 off the coast
  s5f: {
    label: '蘇花・宜蘭', name: '宜蘭', en: 'YILAN', tod: ['golden', 'sunset'], pano: 'yilan', clouds: 89, time: STAGE_TIME, goal: '蘭陽博物館',
    traffic: { per100: 2.0, mix: { scooter: 2, sedan: 3, bus: 3, gravel: 3, bluetruck: 2, suv: 2, rebar: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'mountain', R: 'cliff', tags: ['checkpoint', 'guardR', 'coastplants'] },
      { len: 480, k: 0.0058, dy: 40, L: 'slope', R: 'cliff', tags: ['qingshui', 'guardR'] },
      { len: 440, k: -0.0068, dy: 30, roll: [5, 2], L: 'mountain', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 300, k: 0.001, dy: -10, L: 'cut', R: 'cut', tags: ['tunnel', 'portal'] },
      { len: 440, k: 0.0064, dy: -46, L: 'slope', R: 'shore', tags: ['guardR', 'tetrapods'] },
      { len: 480, k: -0.0058, dy: -14, L: 'town', R: 'harbor', tags: ['nanfangao', 'fishboats', 'seafood', 'townhouse', 'lamps'] },
      { len: 440, k: 0.0048, dy: 6, roll: [4, 2], L: 'town', R: 'farm', tags: ['coldspring', 'townhouse', 'farmhouse'] },
      { len: 480, k: -0.005, dy: -6, L: 'paddy', R: 'paddy', tags: ['paddies', 'scallions', 'farmhouse'] },
      { len: 460, k: 0.0045, L: 'farm', R: 'beach', tags: ['jiaoxi', 'palmgroup', 'turtleisland'] },
      { len: 400, k: 0, L: 'plaza', R: 'beach', tags: ['goal', 'lanyang', 'palm'] },
    ],
  },
  // 佳樂水・龍磐: 滿州 down to the river mouth and its footbridge, the wave-cut rocks, the sand blown up the cliff, the grassland on the edge
  s5g: {
    label: '佳樂水・龍磐', name: '龍磐公園', en: 'LONGPAN', tod: ['golden', 'sunset'], pano: 'hengchun', clouds: 91, time: STAGE_TIME, goal: '龍磐公園',
    traffic: { per100: 1.6, mix: { scooter: 3, sedan: 3, bus: 2, suv: 2, wagon: 1, pickup: 2 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'tea', R: 'river', tags: ['checkpoint', 'teafarm', 'totem'] },
      { len: 300, k: 0, dy: 10, L: 'water', R: 'water', bridge: 'girder', tags: ['ropebridge', 'bridgelamps'] },
      { len: 520, k: 0.0058, dy: -12, L: 'hills', R: 'shore', tags: ['jialeshui', 'tetrapods', 'coastplants'] },
      { len: 480, k: -0.0064, dy: 26, roll: [5, 2], L: 'slope', R: 'cliff', tags: ['guardR', 'coral'] },
      { len: 560, k: 0.006, dy: 20, L: 'hills', R: 'cliff', tags: ['fengchuisha', 'guardR'] },
      { len: 520, k: -0.0066, dy: -16, L: 'grass', R: 'cliff', tags: ['guardR', 'coastplants', 'hawks'] },
      { len: 560, k: 0.0048, dy: 24, roll: [6, 2], L: 'grass', R: 'cliff', tags: ['grassland', 'guardR'] },
      { len: 440, k: 0, dy: 6, L: 'grass', R: 'cliff', tags: ['goal', 'longpan', 'pavilion'] },
    ],
  },
  // 鵝鑾鼻: the monkeys of 社頂, the shell sand at 砂島, the lighthouse on its lawn, the southern tip of the island
  s5h: {
    label: '社頂・鵝鑾鼻', name: '鵝鑾鼻', en: 'ELUANBI', tod: ['golden', 'sunset'], pano: 'hengchun', clouds: 97, time: STAGE_TIME, goal: '鵝鑾鼻燈塔',
    traffic: { per100: 2.0, mix: { scooter: 4, sedan: 3, bus: 2, taxi: 1, suv: 2, wagon: 1, gravel: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'hills', R: 'farm', tags: ['checkpoint', 'palmgroup', 'onion'] },
      { len: 520, k: 0.0055, dy: 28, roll: [5, 2], L: 'mountain', R: 'hills', tags: ['sheding', 'monkeys', 'guardR'] },
      { len: 480, k: -0.0066, dy: -24, L: 'hills', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 560, k: 0.006, dy: -10, L: 'town', R: 'beach', tags: ['shadao', 'beachshops', 'bathers'] },
      { len: 520, k: -0.0058, dy: 16, L: 'grass', R: 'cliff', tags: ['guardR', 'coral', 'kentingpark'] },
      { len: 560, k: 0.0064, dy: -12, roll: [6, 2], L: 'town', R: 'bay', tags: ['beachshops', 'palmgroup', 'bathers', 'sailboat'] },
      { len: 520, k: -0.0045, dy: 8, L: 'grass', R: 'cliff', tags: ['palmgroup', 'guardR', 'southpoint'] },
      { len: 420, k: 0, dy: -2, L: 'plaza', R: 'plaza', tags: ['goal', 'lighthouse', 'palm'] },
    ],
  },
  // 貓鼻頭・關山: 後灣's fishermen, the divers of 萬里桐, 白沙灣, the cat rock, the boulder on the headland at sunset
  s5i: {
    label: '白沙・貓鼻頭', name: '關山夕照', en: 'GUANSHAN SUNSET', tod: ['golden', 'sunset'], pano: 'westcape', clouds: 101, time: STAGE_TIME, goal: '關山夕照',
    traffic: { per100: 1.7, mix: { scooter: 3, sedan: 3, bus: 1, pickup: 2, suv: 2, wagon: 1, logs: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 1.8, L: 'farm', R: 'beach', tags: ['checkpoint', 'palmgroup', 'tetrapods'] },
      { len: 520, k: 0.0048, dy: 10, L: 'hills', R: 'beach', tags: ['fishvillage', 'coral', 'palmgroup'] },
      { len: 480, k: -0.006, dy: -8, roll: [4, 2], L: 'town', R: 'shore', tags: ['wanlitong', 'beachshops', 'bathers'] },
      { len: 560, k: 0.0062, dy: 30, L: 'slope', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 520, k: -0.0066, dy: -26, L: 'hills', R: 'bay', tags: ['palmgroup', 'bathers', 'baisha'] },
      { len: 560, k: 0.0058, dy: 18, roll: [6, 2], L: 'grass', R: 'cliff', tags: ['catrock', 'guardR', 'coral'] },
      { len: 520, k: -0.0045, dy: 24, L: 'hills', R: 'cliff', tags: ['guardR', 'coastplants', 'hongchaikeng'] },
      { len: 420, k: 0, dy: 6, L: 'plaza', R: 'cliff', tags: ['goal', 'guanshan', 'flyrock'] },
    ],
  },
  // 南灣・船帆石: the plant's domes, the bay full of swimmers, 小灣, the sail rock standing off the beach
  s5j: {
    label: '南灣・船帆石', name: '船帆石', en: 'SAIL ROCK', tod: ['golden', 'sunset'], pano: 'hengchun', clouds: 103, time: STAGE_TIME, goal: '船帆石',
    traffic: { per100: 2.2, mix: { scooter: 4, sedan: 3, bus: 2, taxi: 2, suv: 2, wagon: 1 } },
    sections: [
      { len: 360, k: 0, lanes: 3, sh: 2.0, L: 'town', R: 'bay', tags: ['checkpoint', 'beachshops', 'bathers', 'palmgroup'] },
      { len: 560, k: 0.0045, dy: 6, L: 'hills', R: 'bay', tags: ['nuke', 'bathers', 'surf', 'jetski'] },
      { len: 480, k: -0.0058, dy: -6, roll: [4, 2], L: 'town', R: 'bay', tags: ['surf', 'beachshops', 'bathers', 'nanwan'] },
      { len: 520, k: 0.0064, dy: 24, L: 'slope', R: 'cliff', tags: ['guardR', 'coastplants'] },
      { len: 560, k: -0.0062, dy: -22, L: 'town', R: 'beach', tags: ['xiaowan', 'beachshops', 'bathers', 'palmgroup'] },
      { len: 520, k: 0.0055, dy: 14, roll: [6, 2], L: 'hills', R: 'cliff', tags: ['guardR', 'coral', 'frogrock'] },
      { len: 480, k: -0.005, dy: -10, L: 'grass', R: 'beach', tags: ['palmgroup', 'bathers', 'bananabay'] },
      { len: 420, k: 0, dy: 2, L: 'plaza', R: 'beach', tags: ['goal', 'sailrock', 'palm'] },
    ],
  },
};
// left / right child order in a fork is the side of the road it peels off to
for (const id in STAGES) STAGES[id].id = id;

// ---------- the route tree: every stage laid into the world once per path that reaches it ----------
const ROUTE = { root: null, pieces: [] };
function layPiece(stageId, start, opts) {
  const p = new Piece(stageId, start, opts);
  ROUTE.pieces.push(p);
  const d = p.def;
  if (d.children) {
    const e = p.end, rx = Math.cos(e.h), rz = Math.sin(e.h), off = p.forkOff, [cl, cr] = p.forkLanes;
    // the left branch keeps the left shoulder, the right one the right shoulder; each grows the other after they part
    const csL = { W: (cl * LANE) / 2, SH: 0, M: e.cs.M, O: 0 };
    const csR = { W: (cr * LANE) / 2, SH: e.cs.SH, M: 0, O: 0 };
    const L = layPiece(d.children[0], { x: e.x + rx * off[0], y: e.y, z: e.z + rz * off[0], h: e.h }, { side: -1, parent: p, startCS: csL, gS: p.gS + p.L });
    const R = layPiece(d.children[1], { x: e.x + rx * off[1], y: e.y, z: e.z + rz * off[1], h: e.h }, { side: 1, parent: p, startCS: csR, gS: p.gS + p.L });
    p.children = [L, R];
    // how far each child's inner ground may reach before meeting its sibling's
    for (const [c, o] of [[L, R], [R, L]]) {
      c.innerFree = new Float32Array(c.N);
      for (let i = 0; i < c.N; i++) {
        const j = Math.min(i, o.N - 1), dx = c.X[i] - o.X[j], dz = c.Z[i] - o.Z[j];
        const sep = Math.sqrt(dx * dx + dz * dz);
        const mine = c.side < 0 ? c.outerR(i) : -c.outerL(i), theirs = o.side < 0 ? o.outerR(j) : -o.outerL(j);
        c.innerFree[i] = Math.max(0, (sep - mine - theirs) / 2 - 0.5);
      }
    }
  } else if (d.next) {
    const e = p.end;
    p.next = layPiece(d.next, { x: e.x, y: e.y, z: e.z, h: e.h }, { parent: p, startCS: e.cs, gS: p.gS + p.L });
  }
  return p;
}
function buildRoute() {
  ROUTE.pieces.length = 0;
  ROUTE.root = layPiece('s1', { x: 0, y: 3, z: 0, h: 0 }, {});
  return ROUTE.root;
}
