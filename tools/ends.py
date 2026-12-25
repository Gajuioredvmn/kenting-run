import sys, base64, io; sys.path.insert(0,'/home/claude/kr/tools'); from shot import *; from PIL import Image
serve(); s=open(ROOT+'/index.html',encoding='utf-8').read().replace('assets/','/at/').replace('<script>',"<script>window.__assets='/at/';window.__keepFrame=true;</script><script>",1); open(ROOT+'/test/e.html','w',encoding='utf-8').write(s); I=[]
R={'s5a':'s1>s2n>s3w>s4a>s5a','s5b':'s1>s2n>s3w>s4a>s5b','s5h':'s1>s2s>s3se>s4d>s5h','s5j':'s1>s2s>s3se>s4e>s5j'}
with sync_playwright() as p:
    b,pg,errs=launch(p,844,390,1); pg.set_default_timeout(200000); boot(pg,'http://127.0.0.1:8123/test/e.html'); pg.evaluate("__kr.halt(true)")
    for g,path in R.items():
        pg.evaluate(f"__kr.goto('{path}',3600)"); pg.wait_for_timeout(300); print(g, pg.evaluate(f"__kr.exec('RACE.goal=\"{g}\";startEnding();for(let i=0;i<50;i++)drawEnding(0.05);END.line=2;END.chars=99;for(let i=0;i<40;i++)drawEnding(0.05);JSON.stringify([END.s,END.yaw,END.cx,END.side,STAGES[END.goal].goal])')")); pg.wait_for_timeout(200)
        u=pg.evaluate("__kr.exec('drawEnding(0.02);view.toDataURL()')"); I.append(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB'))
    w,h=I[0].size; S=Image.new('RGB',(w*2+4,(h+4)*5));
    for k,i in enumerate(I): S.paste(i,((k%2)*(w+4),(k//2)*(h+4)))
    S.save(ROOT+'/shots/ends.png'); print(errs[:4]); b.close()
