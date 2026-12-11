import librosa,numpy as np,json,sys
res={}
for line in open('songs/index.txt'):
    k,i,d=line.split()
    y,sr=librosa.load(f'songs/{i}.wav',sr=22050)
    tempo,bt=librosa.beat.beat_track(y=y,sr=sr,units='time')
    rms=librosa.feature.rms(y=y,hop_length=512)[0]; t=librosa.times_like(rms,sr=sr,hop_length=512)
    # per-half-second loudness
    lv=[float(20*np.log10(rms[(t>=a)&(t<a+.5)].mean()+1e-6)) for a in np.arange(0,len(y)/sr-.5,.5)]
    res[k]=dict(tempo=float(np.atleast_1d(tempo)[0]),beats=[round(float(b),3) for b in bt],lv=lv)
    print(k,f"{float(np.atleast_1d(tempo)[0]):.1f}",'beats after 6.5:',[round(b,2) for b in bt if b>6.5][:8],'\n   lv:',' '.join(f'{x:.0f}' for x in lv))
json.dump(res,open('meta/beats.json','w'))
