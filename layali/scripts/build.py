#!/usr/bin/env python3
"""Beat-synced reel builder.  usage: build.py spec.txt out.mp4
spec lines:
  song S1            (key in songs/index.txt)
  first 6.83         (song time of beat #0 = video t0)
  shot KEY IN BEATS [zoom]    (proxy/KEY.mp4 from IN seconds, lasts BEATS beats)
  text PNG B0 B1     (overlays/PNG.png from beat B0 to beat B1)
  tail SECONDS       (extra time after last beat-cut for end card, taken from last shot)
"""
import sys, json, subprocess, os
B = '/home/user/SightScape-AI/layali'
spec, out = sys.argv[1], sys.argv[2]
songs = {l.split()[0]: l.split()[1] for l in open(f'{B}/songs/index.txt')}
beats_all = json.load(open(f'{B}/meta/beats.json'))
shots, texts = [], []; tail = 0
for l in open(spec):
    l = l.split('#')[0].split()
    if not l: continue
    if l[0] == 'song': song = l[1]
    elif l[0] == 'first': first = float(l[1])
    elif l[0] == 'shot': shots.append((l[1], float(l[2]), float(l[3]), float(l[4]) if len(l) > 4 else 0.05))
    elif l[0] == 'text': texts.append((l[1], float(l[2]), float(l[3])))
    elif l[0] == 'tail': tail = float(l[1])
bt = [b for b in beats_all[song]['beats'] if b >= first - 0.02]
period = (bt[-1] - bt[0]) / (len(bt) - 1)
def bt_at(x):  # song-relative time of (fractional) beat index x, relative to first
    i = int(x); f = x - i
    if i + 1 < len(bt): return bt[i] + f * (bt[i + 1] - bt[i]) - bt[0]
    return bt[-1] - bt[0] + (x - (len(bt) - 1)) * period
fr = lambda t: int(round(t * 30))
tmp = f'{B}/tmp/cut/{os.path.basename(spec)}'; os.makedirs(tmp, exist_ok=True)
cat = open(f'{tmp}/concat.txt', 'w'); pos = 0
for n, (k, a, nb, z) in enumerate(shots):
    last = n == len(shots) - 1
    f0, f1 = fr(bt_at(pos)), fr(bt_at(pos + nb) + (tail if last else 0))
    N = f1 - f0; D = N / 30
    vf = (f"scale=w='trunc(1080*(1+{z}*t/{D:.3f})/2)*2':h=-2:eval=frame,crop=1080:1920,"
          "eq=contrast=1.06:saturation=1.15,setsar=1,fps=30")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', str(a), '-i', f'{B}/proxy/{k}.mp4', '-vf', vf,
                    '-frames:v', str(N), '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', '-r', '30',
                    f'{tmp}/{n:02d}.mp4'], check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries',
                              'stream=nb_read_frames', '-of', 'csv=p=0', f'{tmp}/{n:02d}.mp4'], capture_output=True, text=True).stdout.strip())
    if got != N: print(f'WARN {k}: wanted {N} frames, got {got} (in={a}, clip too short?)')
    cat.write(f"file '{tmp}/{n:02d}.mp4'\n"); pos += nb
cat.close()
D = fr(bt_at(pos) + tail) / 30
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/concat.txt', '-c', 'copy', f'{tmp}/vid.mp4'], check=True)
inp = ['-i', f'{tmp}/vid.mp4']; fc = []; last = '0:v'
for i, (p, b0, b1) in enumerate(texts):
    t0 = bt_at(b0); t1 = min(bt_at(b1), D) if b1 >= 0 else D
    inp += ['-loop', '1', '-t', f'{D:.3f}', '-i', f'{B}/overlays/{p}.png']
    fo = '' if b1 < 0 else f',fade=t=out:st={t1 - 0.12:.3f}:d=0.12:alpha=1'
    fc.append(f"[{i + 1}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.12:alpha=1{fo}[t{i}]")
    fc.append(f"[{last}][t{i}]overlay=shortest=1[v{i}]"); last = f'v{i}'
fc.append(f"[{last}]format=yuv420p[v]")
na = len(texts) + 1
inp += ['-ss', f'{bt[0]:.3f}', '-t', f'{D:.3f}', '-i', f'{B}/songs/{songs[song]}.wav']
fc.append(f"[{na}:a]aresample=48000,afade=t=in:d=0.02,afade=t=out:st={D - 1.2:.3f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + inp + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-t', f'{D:.3f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-r', '30', '-c:a', 'aac', '-b:a', '192k',
                '-ar', '48000', '-movflags', '+faststart', out], check=True)
print(out, f'{D:.2f}s', 'beat', f'{period:.4f}')
