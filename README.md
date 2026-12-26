# 衝向寶島 FORMOSA RUN

從高雄港出發，開到台灣十個終點的 2D 手繪風公路賽車（原名「衝向墾丁」）。

- 遊玩：https://gajuioredvmn.github.io/kenting-run/ （手機請橫著拿）
- Android APK：右邊 Releases 的 `FormosaRun.apk`，每次更新自動重建
- 另一個遊戲「港都漫遊」在 `kaohsiung/`

## 怎麼開

| | 手機 | 電腦 |
|---|---|---|
| 轉彎 | 左右按鍵、拖拉滑桿或傾斜手機（設定裡選） | ← → 或 A D |
| 油門／煞車 | 右下兩顆；可以改成自動加油 | ↑ ↓ |
| 手排 | 升檔／降檔鍵，或 H 檔手勢 | E／Q、1–6 |
| 氮氣、道具 | 右上橘色按鈕 | N |
| 休息 | 右上 P | P 或 Esc |

## 內容

五站接力、二十二段路、十個終點、十台敞篷車（二十位乘客）、改裝和烤漆、對手車、一百多個景點紀念章、白天／傍晚／夜衝／西北雨、環島挑戰、八人連線、每台車每個終點各一段結局。

## 檔案

- `index.html`：`python3 build.py` 把 `src/` 合成的一頁，不要直接改它
- `src/js/`：程式（依檔名順序接起來）；`src/head.html` 樣式、`src/body.html` 骨架
- `assets/`：圖、字型、音樂。每張圖先用 `tools/art/`（Blender 的 Python 模組 `bpy`）算出形狀、光線和深度，再照著勾墨線、上色：風景用 `brush.py`，車子用 `paintcar.py`（`fleet.py` 是十台敞篷車、`crew2.py` 是車上的人、`traffic2.py` 是路上其他車）；最後用 `tools/pack2.py`、`pack3.py`、`pack3t.py` 拼頁。音樂由 `tools/song.py` 用遊戲裡的樂器錄成
- `android/`：把同一頁包成 APK 的外殼

字型都是開源授權（SIL OFL）：霞鶩漫黑 LXGW Marker Gothic、芫荽 Iansui。
