import json, subprocess, re
B="/home/user/elite-finanzas/01-bruto/lista"
d=json.load(open(f"{B}/audio16k.json"))
# segment starts to keep, with list item number (0 = continuation / CTA)
KEEP=[(0.00,1),(4.80,2),(7.50,0),(15.08,3),(18.66,4),(24.54,5),(29.62,0),(32.34,6),(40.00,0),
      (55.04,7),(76.80,0),(90.84,8),(110.90,0),(122.32,9),(135.12,0),(138.18,0),(150.34,10),
      (168.60,11),(175.02,0),(198.20,12),(213.86,13),(264.38,14),(272.52,0),(277.96,0),(300.38,15),
      (327.18,-1),(328.02,0),(329.26,0),(338.14,0),(355.60,0)]
seg={round(s['start'],2):s for s in d['segments']}
out=subprocess.run(["ffmpeg","-i",f"{B}/audio16k.wav","-af","silencedetect=n=-42dB:d=0.28","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
sil=list(zip(st,en))
PAD_IN,PAD_OUT=0.08,0.14
clips=[]
for t,item in KEEP:
    s=seg[t]; a,b=s['words'][0]['start'],s['words'][-1]['end']
    # speech runs inside [a,b]
    runs=[]; cur=a
    for s0,s1 in sil:
        if s1<=a or s0>=b: continue
        if s0>cur: runs.append([cur,s0])
        cur=max(cur,s1)
    if cur<b: runs.append([cur,b])
    runs=[[max(a,x-PAD_IN),min(b+0.25,y+PAD_OUT)] for x,y in runs if y-x>0.06]
    merged=[]
    for r in runs:
        if merged and r[0]-merged[-1][1]<0.15: merged[-1][1]=r[1]
        else: merged.append(r)
    for k,(x,y) in enumerate(merged):
        clips.append(dict(src=round(x,3),dur=round(round((y-x)*30)/30,4),item=item if k==0 else 0,seg=t))
clips=[c for c in clips if c['src'] not in (156.069,339.146)]  # respiração/ruído
tl=0
for c in clips: c['at']=round(tl,4); tl+=c['dur']
json.dump(clips,open("edl.json","w"),indent=0)
print(len(clips),"clips",round(tl,2),"s")
for c in clips:
    if c['item']: print(c['item'],c['at'])
