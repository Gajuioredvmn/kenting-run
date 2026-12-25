import sys; sys.path.insert(0,'/home/claude/kr/tools'); from shot import *; import json
a=json.loads(sys.argv[1]); serve(); s=open(ROOT+'/index.html',encoding='utf-8').read().replace('assets/','/at/').replace('<script>',"<script>window.__assets='/at/';</script><script>",1); open(ROOT+'/test/g.html','w',encoding='utf-8').write(s)
with sync_playwright() as p:
    b,pg,errs=launch(p,844,390,1,False); pg.set_default_timeout(900000); boot(pg,'http://127.0.0.1:8123/test/g.html'); pg.evaluate("__kr.exec('show(null)')")
    print(pg.evaluate(open('/tmp/bot.js').read().replace('ARGS',json.dumps(a)))); print('\n'.join(errs[:6])); b.close()
