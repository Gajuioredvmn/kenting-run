"""a sheet of cars in the race and in the shed: cars2.py out.png rosso,vespa [yaws]"""
import sys, base64, io; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *; from PIL import Image
ids = sys.argv[2].split(','); serve(); AS = '/assets2/'; s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS).replace('<script>', f"<script>window.__assets='{AS}';window.__keepFrame=true;window.__SS=2;window.__fullcars=1;</script><script>", 1); open(ROOT+'/test/c.html', 'w', encoding='utf-8').write(s)
with sync_playwright() as p:
    b, pg, errs = launch(p, 844, 390, 2, True); pg.set_default_timeout(200000); boot(pg, 'http://127.0.0.1:8123/test/c.html'); I = []
    pg.evaluate("__kr.halt(true);__kr.exec('show(null);startPlay();IGN.on=false;RACE.state=\"run\";RACE.countdown=0;HUD.show=false;for(let i=0;i<30;i++){tick(1/60)}1')")
    for id in ids:
        pg.evaluate("id=>__kr.exec(`(async()=>{const i=CARS.findIndex(c=>c.id==='${id}');UI.sel=i;RACE.carIdx=i;await carArt('${id}').load;await carArt('${id}','turn').load;1})()`)", id)
        for q in [('0', 'idle', 0), ('-27', 'idle', 1), ('27', 'vee', 2), ('-62', 'idle', 0), ('112', 'scared', 0), ('180', 'idle', 0)]:
            u = pg.evaluate("([id,y,ps,ph])=>__kr.exec(`(()=>{HUD.carVisible=false;const k=lookPass;renderFrame(todFor(CV.p,CV.s));drawCarAt('${id}',X0,262,{yaw:${y},roll:0,pivot:1,hop:0,z:6,k:1.25,pose:'${ps}',ph:${ph},lean:0,bob:0,brake:${y==0?1:0},lit:1,look:carLook('${id}'),spin:0});lookPass({speed:0});HUD.carVisible=true;return view.toDataURL('image/jpeg',.94)})()`)", [id, *q]); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); I.append(im.crop((im.width//2-370, 170, im.width//2+370, 700)).resize((444, 318), Image.LANCZOS))
    w, h = I[0].size; S = Image.new('RGB', (w*6, h*len(ids)))
    for k, i in enumerate(I): S.paste(i, (k % 6*w, k//6*h))
    S.save(sys.argv[1]); print(errs[:4]); b.close()
