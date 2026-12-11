import wave,numpy as np,sys
for line in open(sys.argv[1]):
    k,i,d=line.split(); w=wave.open(f'{i}.wav'); sr=w.getframerate()
    a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).mean(1)/32768
    h=sr; r=[20*np.log10(np.sqrt((a[j:j+h]**2).mean())+1e-9) for j in range(0,len(a)-h,h)]
    hop=512; e=np.array([np.sqrt((a[j:j+hop]**2).mean()) for j in range(0,len(a)-hop,hop)]); o=np.maximum(0,np.diff(np.log(e+1e-4)))
    fps=sr/hop; ac=np.correlate(o-o.mean(),o-o.mean(),'full')[len(o)-1:]
    lo,hi=int(fps*60/180),int(fps*60/75); lag=lo+np.argmax(ac[lo:hi]); conf=ac[lag]/ac[0]
    print(f"{k} {float(d):5.1f}s BPM {60*fps/lag:6.1f} conf {conf:.2f}  dB/s: {' '.join(f'{x:.0f}' for x in r)}")
