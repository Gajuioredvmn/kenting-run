# 衝向寶島 – working notes
- `src/head.html`, `src/body.html`, `src/js/*.js` (joined in name order) -> `build.py` -> `index.html`. Pictures and music carry `?v=<hash of assets/>`.
- Renderer (WebGL2, 360 rows, FOC 394.7, horizon row 149): the land is a mesh of cross-sections in (metres along, aside, up) put through the classic
  road projection; pictures are instanced cards, walls and rails are quads in road space. Pieces are dressed in small steps ahead of the car (`decorAhead`).
- Every stretch of road owns only the ground nearer to it than to any other stretch (`shareLand` in `11_ground.js`); without it hills cross the road.
- Art: `tools/art/*.py` render with Blender's `bpy` to `art/out/*` (not in the repo), `tools/pack.py` turns them into hard pixels and pages in `assets/`.
  Car pictures are grey; colours, lamps and plates are put on in the shader from the mask pages. Frames are turned the other way round (+ yaw in the game = nose right).
- Music: `tools/song.py` records the patterns in `55_radio.js` into seamless loops; the page plays the live band only if a tape cannot be fetched.
- Tests: `tools/final.py` (whole page, all cars and goals), `tools/survey.py` (stills of places), `tools/drive.py` (stills of a drive), `tools/net.py` (two pages in one room, needs a local PeerJS server).
