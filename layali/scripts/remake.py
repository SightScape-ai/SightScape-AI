#!/usr/bin/env python3
"""Re-edit an existing reel: keep its music + cuts, swap chosen time ranges for other clips.
usage: remake.py spec.txt out.mp4
  src PATH             original edit (its audio is kept)
  end T                trim original at T seconds (optional)
  rep T0 T1 KEY IN [Z] replace [T0,T1) with proxy/KEY.mp4 from IN (Z = push-in amount)
  text PNG T0 T1       overlay overlays/PNG.png from T0 to T1 (-1 = to end)
"""
import sys, subprocess, os, json
B = '/home/user/SightScape-AI/layali'
spec, out = sys.argv[1], sys.argv[2]
reps, texts, end = [], [], None
for l in open(spec):
    l = l.split('#')[0].split()
    if not l: continue
    if l[0] == 'src': src = l[1] if l[1].startswith('/') else f'{B}/{l[1]}'
    elif l[0] == 'end': end = float(l[1])
    elif l[0] == 'rep': reps.append((float(l[1]), float(l[2]), l[3], float(l[4]), float(l[5]) if len(l) > 5 else 0.04))
    elif l[0] == 'text': texts.append((l[1], float(l[2]), float(l[3])))
if end is None:
    end = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
fr = lambda t: int(round(t * 30))
reps.sort(); segs = []; t = 0.0
for a, b, k, i, z in reps:
    if a > t: segs.append(('orig', t, a, None, None, 0))
    segs.append(('rep', a, b, k, i, z)); t = b
if t < end: segs.append(('orig', t, end, None, None, 0))
tmp = f'{B}/tmp/remake/{os.path.basename(spec)}'; os.makedirs(tmp, exist_ok=True)
cat = open(f'{tmp}/concat.txt', 'w')
for n, (kind, a, b, k, i, z) in enumerate(segs):
    N = fr(b) - fr(a); D = N / 30
    if kind == 'orig':
        inp = ['-ss', f'{fr(a)/30:.4f}', '-i', src]
        vf = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1'
    else:
        inp = ['-ss', str(i), '-i', f'{B}/proxy/{k}.mp4']
        vf = (f"scale=w='trunc(1080*(1+{z}*t/{D:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920,"
              "eq=contrast=1.06:saturation=1.15,setsar=1,fps=30")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + inp + ['-vf', vf, '-frames:v', str(N), '-an',
                    '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-r', '30', '-pix_fmt', 'yuv420p', f'{tmp}/{n:02d}.mp4'], check=True)
    cat.write(f"file '{tmp}/{n:02d}.mp4'\n")
cat.close()
D = fr(end) / 30
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/concat.txt', '-c', 'copy', f'{tmp}/vid.mp4'], check=True)
inp = ['-i', f'{tmp}/vid.mp4']; fc = []; last = '0:v'
for j, (p, t0, t1) in enumerate(texts):
    inp += ['-loop', '1', '-t', f'{D:.3f}', '-i', f'{B}/overlays/{p}.png']
    fo = '' if t1 < 0 else f',fade=t=out:st={t1 - 0.12:.3f}:d=0.12:alpha=1'
    fc.append(f"[{j + 1}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.15:alpha=1{fo}[t{j}]")
    fc.append(f"[{last}][t{j}]overlay=shortest=1[v{j}]"); last = f'v{j}'
fc.append(f"[{last}]format=yuv420p[v]")
na = len(texts) + 1
inp += ['-t', f'{D:.3f}', '-i', src]
fc.append(f"[{na}:a]aresample=48000,afade=t=out:st={D - 0.7:.3f}:d=0.7,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-t', f'{D:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-r', '30', '-c:a', 'aac', '-b:a', '192k',
                '-ar', '48000', '-movflags', '+faststart', out], check=True)
print(out, f'{D:.2f}s', len(segs), 'segments')
