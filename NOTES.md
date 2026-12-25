# 衝向寶島 – working notes
- `src/head.html`, `src/body.html`, `src/js/*.js` (joined in name order) -> `build.py` -> `index.html`. Pictures and music carry `?v=<hash of assets/>`.
- Look: hand drawn, ink and gouache (since 1.1).  Everything is measured on a sheet 360 rows high (`RH`), drawn `SS` times finer (up to 2.5, less when a phone is slow: `fineWatch`).
  Focal length 394.7, horizon row 149; the land is a mesh of cross-sections in (metres along, aside, up) put through the classic road projection; pictures are instanced cards, walls and rails quads in road space.
- The shaders draw too: `uBrush` (brush.webp: R dry hairs, G dabs, B paper tooth) drags every edge of colour; `FS_INK` puts a pen line on ridges from the depth buffer; `FS_LOOK` lets the lines breathe eight times a second, adds paper and speed strokes.
- Every stretch of road owns only the ground nearer to it than to any other stretch (`shareLand` in `11_ground.js`). Only what belongs in water may stand in it (`WATER_OK`).
- Art pipeline: `tools/art/gen_*.py`, `traffic.py`, `cars.py` model things in Blender's `bpy`; `inkpass.py` renders pages an artist needs (normals, ids, depth, own colour, sun, sky) at 4x -> `art/ink/`;
  `brush.py` (scenery) and `drawcar.py` (vehicles) turn those into drawings at 2x; `plants.py`, `ground2.py`, `pano2.py`, `signs2.py` paint directly; `pack2.py` makes the pages in `assets/`.
  Order: `ink_all.py 0/1`, `ink_traffic.py 0/1`, `ink_cars.py`, `ink_ui.py`, `draw_ui.py`, `ground2.py`, `pano2.py`, `plants.py`, `../signs.py`, `signs2.py`, `../pack2.py`, `../fonts2.py`, `../icon.py`.
- Car paint is grey in the pages; colours, lamps and plates go on in the shader from the mask pages. Crew sit between the two halves of the car (mask G >= .5 = nearer than their heads).
- Music: `tools/song.py` records the patterns in `55_radio.js` into seamless loops; the page plays the live band only if a tape cannot be fetched.
- Tests: `tools/final.py` (whole page, all cars and goals), `tools/pl.py` (stills of places), `tools/st.py` (stills of a drive), `tools/cars2.py` (cars), `tools/net.py` (two pages in one room, needs a local PeerJS server).
