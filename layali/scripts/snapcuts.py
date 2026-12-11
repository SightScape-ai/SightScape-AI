# For each rep boundary in a remake spec, report the strongest frame change within +-0.35 s (30 fps grid).
import sys, subprocess, numpy as np
B='/home/user/SightScape-AI/layali'
for spec in sys.argv[1:]:
    src=None; bounds=[]
    for l in open(spec):
        l=l.split()
        if not l: continue
        if l[0]=='src': src=f'{B}/{l[1]}'
        if l[0]=='rep': bounds += [float(l[1]), float(l[2])]
    raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf','fps=30,scale=64:114,format=gray','-f','rawvideo','-'],capture_output=True).stdout
    f=np.frombuffer(raw,np.uint8).reshape(-1,114,64).astype(np.float32)
    d=np.r_[0,np.abs(np.diff(f,axis=0)).mean((1,2))]   # d[i] = change entering frame i
    out=[]
    for b in sorted(set(bounds)):
        if b<=0: continue
        i0=int(round(b*30)); lo,hi=max(1,i0-10),min(len(d)-1,i0+10)
        j=lo+int(np.argmax(d[lo:hi+1])); out.append(f'{b:.2f}->{j/30:.3f}({d[j]:.0f})')
    print(spec.split('/')[-1],' '.join(out))
