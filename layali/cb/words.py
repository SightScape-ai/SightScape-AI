import sys,subprocess,numpy as np
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m=WhisperModel("small",device="cpu",compute_type="int8")
for k in sys.argv[1:]:
    segs,_=m.transcribe(load(f'proxy/{k}.mp4'),word_timestamps=True,language='ar')
    print(k,' '.join(f"{w.word.strip()}[{w.start:.2f}-{w.end:.2f}]" for s in segs for w in s.words),flush=True)
