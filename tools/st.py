"""stills from a real drive by the bot at full fineness: st.py out.png FORKS t0 dt n [--js=] [--cols=] [--scale=] [--touch=1] [--goto=s1,300]"""
import sys, base64, io; sys.path.insert(0, '/home/claude/kr/tools'); from shot import *; from PIL import Image
a = [x for x in sys.argv[1:] if not x.startswith('--')]; o = dict(x[2:].split('=', 1) for x in sys.argv[1:] if x.startswith('--')); serve(); AS = o.get('assets', '/assets2/'); sc = float(o.get('scale', .55)); cols = int(o.get('cols', 2)); FS = float(o.get('ss', 2))
s = open(ROOT+'/index.html', encoding='utf-8').read().replace('assets/', AS).replace('<script>', f"<script>window.__assets='{AS}';window.__keepFrame=true;window.__SS={FS};</script><script>", 1); open(ROOT+'/test/d.html', 'w', encoding='utf-8').write(s)
with sync_playwright() as p:
    b, pg, errs = launch(p, 844, 390, 2, True); pg.set_default_timeout(400000); 
    try: boot(pg, 'http://127.0.0.1:8123/test/d.html')
    except Exception: print(errs[:6]); raise SystemExit
    pg.wait_for_timeout(300)
    pg.evaluate("__kr.halt(true);__kr.exec(%r)" % ("show(null);"+o.get('js', '')+";startPlay();IGN.on=false;RACE.state='countdown';RACE.countdown=.01;BOT.on=true;BOT.forks=%s;BOT.forkI=0;BOT.skill=1;1" % list(a[1]))); I = []; t0, dt, n = float(a[2]), float(a[3]), int(a[4])
    if 'goto' in o: q = o['goto'].split(','); pg.evaluate("__kr.run();__kr.goto(%r,%s)" % (q[0], q[1]))
    if o.get('nohud'): pg.evaluate("__kr.exec('HUD.show=false')")
    for k in range(n):
        if 'until' in o and k == 0: print('until', pg.evaluate("C=>__kr.exec('(()=>{let n=0;while(n++<60*200&&!('+C+')){tick(1/60);RACE.time=Math.max(RACE.time,30);if(n%6==0){updateCamera(.1);drawHud(.1)}}return n/60})()')", o['until'])); t0 = float(o.get('after', 0))
        pg.evaluate("T=>__kr.exec('for(let i=0;i<'+Math.round(T*60)+';i++){tick(1/60);RACE.time=Math.max(RACE.time,30)}for(let i=0;i<'+(T<.4?1:24)+';i++){tick(1/60);updateCamera(1/60);drawHud(1/60)}1')", t0 if k == 0 else dt); pg.evaluate("__kr.exec('updateCamera(.017);updateBackdrop();render();drawHud(.017);1')"); pg.wait_for_timeout(int(o.get('wait', 200)))
        u = pg.evaluate("__kr.exec(`(()=>{RV.flash=0;updateBackdrop();render();const c=canvas(view.width,view.height),g=c.getContext('2d');g.drawImage(view,0,0);g.drawImage(hudView,0,0,c.width,c.height);return c.toDataURL('image/jpeg',.95)})()`)"); im = Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'); I.append(im.resize((int(im.width*sc), int(im.height*sc)), Image.LANCZOS) if sc != 1 else im)
    w, h = I[0].size; r = -(-len(I)//cols); S = Image.new('RGB', (w*cols+4*(cols-1), h*r+4*(r-1)), (255, 0, 255))
    for k, i in enumerate(I): S.paste(i, ((k % cols)*(w+4), (k//cols)*(h+4)))
    S.save(a[0]); print('\n'.join(errs[:8])); print(pg.evaluate("JSON.stringify(__kr.state())"), pg.evaluate("JSON.stringify(window.__missing()||{})")[:600]); b.close()
