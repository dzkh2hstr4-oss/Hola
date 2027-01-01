import json,sys,urllib.request,io,uuid
from PIL import Image
B='https://zerogpu-aoti-wan2-2-fp8da-aoti-faster.hf.space/gradio_api'
k,src,dur,prompt=sys.argv[1:5]
b=io.BytesIO();Image.open(src).convert('RGB').save(b,'PNG')
bd=uuid.uuid4().hex
body=(f'--{bd}\r\nContent-Disposition: form-data; name="files"; filename="in.png"\r\nContent-Type: image/png\r\n\r\n').encode()+b.getvalue()+f'\r\n--{bd}--\r\n'.encode()
p=json.loads(urllib.request.urlopen(urllib.request.Request(B+'/upload',body,{'Content-Type':f'multipart/form-data; boundary={bd}'}),timeout=90).read())[0]
def rq(u,d=None): return urllib.request.urlopen(urllib.request.Request(u,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'}),timeout=280).read()
neg='subtitles, text, watermark, cartoon, plastic skin, deformed face, extra fingers, morphing, static, low quality'
e=json.loads(rq(B+'/call/generate_video',{'data':[{'path':p,'meta':{'_type':'gradio.FileData'}},prompt,6,neg,float(dur),1,1,11,False]}))['event_id']
t=rq(f'{B}/call/generate_video/{e}').decode()
if 'event: complete' not in t: print(k,'FAIL',t[-400:]);sys.exit(1)
r=json.loads(t.split('event: complete\ndata: ')[1].split('\n')[0])[0]
u=(r.get('video') or r)['url'];open(f'clips/{k}.mp4','wb').write(rq(u));print(k,'ok')
