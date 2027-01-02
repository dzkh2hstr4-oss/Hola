from PIL import Image,ImageOps,ImageDraw
import random
im=Image.open('tx/foto0.png').convert('RGB');g=ImageOps.colorize(ImageOps.autocontrast(im.convert('L'),1),'#2a1a0e','#fbe9c4',mid='#b08a58');im=Image.blend(im,g,.55);d=ImageDraw.Draw(im);r=random.Random(4)
for i in range(60):x,y=r.randrange(960),r.randrange(720);d.line((x,y,x+r.randrange(-25,25),y+r.randrange(-6,6)),fill=(250,238,210),width=1)
im.save('tx/foto.png')
