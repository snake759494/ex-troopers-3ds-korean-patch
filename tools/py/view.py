import sys
from PIL import Image
names=sys.argv[1:]
ims=[(lambda im: im if im.size==(400,480) else im.crop((440,33,840,513)))(Image.open('_view/%s.png'%n).convert('RGB')) for n in names]
cols=min(4,len(ims)); rows=(len(ims)+cols-1)//cols
c=Image.new('RGB',(400*cols,480*rows))
for i,im in enumerate(ims): c.paste(im,((i%cols)*400,(i//cols)*480))
c.save('_view/g.png')
