import sys,subprocess,numpy as np,glob,os,json
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[1] if len(sys.argv)>1 else "small",device="cpu",compute_type="int8")
os.makedirs('cb/asr',exist_ok=True)
for p in sorted(glob.glob('proxy/F*.mp4')):
    k=os.path.basename(p)[:-4]; o=f'cb/asr/{k}.json'
    if os.path.exists(o): continue
    a=load(p)
    if len(a)==0: json.dump([],open(o,'w')); print(k,'NOAUDIO'); continue
    rms=float(np.sqrt((a**2).mean()))
    segs,info=m.transcribe(a,vad_filter=True,word_timestamps=True)
    S=[dict(s=round(s.start,2),e=round(s.end,2),t=s.text.strip(),nsp=round(s.no_speech_prob,2)) for s in segs]
    json.dump(dict(lang=info.language,rms=rms,segs=S),open(o,'w'),ensure_ascii=False)
    print(k,info.language,f"rms={rms:.3f}"," | ".join(f"{s['s']}-{s['e']}:{s['t']}" for s in S if s['nsp']<0.6),flush=True)
