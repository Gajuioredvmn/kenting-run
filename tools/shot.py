"""Opens the page like a phone held sideways and runs a script of steps. Usage: shot.py out_prefix 'js or cmd' ..."""
import sys, asyncio, json, base64, http.server, threading, functools, os
from playwright.sync_api import sync_playwright
ROOT='/home/claude/kr'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
def serve(port=8123):
    try:
        h=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(Q,directory=ROOT))
    except OSError: return
    threading.Thread(target=h.serve_forever,daemon=True).start()
def launch(p,w=844,h=390,dpr=2,touch=True):
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--autoplay-policy=no-user-gesture-required','--mute-audio'])
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,has_touch=touch,is_mobile=touch)
    pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append('PAGEERROR '+str(e)[:600]))
    pg.on('console',lambda m: errs.append('CONSOLE '+m.text[:400]) if m.type=='error' else None)
    pg.route('**/fonts.g*/**',lambda r:r.abort())
    return b,pg,errs
def boot(pg,url='http://127.0.0.1:8123/index.html',t=240000):
    pg.goto(url,wait_until='commit')
    pg.wait_for_function("window.__kr && __kr.G.state==='race'",timeout=t)
