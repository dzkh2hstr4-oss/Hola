import subprocess, json, os
T = "/tmp/claude-0/s/062106279584/scratchpad/tren"; os.makedirs(f"{T}/fit", exist_ok=True)
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def trim(src, dst):
    subprocess.run(["ffmpeg","-v","error","-y","-i",src,"-af","silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse","-ar","24000","-ac","1",dst],check=True)
def concat(files, dst, gap=0.12):
    tmp=[]
    for i,f in enumerate(files):
        t=f"{dst}.{i}.wav"; trim(f,t); tmp.append(t)
    inp=[]; fl=""
    for i,t in enumerate(tmp): inp+=["-i",t]; fl+=f"[{i}:a]" + (f"apad=pad_dur={gap}[p{i}];" if i<len(tmp)-1 else f"anull[p{i}];")
    fl+="".join(f"[p{i}]" for i in range(len(tmp)))+f"concat=n={len(tmp)}:v=0:a=1"
    subprocess.run(["ffmpeg","-v","error","-y",*inp,"-filter_complex",fl,dst],check=True)
segs=[l.split("\t") for l in open(f"{T}/segs.tsv",encoding="utf-8").read().splitlines()]
plan=[]  # (start, file, maxdur)
P=f"{T}/pieces"; R=f"{T}/redo"; G=f"{T}/gen"
special={3,5,8,9,12,15,16,17,18,22,24,25,26}
RX=f"{T}/relax"
for i,(s,e,_) in enumerate(segs):
    if i not in special: plan.append((float(s),f"{G}/{i:02d}.wav",float(e)-float(s)+0.05))
plan.append((14.85,f"{P}/regla.wav",1.25))
concat([f"{P}/tres16.wav",f"{P}/llueve.wav"],f"{T}/fit/c05.wav",0.15); plan.append((21.23,f"{T}/fit/c05.wav",2.05))
plan.append((23.30,f"{P}/carretera.wav",4.05))
concat([f"{R}/08_7.wav",f"{P}/todas.wav"],f"{T}/fit/c08.wav"); plan.append((35.33,f"{T}/fit/c08.wav",2.05))
concat([f"{P}/otra.wav",f"{P}/otra.wav"],f"{T}/fit/c16.wav",0.15); plan.append((62.07,f"{T}/fit/c16.wav",1.6))
concat([f"{R}/18_23.wav",f"{P}/baja.wav"],f"{T}/fit/c18.wav",0.2); plan.append((68.52,f"{T}/fit/c18.wav",4.2))
for j in (9,12,15,17,22):
    nxt=float(segs[j+1][0]) if j+1<len(segs) else 110.3
    plan.append((float(segs[j][0]),f"{RX}/{j:02d}.wav",nxt-float(segs[j][0])-0.1))
out=[]
FN=f"{T}/final"
plan.append((97.46,f"{FN}/esperandote_7.wav",2.45))
concat([f"{FN}/quehaces_cut.wav",f"{FN}/laA_23.wav"],f"{T}/fit/c25.wav",0.35); plan.append((100.55,f"{T}/fit/c25.wav",2.6))
plan.append((103.25,f"{RX}/26.wav",2.9))
for k,(st,f,mx) in enumerate(sorted(plan)):
    t=f"{T}/fit/t{k:02d}.wav"; trim(f,t) if not f.startswith(f"{T}/fit/c") else subprocess.run(["cp",f,t])
    d=dur(t); r=d/mx
    if r>1.0:
        f2=f"{T}/fit/s{k:02d}.wav"; subprocess.run(["ffmpeg","-v","error","-y","-i",t,"-af",f"atempo={r:.4f}",f2],check=True); t=f2
    out.append((st,t,round(d,2),round(mx,2),round(max(r,1),3)))
for o in out: print(*o)
json.dump(out,open(f"{T}/plan.json","w"))
