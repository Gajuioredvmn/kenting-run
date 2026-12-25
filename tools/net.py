import sys; sys.path.insert(0,'/home/claude/kr/tools'); from shot import *
serve(); s=open(ROOT+'/index.html',encoding='utf-8').read().replace('assets/','/assets/').replace('<script>',"<script>window.__assets='/assets/';window.__keepFrame=true;window.__krPeerCfg={host:'127.0.0.1',port:9009,path:'/',secure:false,key:'peerjs'};</script><script>",1); open(ROOT+'/test/n.html','w',encoding='utf-8').write(s)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--mute-audio','--disable-features=WebRtcHideLocalIpsWithMdns']); P=[]; errs=[]
    for i in range(2):
        c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True); pg=c.new_page(); pg.set_default_timeout(60000); pg.on('pageerror',lambda e: errs.append(str(e)[:400])); boot(pg,'http://127.0.0.1:8123/test/n.html'); P.append(pg)
    h,g=P
    h.evaluate("__kr.exec('SET.name=\"阿凱\";unlock();show(\"online\");netHost()')"); h.wait_for_timeout(1500); code=h.evaluate("__kr.NET.code"); print('code',code,h.evaluate("__kr.NET.err"))
    g.evaluate(f"__kr.exec('SET.name=\"莉娜\";UI.sel=1;GARAGE.car(\"vespa\").c1=0x2a78d8;GARAGE.car(\"vespa\").plate=\"夜衝88\";unlock();show(\"online\");netJoin(\"{code}\")')"); g.wait_for_timeout(5000)
    print('guest',g.evaluate("JSON.stringify([__kr.NET.phase,__kr.NET.err,__kr.NET.status,__kr.NET.peers.size])"),'host',h.evaluate("JSON.stringify([...__kr.NET.peers.values()].map(q=>[q.name,q.car,q.look]))"))
    h.screenshot(path=ROOT+'/shots/n0.png'); h.evaluate("__kr.exec('netHostStart()')"); h.wait_for_timeout(1500)
    for pg in P: pg.evaluate("__kr.exec('BOT.on=true;BOT.forks=[\"R\",\"R\",\"L\",\"R\"];BOT.forkI=0;1')")
    h.wait_for_timeout(32000); print(h.evaluate("JSON.stringify(__kr.state())"), g.evaluate("JSON.stringify(__kr.state())"))
    for i,pg in enumerate(P): pg.screenshot(path=ROOT+f'/shots/n{i+1}.png')
    print(errs[:5]); b.close()
