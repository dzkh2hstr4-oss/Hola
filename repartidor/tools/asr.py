from faster_whisper import WhisperModel
import glob,json
m=WhisperModel('/tmp/claude-0/s/898665057788/scratchpad/wh',device='cpu',compute_type='int8',cpu_threads=2)
o={}
for f in sorted(glob.glob('voz/*.wav')):
    s,i=m.transcribe(f,language='es',word_timestamps=True,condition_on_previous_text=False)
    o[f[4:6]]=[i.duration,[(w.word.strip(),round(float(w.start),2),round(float(w.end),2)) for x in s for w in x.words]]
    json.dump(o,open('tools/asr.json','w'),ensure_ascii=False)
