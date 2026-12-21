"""Original geometric ATFC mark. No external image assets."""
from PIL import Image,ImageDraw
im=Image.new('RGBA',(256,256))
mask=Image.new('L',im.size);ImageDraw.Draw(mask).rounded_rectangle((6,6,250,250),radius=53,fill=255)
for y in range(256):
 for x in range(256):
  q=(x+y)/510
  im.putpixel((x,y),(255,int(192-83*q),int(145+35*q),mask.getpixel((x,y))))
d=ImageDraw.Draw(im)
d.polygon([(128,40),(219,207),(175,207),(128,110),(81,207),(37,207)],fill='#101322')
d.polygon([(91,165),(165,165),(180,192),(76,192)],fill='#101322')
im.save('atfc.ico',sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
