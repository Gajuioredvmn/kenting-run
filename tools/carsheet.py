"""every car in the garage and every pose on the road: carsheet.py out.png id [id..]"""
import sys, base64, io; sys.path.insert(0,'/home/claude/kr/tools'); from shot import *; from PIL import Image
serve(); s=open(ROOT+'/index.html',encoding='utf-8').read().replace('assets/','/at/').replace('<script>',"<script>window.__assets='/at/';window.__keepFrame=true;</script><script>",1); open(ROOT+'/test/c.html','w',encoding='utf-8').write(s); I=[]
with sync_playwright() as p:
    b,pg,errs=launch(p,844,390,1); pg.set_default_timeout(200000); boot(pg,'http://127.0.0.1:8123/test/c.html'); pg.evaluate("__kr.halt(true)")
    for id in sys.argv[2:]:
        pg.evaluate(f"__kr.exec('UI.sel=CARS.findIndex(c=>c.id===\"{id}\");show(\"garage\");HUD.show=false;1')"); pg.wait_for_timeout(1500)
        for yaw in (30,150,330): u=pg.evaluate(f"__kr.exec('UI.gt={yaw};UI.gdrag=0;UI.gspin=0;drawGarage(0);view.toDataURL()')"); I.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').crop((60,100,560,390)))
        pg.evaluate(f"__kr.exec('show(null);UI.gdrag=null;raceStart(CARS.findIndex(c=>c.id===\"{id}\"),true);HUD.show=false;RIVALS.list.length=0;TRAFFIC.list.length=0;1')"); pg.wait_for_timeout(1200); pg.evaluate("__kr.goto('s1',500)"); pg.wait_for_timeout(300)
        for pose,ph in (('idle',0),('fist',1),('wave',2),('thumb',0),('vee',1),('goal',2)):
            u=pg.evaluate(f"__kr.exec('PC.v=0;TRAFFIC.list.length=0;updateCamera(.01);HUD.carVisible=false;const T=todFor(CV.p,CV.s);renderFrame(T);HUD.carVisible=true;drawCarAt(\"{id}\",X0,274,{{yaw:0,z:6,k:1,pose:\"{pose}\",ph:{ph},lit:1}});lookPass({{speed:0}});view.toDataURL()')"); I.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').crop((172,100,672,390)))
    w,h=500,290; cols=9; r=-(-len(I)//cols); S=Image.new('RGB',(w*cols+4*(cols-1),(h+4)*r))
    for k,i in enumerate(I): S.paste(i,((k%cols)*(w+4),(k//cols)*(h+4)))
    S.save(sys.argv[1]); print(errs[:3]); b.close()
