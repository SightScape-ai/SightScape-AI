# Builds the Nox Camp tour reel: presenter audio + cutaways + captions + music bed
import subprocess,os,json
B='/home/user/SightScape-AI/layali'; T=f'{B}/cb/tmp'; os.makedirs(T,exist_ok=True); FPS=30
def sh(c): subprocess.run(c,shell=True,check=True)
# (aroll, in, out, [(rel0, rel1, src, src_in)], [(png, rel0, rel1)])
SEGS=[
 ('F2397',0.00,6.62,[(2.68,3.42,'N_avl',7.3),(3.42,4.20,'N_nox_camp_video',27.7),(5.20,6.62,'F2390',11.6)],
   [('t_hook',0,2.68),('t1',0,2.68),('t2',2.68,5.20),('t3',5.20,6.62)]),
 ('F2393',0.00,4.55,[],[('t4',0.15,4.55)]),
 ('F2336',0.00,4.45,[],[('t5',1.3,4.45)]),
 ('F2338',9.40,12.98,[(1.62,3.58,'N_nox_jeddah_promo',8.3)],[('t6',0.05,3.58)]),
 ('F2352',0.00,2.75,[(1.56,2.75,'Y022',4.0)],[('t7',1.4,2.75)]),
 ('F2351',1.45,7.70,[(2.77,3.55,'F2390',12.2),(3.55,4.55,'N_nox_jeddah_promo',6.0),(4.55,5.41,'F2378',5.9)],
   [('t8',0,1.9),('t9',2.6,6.25)]),
 ('F2391',16.72,20.90,[],[('t10',0.0,3.10),('t11',3.10,4.18)]),
 ('F2391',22.05,22.95,[],[('t11',0,0.9)]),
 ('F2399',7.20,10.45,[],[('t12',0.0,3.25)]),
]
END=('N_avl',0.0,2.6)
pieces=[];ovs=[];aud=[];t=0.0
for a,i,o,cuts,caps in SEGS:
    d=o-i; cur=0.0
    for c0,c1,s,si in sorted(cuts):
        if c0>cur: pieces.append((t+cur,t+c0,a,i+cur,0))
        pieces.append((t+c0,t+c1,s,si,1)); cur=c1
    if cur<d: pieces.append((t+cur,t+d,a,i+cur,0))
    for p,c0,c1 in caps: ovs.append((p,t+c0,t+c1))
    aud.append((a,i,o)); t+=d
voice_end=t
pieces.append((t,t+END[2],END[0],END[1],1)); ovs.append(('end',t+0.15,t+END[2])); total=t+END[2]
# merge consecutive overlays with same png
m=[]
for p,a,b in ovs:
    if m and m[-1][0]==p and abs(m[-1][2]-a)<0.05: m[-1]=(p,m[-1][1],b)
    else: m.append((p,a,b))
ovs=m
# video pieces at exact frames
lst=open(f'{T}/v.txt','w')
for n,(a,b,s,si,broll) in enumerate(pieces):
    fr=round(b*FPS)-round(a*FPS); 
    if fr<=0: continue
    z='zoompan' if False else None
    vf="eq=contrast=1.05:saturation=1.12" if broll else "eq=contrast=1.03:saturation=1.06"
    sh(f"ffmpeg -nostdin -v error -y -ss {si} -i {B}/proxy/{s}.mp4 -an -frames:v {fr} -vf '{vf},fps=30,format=yuv420p' -c:v libx264 -crf 14 -preset fast {T}/p{n:02d}.mp4")
    got=int(subprocess.run(f"ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 {T}/p{n:02d}.mp4",shell=True,capture_output=True,text=True).stdout)
    if got<fr: print('WARN short',n,s,got,fr)
    lst.write(f"file '{T}/p{n:02d}.mp4'\n")
lst.close()
sh(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {T}/v.txt -c copy {T}/video.mp4")
# voice: concat A-roll pieces with 12ms edge fades
alst=open(f'{T}/a.txt','w')
for n,(a,i,o) in enumerate(aud):
    d=o-i
    sh(f"ffmpeg -nostdin -v error -y -ss {i} -t {d} -i {B}/proxy/{a}.mp4 -vn -af 'aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.012,afade=t=out:st={d-0.02}:d=0.02' -c:a pcm_s16le {T}/a{n:02d}.wav")
    alst.write(f"file '{T}/a{n:02d}.wav'\n")
alst.close()
sh(f"ffmpeg -nostdin -v error -y -f concat -safe 0 -i {T}/a.txt -af 'highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120,loudnorm=I=-15:TP=-2' -ar 48000 {T}/voice.wav")
# music bed: S10 from first beat, ducked under voice, up for the end card
sh(f"ffmpeg -nostdin -v error -y -ss 0.163 -t {total} -i {B}/songs/S10.src -af \"aresample=48000,volume='if(lt(t,{voice_end}),0.16,0.16+0.84*min(1,(t-{voice_end})/0.4))':eval=frame,afade=t=out:st={total-1.0}:d=1.0\" -c:a pcm_s16le {T}/music.wav")
sh(f"ffmpeg -nostdin -v error -y -i {T}/voice.wav -i {T}/music.wav -filter_complex '[0:a]apad[v];[v][1:a]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total},loudnorm=I=-14:TP=-1.5:LRA=11' -ar 48000 {T}/mix.wav")
# overlays with 0.12s alpha fades
inp=' '.join(f"-loop 1 -t {total} -i {B}/cb/ov/{p}.png" for p,_,_ in ovs)
fc='';last='0:v'
for k,(p,a,b) in enumerate(ovs):
    fc+=f"[{k+1}:v]format=rgba,fade=t=in:st={a}:d=0.12:alpha=1,fade=t=out:st={max(a,b-0.1)}:d=0.1:alpha=1[o{k}];[{last}][o{k}]overlay=0:0:enable='between(t,{a},{b})'[x{k}];"
    last=f'x{k}'
fc=fc.rstrip(';')
out=f'{B}/cb/output/layali-nox-tour.mp4'; os.makedirs(os.path.dirname(out),exist_ok=True)
sh(f"ffmpeg -nostdin -v error -y -i {T}/video.mp4 {inp} -i {T}/mix.wav -filter_complex \"{fc}\" -map '[{last}]' -map {len(ovs)+1}:a -t {total} -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart {out}")
json.dump(dict(pieces=pieces,ovs=ovs,total=total),open(f'{B}/cb/tour_layout.json','w'),indent=1)
print('total',round(total,2),'voice_end',round(voice_end,2))
