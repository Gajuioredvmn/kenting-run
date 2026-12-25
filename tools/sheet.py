import sys; from PIL import Image
out,cols,*f=sys.argv[1:]; cols=int(cols); I=[Image.open(x).convert('RGB') for x in f]; w=max(i.width for i in I); h=max(i.height for i in I); r=-(-len(I)//cols); S=Image.new('RGB',(w*cols+6*(cols-1),h*r+6*(r-1)),(255,0,255))
for k,i in enumerate(I): S.paste(i,((k%cols)*(w+6),(k//cols)*(h+6)))
S.save(out)
