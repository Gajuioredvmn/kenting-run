import sys; sys.path.insert(0,'/home/claude/kr/tools/art')
from cars import *; import pix, cv2
id=sys.argv[1]; yaws=[float(a) for a in sys.argv[2].split(',')]; COLS=dict(rosso=0xd8141c,vespa=0xf2c21a,argento=0xc8ccd2,ballena=0x1a46b0,bamboo=0x1e7a4a,blanco=0xf2f2ee,adler=0x24242c,raiden=0x6a2ab8,arancia=0xf2701a,oro=0xd8b874); col=COLS[id]; spp=int(sys.argv[3]) if len(sys.argv)>3 else 12
reset(samples=spp); daylight(); t=time.time(); S,M=CARS[id](); root=bake()
print('build',time.time()-t, len(root.data.polygons))
g=mesh_obj('ground',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],mat('gr',0x5a5c62,rough=.8)); g.is_shadow_catcher=True
W,H=330,160; cam_persp((0,-6.0,1.9),W,H,FOC,W/2,H-22-1.9*FOC/(6.0-1.3))
cells=[]
for y in yaws:
    root.rotation_euler=(0,0,y*D2R); g.hide_render=False; t=time.time(); render('/tmp/c1.png',W,H,ss=3); t1=time.time()
    g.hide_render=True; render_id('/tmp/c2.png',W,H,front=6.0); t2=time.time(); print('render',y,round(t1-t,1),round(t2-t1,1))
    im=pix.down(pix.load('/tmp/c1.png'),3); idm=pix.load('/tmp/c2.png'); a=im[...,3]; car=idm[...,3]>.5
    rgb=pix.curve(pix.sharpen(im[...,:3],a)); paint=idm[...,0]>.75
    L=np.clip(rgb.mean(-1)*1.0,0,1); L=np.round(L*14)/14
    rgb=pix.quant(rgb,car&~paint,40); out=np.where(paint[...,None],pix.ramp(L,col),rgb)
    bgc=np.array([.40,.40,.44]); o=pix.outline(car)
    comp=np.where(car[...,None],out,bgc*(1-np.where(a>.05,a*.6,0))[...,None]); glass=(a>.05)&(~car)&(im[...,:3].mean(-1)>.35); comp=np.where(glass[...,None],bgc*(1-a[...,None])+rgb*a[...,None],comp)
    comp[o&~glass]=[.06,.04,.09]; cells.append((comp*255).astype(np.uint8))
n=len(cells); r=int(np.ceil(n/2)); 
while len(cells)<r*2: cells.append(np.zeros_like(cells[0]))
sheet=np.vstack([np.hstack(cells[i*2:i*2+2]) for i in range(r)]); sheet=cv2.resize(sheet,None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST); cv2.imwrite(f'/tmp/cartest_{id}.png',cv2.cvtColor(sheet,cv2.COLOR_RGB2BGR))
