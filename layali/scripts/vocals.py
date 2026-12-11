import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for line in open('songs/index.txt'):
    k,i,d=line.split()
    segs,info=m.transcribe(load(f'songs/{i}.wav'),vad_filter=True)
    out=[f"{s.start:.1f}-{s.end:.1f}:{s.text.strip()[:60]}" for s in segs if s.no_speech_prob<0.6]
    print(k,info.language,f"{info.language_probability:.2f}"," | ".join(out),flush=True)
