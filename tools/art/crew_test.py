import sys; sys.path.insert(0,'/home/claude/kr/tools/art')
from crew import *; import pix, cv2
reset(samples=12); W,H=150,80; cells=[]
for id in CREW:
    row=[]
    for (pose,ph,yaw) in (('idle',0,0),('idle',1,0),('fist',0,0),('wave',2,0),('thumb',0,0),('goal',1,-16),('scared',0,0),('idle',0,150)):
        clear_objs(); 
        daylight()
        cam_persp((0,-6,1.9),W,H,FOC,W/2,H-4-(1.9-.62)*FOC/6.0); t=time.time(); seated(id,(.36,0,.34),pose,ph); root=bake(); root.rotation_euler=(0,0,yaw*D2R); render('/tmp/k.png',W,H,ss=4)
        im=pix.down(pix.load('/tmp/k.png'),4); a=im[...,3]>.5; rgb=pix.quant(pix.curve(pix.sharpen(im[...,:3],im[...,3])),a,28); c=np.where(a[...,None],rgb,[.42,.42,.46]); c[pix.outline(im[...,3])]=[.07,.04,.09]; row.append((c*255).astype(np.uint8))
    print(id,round(time.time()-t,2)); cells.append(np.hstack(row))
s=np.vstack(cells); cv2.imwrite('/tmp/crew.png',cv2.cvtColor(cv2.resize(s,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST),cv2.COLOR_RGB2BGR))
