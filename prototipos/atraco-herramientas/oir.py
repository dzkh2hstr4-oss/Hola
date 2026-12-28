import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
S='/tmp/claude-0/s/010197394194/scratchpad/';q=int(sys.argv[1]);m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=1,download_root=S+'wm')
o={}
for i in range(37):
    for k in(1,2):
        if (i*2+k)%4!=q:continue
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'/home/user/Hola/prototipos/atraco-herramientas/leo/{i}_t{k}.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        o[f'{i}_t{k}']=[[w.word.strip(),w.start,w.end]for g in m.transcribe(x,language='es',word_timestamps=True,beam_size=1)[0]for w in g.words]
        json.dump(o,open(S+f'voz/oido{q}.json','w'))
print(q,len(o))
