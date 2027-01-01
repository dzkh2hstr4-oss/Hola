import sys,numpy as np,onnxruntime as o
from PIL import Image,ImageFilter
s=o.InferenceSession(sys.argv[1]);n=s.get_inputs()[0].name
for k in sys.argv[2:]:
    i=Image.open(f'img/{k}.webp').convert('RGB');i.save(f'img/{k}.jpg',quality=95)
    a=np.asarray(i.resize((392,686),3),np.float32)/255;a=((a-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(np.float32)
    d=s.run(None,{n:a})[0].squeeze();d=(d-d.min())/(d.max()-d.min())
    Image.fromarray((d*255).astype('uint8')).resize(i.size,3).filter(ImageFilter.GaussianBlur(5)).save(f'img/{k}_d.png')
