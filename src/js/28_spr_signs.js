// ===================== signs with words on them, drawn when the game starts onto a page of their own =====================
const SIGHTS = [
    ['kpmc', '高雄流行音樂中心', 'Kaohsiung Music Center'], ['harborbridge', '大港橋', 'Great Harbor Bridge'], ['pier2', '駁二藝術特區', 'Pier-2 Art Center'],
    ['dome', '美麗島站', 'Formosa Boulevard'], ['pagodas', '蓮池潭・龍虎塔', 'Dragon & Tiger Pagodas'], ['lrt', '高雄輕軌', 'Kaohsiung LRT'], ['tower85', '85 大樓', '85 Sky Tower'],
    ['underpass', '地下道', 'Underpass'], ['tunnel', '過港隧道', 'Cross-Harbour Tunnel'], ['cijin', '旗津', 'Cijin'], ['cijinlight', '旗後燈塔・砲台', 'Cihou Lighthouse'],
    ['rainbow', '彩虹教堂', 'Rainbow Church'], ['windmills', '旗津風車公園', 'Windmill Park'], ['ferry', '旗津渡輪', 'Cijin Ferry'],
    ['tuna', '東港黑鮪魚', 'Donggang Bluefin'], ['donglong', '東港東隆宮', 'Donglong Temple'], ['dapeng', '大鵬灣跨海大橋', 'Dapeng Bay Bridge'], ['liuqiu', '小琉球', 'Liuqiu Island'],
    ['fangliao', '枋寮', 'Fangliao'], ['mango', '枋山愛文芒果', 'Fangshan Mango'], ['sandimen', '三地門', 'Sandimen'], ['glassbridge', '山川琉璃吊橋', 'Shanchuan Glass Bridge'], ['dawu', '大武山', 'Mt. Dawu'],
    ['aquarium', '國立海洋生物博物館', 'Aquarium'], ['guanshan', '關山夕照', 'Guanshan Sunset'], ['baisha', '白沙灣', 'Baisha Bay'], ['houbihu', '後壁湖', 'Houbihu Harbour'], ['maobitou', '貓鼻頭', 'Maobitou'],
    ['hengchun', '恆春古城', 'Hengchun Old Town'], ['kenting', '墾丁大街', 'Kenting Street'], ['nanwan', '南灣', 'Nanwan Beach'], ['sailrock', '船帆石', 'Sail Rock'], ['eluanbi', '鵝鑾鼻燈塔', 'Eluanbi Lighthouse'], ['longpan', '龍磐公園', 'Longpan Park'],
    ['weiwuying', '衛武營', 'Weiwuying Arts Center'], ['buddha', '佛光山佛陀紀念館', 'Fo Guang Shan'], ['ferris', '義大世界', 'E-DA World'], ['gaoping', '高屏溪斜張橋', 'Gaoping Bridge'], ['wanluan', '萬巒豬腳', 'Wanluan Pork Knuckle'],
    ['shouka', '壽卡鐵馬驛站', 'Shouka Station'], ['mudan', '牡丹水庫', 'Mudan Reservoir'], ['xuhai', '旭海草原', 'Xuhai Grassland'], ['dongyuan', '東源水上草原', 'Dongyuan Wetland'],
    ['hakka', '佳冬蕭家古厝', 'Xiao Family House'], ['haikou', '海口沙漠', 'Haikou Dunes'], ['jialeshui', '佳樂水', 'Jialeshui'], ['ropebridge', '港口吊橋', 'Gangkou Bridge'], ['manzhou', '滿州', 'Manzhou'], ['gangzai', '港仔大沙漠', 'Gangzai Dunes'],
    ['longluan', '龍鑾潭', 'Longluan Lake'], ['wanlitong', '萬里桐', 'Wanlitong'], ['linbian', '林邊', 'Linbian'], ['fengchuisha', '風吹砂', 'Fengchuisha'],
    ['lrtxing', '輕軌平交道', 'LRT Crossing'], ['fuan', '車城福安宮', 'Fuan Temple'], ['sichongxi', '四重溪溫泉', 'Sichongxi Hot Spring'], ['chuhuo', '出火', 'Chuhuo Fire'], ['nuke', '核三廠', 'Maanshan Plant'], ['kentingpark', '墾丁國家公園', 'Kenting National Park'], ['southpoint', '台灣最南點', 'Southernmost Point'],
    ['okgoat', '岡山羊肉', 'Gangshan Mutton'], ['sugarfactory', '橋頭糖廠', 'Qiaotou Sugar Factory'], ['tomato', '路竹番茄', 'Luzhu Tomatoes'], ['pineapples', '關廟鳳梨', 'Guanmiao Pineapples'],
    ['xigang', '西港刈香', 'Xigang Pilgrimage'], ['chikan', '赤崁樓', 'Chihkan Tower'], ['confucius', '台南孔廟', 'Confucius Temple'], ['anping', '安平古堡', 'Anping Fort'],
    ['saltmountain', '七股鹽山', 'Qigu Salt Mountain'], ['crystalchurch', '北門水晶教堂', 'Crystal Church'], ['beehive', '鹽水蜂炮', 'Yanshui Beehive Fireworks'], ['budai', '布袋漁港', 'Budai Harbour'],
    ['lukang', '鹿港老街・天后宮', 'Lukang Old Street'], ['fountain', '嘉義噴水池', 'Chiayi Fountain'], ['chickenrice', '嘉義火雞肉飯', 'Chiayi Turkey Rice'], ['xingang', '新港奉天宮', 'Xingang Mazu Temple'],
    ['teafarm', '高山茶園', 'Mountain Tea'], ['fenqihu', '奮起湖', 'Fenqihu'], ['alitrain', '阿里山森林鐵路', 'Alishan Forest Railway'], ['sakura', '阿里山櫻花', 'Alishan Cherry Blossom'], ['cypress', '阿里山神木', 'Alishan Sacred Trees'],
    ['donggang', '東港迎王', 'Donggang King Boat'], 
    ['bagua', '八卦山大佛', 'Bagua Mountain Buddha'], ['gaomei', '高美濕地', 'Gaomei Wetlands'], ['zhenlan', '大甲鎮瀾宮', 'Dajia Jenn Lann Temple'], ['dajia', '大甲媽祖遶境', 'Dajia Mazu Pilgrimage'], ['sanyi', '三義木雕', 'Sanyi Wood Carving'], ['tung', '客家桐花', 'Tung Blossom'],
    ['jiji', '集集車站', 'Jiji Station'], ['greentunnel', '集集綠色隧道', 'Jiji Green Tunnel'], ['snakekiln', '水里蛇窯', 'Shuili Snake Kiln'], ['checheng', '車埕', 'Checheng'], ['plum', '信義梅子', 'Xinyi Plums'],
    ['duoliang', '多良車站', 'Duoliang Station'], ['jinlun', '金崙溫泉', 'Jinlun Hot Spring'], ['daylilies', '太麻里金針花', 'Taimali Daylilies'], ['sugarapple', '台東釋迦', 'Taitung Sugar Apple'], ['tiehua', '鐵花村', 'Tiehua Village'], ['balloons', '鹿野高台熱氣球', 'Luye Balloons'], ['brownave', '池上伯朗大道', 'Mr. Brown Avenue'], ['chishang', '池上便當', 'Chishang Lunchbox'],
    ['shimen', '石門古戰場', 'Shimen Battlefield'], 
    ['hengchunstreet', '恆春老街', 'Hengchun Old Street'], 
    ['danshui', '淡水老街', 'Tamsui Old Street'], ['fortsandomingo', '淡水紅毛城', 'Fort San Domingo'], ['loversbridge', '漁人碼頭情人橋', 'Lovers Bridge'], ['guandu', '關渡大橋', 'Guandu Bridge'], ['taipeimrt', '台北捷運', 'Taipei Metro'], ['ximending', '西門町', 'Ximending'], ['taipei101', '台北101', 'Taipei 101'],
    ['kites', '石門風箏', 'Shimen Kites'], ['fuguijiao', '富貴角燈塔', 'Fuguijiao Lighthouse'], ['jinshan', '金山老街', 'Jinshan Old Street'], ['yehliu', '野柳地質公園', 'Yehliu Geopark'], ['queenhead', '女王頭', "Queen's Head"],
    ['ropeway', '日月潭纜車', 'Sun Moon Lake Ropeway'], ['wenwu', '文武廟', 'Wenwu Temple'], ['itashao', '伊達邵', 'Ita Thao'], ['xiangshan', '向山遊客中心', 'Xiangshan Centre'], ['shuishe', '水社碼頭', 'Shuishe Pier'],
    ['cabbages', '高山高麗菜', 'Highland Cabbage'], ['cingjing', '清境農場', 'Cingjing Farm'], ['sheep', '青青草原綿羊', 'Cingjing Sheep'], ['hehuan', '合歡山', 'Hehuanshan'], ['wuling', '武嶺 3275m', 'Wuling'],
    ['taitunglandmark', '台東海濱公園', 'Taitung Seaside Park'], ['xiaoyeliu', '小野柳', 'Xiaoyeliu'], ['dulan', '都蘭', 'Dulan'], ['amis', '阿美族部落', 'Amis Village'], ['jinzun', '金樽', 'Jinzun'], ['chenggong', '成功漁港・旗魚', 'Chenggong Harbour'], ['sanxiantai', '三仙台', 'Sanxiantai'],
    ['qixingtan', '七星潭', 'Qixingtan'], ['qingshui', '清水斷崖', 'Qingshui Cliff'], ['tarokogate', '太魯閣', 'Taroko'], ['truku', '太魯閣族', 'Truku Village'], ['swallowgrotto', '燕子口', 'Swallow Grotto'], ['changchun', '長春祠', 'Eternal Spring Shrine'],
    ['grassland', '龍磐大草原', 'Longpan Grassland'],
    ['nanfangao', '南方澳漁港・跨港大橋', 'Nanfangao Harbour'], ['coldspring', '蘇澳冷泉', 'Suao Cold Spring'], ['scallions', '三星蔥', 'Sanxing Scallions'], ['jiaoxi', '礁溪溫泉', 'Jiaoxi Hot Spring'], ['turtleisland', '龜山島', 'Turtle Island'], ['lanyang', '蘭陽博物館', 'Lanyang Museum'],
    ['ontracks', '前方上鐵軌・小心火車', 'RAILWAY AHEAD'],
    ['sheding', '社頂自然公園', 'Sheding Park'], ['shadao', '砂島', 'Shadao'], ['hongchaikeng', '紅柴坑', 'Hongchaikeng'], ['nanwan', '南灣', 'Nanwan'], ['xiaowan', '小灣', 'Xiaowan'], ['bananabay', '香蕉灣', 'Banana Bay'],
];
const SIGN_FONT = '"KR Sign","Noto Sans TC","PingFang TC",sans-serif';
function signPages() {
  const c = canvas(2048, 2048), g = c.getContext('2d'), l = canvas(1024, 1024), lg = l.getContext('2d'), PG = ATLAS.scenery.n; let X = 6, Y = 6, rowH = 0; lg.scale(0.5, 0.5); g.textBaseline = 'middle'; g.lineJoin = 'round';
  const place = (name, w, h, ppm, o, draw, glow) => {
    if (X + w + 6 > 2048) { X = 6; Y += rowH + 8; rowH = 0; } g.save(); g.translate(X, Y); draw(g, w, h); g.restore(); if (glow) { lg.fillStyle = 'rgb(' + glow + ',' + glow + ',' + glow + ')'; lg.fillRect(X, Y, w, o.glowH || h); }
    const S = { id: SPRL.length, name, pg: PG, x: X, y: Y, w, h, ppm, ax: 0.5, base: 1, ww: w / ppm, wh: h / ppm, up: h / ppm, sway: 0, collide: 0.1, flat: !!o.flat }; Object.assign(S, o.set || {}); SPR[name] = S; SPRL.push(S); X += w + 8; rowH = Math.max(rowH, h);
  };
  const fit = (g, t, x, y, size, maxW, col, al) => { g.font = '900 ' + size + 'px ' + SIGN_FONT; const w = g.measureText(t).width; g.fillStyle = col; g.textAlign = al || 'center'; g.save(); g.translate(x, y); if (w > maxW) g.scale(maxW / w, 1); g.fillText(t, 0, 0); g.restore(); };
  const post = (g, x, y0, y1) => { g.fillStyle = '#6f7780'; g.fillRect(x - 3, y0, 6, y1 - y0); g.fillStyle = '#c2c8ce'; g.fillRect(x - 3, y0, 2, y1 - y0); };
  const plate = (g, w, h, base, rim) => { g.fillStyle = '#23272c'; g.fillRect(0, 0, w, h); g.fillStyle = rim || '#f6f5ee'; g.fillRect(1, 1, w - 2, h - 2); g.fillStyle = base; g.fillRect(4, 4, w - 8, h - 8); g.fillStyle = 'rgba(255,255,255,.10)'; g.fillRect(4, 4, w - 8, (h - 8) * 0.42); };
  // brown sight signs: the name, the English under it, an arrow on the road's side
  for (const [id, zh, en] of SIGHTS) place('sight_' + id, 148, 116, 40, { glowH: 62 }, (g, w, h) => { post(g, 30, 50, h); post(g, w - 30, 50, h); plate(g, w, 62, id === 'ontracks' ? '#f2b81a' : '#7a4a22'); const k = id === 'ontracks' ? '#17171b' : '#fff'; fit(g, zh, w / 2, 25, 27, w - 18, k); fit(g, en, w / 2, 48, 12, w - 18, id === 'ontracks' ? '#17171b' : '#f0dcb8'); }, 60);
  // fork signs: green, the route on a shield, where it goes
  for (const id in STAGES) { const sg = STAGES[id].sign; if (!sg) continue; for (const d of [-1, 1]) { const L = d < 0 ? sg.L : sg.R; place('fork_' + id + (d < 0 ? '_L' : '_R'), 236, 132, 40, {}, (g, w, h) => {
      plate(g, w, h, '#0c7446'); const ax = d < 0 ? 30 : w - 30, tx = d < 0 ? 62 : 14, tw = w - 80; g.strokeStyle = '#fff'; g.lineWidth = 9; g.beginPath(); g.moveTo(ax, h - 16); g.lineTo(ax, 58); g.lineTo(ax + d * 10, 40); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(ax + d * 22, 16); g.lineTo(ax + d * 24, 50); g.lineTo(ax - d * 6, 34); g.fill();
      fit(g, L[0], tx, 34, 33, tw, '#fff', 'left'); g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(tx, 56, tw, 2); fit(g, L[1], tx, 77, 24, tw, '#fff', 'left'); fit(g, L[2], tx, 107, 21, tw, '#ffe89a', 'left'); }, 70); } }
  place('gore', 120, 130, 40, { set: { collide: 0.5 } }, (g, w, h) => { post(g, w / 2, 60, h); plate(g, w, 64, '#f4c21a', '#17171b'); g.strokeStyle = '#17171b'; g.lineWidth = 9; for (const s of [-1, 1]) for (const o of [16, 36]) { g.beginPath(); g.moveTo(w / 2 + s * (o - 8), 12); g.lineTo(w / 2 + s * (o + 8), 32); g.lineTo(w / 2 + s * (o - 8), 52); g.stroke(); } }, 90);
  // paint on the road
  const road = (name, w, h, f) => place(name, w, h, 32, { flat: true }, (g, W, H) => { f(g, W, H); // worn: specks missing
    g.globalCompositeOperation = 'destination-out'; const r = mulberry(strSeed(name)); for (let i = 0; i < W * H / 26; i++) { g.globalAlpha = 0.25 + r() * 0.5; g.fillRect(r() * W | 0, r() * H | 0, 1 + r() * 2, 1 + r() * 3); } g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; });
  for (const t of ['慢', '墾', '丁', '減', '速', '往', '台', '北', '東', '花', '蓮', '港', '南', '6', '7', '0']) road('w_' + t, 72, 160, (g, w, h) => { g.save(); g.scale(1, h / 78); fit(g, t, w / 2, 40, 70, w - 4, '#f4f2ea'); g.restore(); });
  road('w_up', 44, 170, (g, w, h) => { g.fillStyle = '#f4f2ea'; g.fillRect(w / 2 - 5, 62, 10, h - 64); g.beginPath(); g.moveTo(w / 2, 2); g.lineTo(w - 6, 68); g.lineTo(6, 68); g.fill(); });
  for (const s of [-1, 1]) road(s < 0 ? 'w_left' : 'w_right', 76, 170, (g, w, h) => { if (s > 0) { g.translate(w, 0); g.scale(-1, 1); } g.fillStyle = '#f4f2ea'; g.fillRect(48, 60, 10, h - 62); g.beginPath(); g.moveTo(58, 60); g.quadraticCurveTo(56, 36, 34, 34); g.lineTo(34, 46); g.quadraticCurveTo(48, 48, 48, 66); g.fill(); g.beginPath(); g.moveTo(4, 40); g.lineTo(36, 10); g.lineTo(36, 70); g.fill(); });
  road('w_check', 128, 64, (g, w, h) => { for (let j = 0; j < 4; j++) for (let i = 0; i < 8; i++) { g.fillStyle = (i + j) & 1 ? '#1c1c20' : '#f4f2ea'; g.fillRect(i * 16, j * 16, 16, 16); } });
  road('w_zebra', 128, 96, (g, w, h) => { g.fillStyle = '#f4f2ea'; for (let i = 0; i < 4; i++) g.fillRect(4 + i * 32, 0, 18, h); });
  road('w_stop', 128, 14, (g, w, h) => { g.fillStyle = '#f4f2ea'; g.fillRect(0, 0, w, h); });
  road('w_box', 96, 60, (g, w, h) => { g.strokeStyle = '#f4f2ea'; g.lineWidth = 4; g.strokeRect(2, 2, w - 4, h - 4); });
  // railway beds, seen from above: ballast, sleepers, two rails; and the tram's lawn
  const track = (name, wm, lawn) => place(name, wm * 32, 128, 32, { flat: true }, (g, W, H) => { const r = mulberry(5); g.fillStyle = lawn ? '#5aa03e' : '#857b70'; g.fillRect(0, 0, W, H); for (let i = 0; i < W * H / 9; i++) { g.fillStyle = lawn ? ['#3f8430', '#6cb44a', '#86c85c', '#4c9438'][r() * 4 | 0] : ['#6a6158', '#9a9084', '#b0a698', '#5a524a'][r() * 4 | 0]; g.fillRect(r() * W | 0, r() * H | 0, 2, lawn ? 3 : 2); } const c = lawn ? [W * 0.30, W * 0.70] : [W / 2]; for (const x of c) { if (!lawn) for (let y = 3; y < H; y += 21.33) { g.fillStyle = '#4c423a'; g.fillRect(x - 40, y | 0, 80, 9); g.fillStyle = '#9c948a'; g.fillRect(x - 39, y | 0, 78, 7); } for (const s of [-23, 23]) { g.fillStyle = lawn ? '#8a857a' : '#4a4038'; g.fillRect(x + s - 4, 0, 8, H); g.fillStyle = '#d8dee4'; g.fillRect(x + s - 2, 0, 4, H); } } });
  track('w_track', 4, false); track('w_lawntrack', 8, true);
  return [c, l];
}
