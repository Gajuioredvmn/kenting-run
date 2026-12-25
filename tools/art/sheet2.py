import sys,glob,json,os; sys.path.insert(0,'/home/claude/kr/tools/art')
import pix,cv2,numpy as np
# sheet2.py dir out width scale [names...]
d,out,W,sc=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4]); names=sys.argv[5:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(d+'/*.json'))
def pixel(name):
    im=pix.down(pix.load(f'{d}/{name}.png'),3); a=im[...,3]; s=a>.42; rgb=pix.curve(pix.sharpen(im[...,:3],a,.5)); rgb=pix.quant(rgb,s,48); out=np.zeros(im.shape,np.float32); out[...,:3]=rgb; out[...,3]=s; o=pix.outline(s.astype(np.float32),inside=True); out[o,:3]*=.62; return out
cells=[pixel(n) for n in names if os.path.exists(f'{d}/{n}.png')]
rows=[];cur=[];w=0
for c in cells:
    if w+c.shape[1]>W and cur: rows.append(cur);cur=[];w=0
    cur.append(c);w+=c.shape[1]+4
rows.append(cur);R=[]
for r in rows:
    H=max(c.shape[0] for c in r)+2;L=np.zeros((H,W,3),np.float32);L[:]=[.60,.76,.88];x=0
    for c in r:
        h,w=c.shape[:2];w=min(w,W-x);y=H-h;L[y:,x:x+w]=np.where(c[:,:w,3:]>0,c[:,:w,:3],L[y:,x:x+w]);x+=c.shape[1]+4
    R.append(L)
s=(np.vstack(R)*255).astype(np.uint8);s=cv2.resize(s,None,fx=sc,fy=sc,interpolation=cv2.INTER_NEAREST if sc>=1 else cv2.INTER_AREA);cv2.imwrite(out,cv2.cvtColor(s,cv2.COLOR_RGB2BGR));print(s.shape)
