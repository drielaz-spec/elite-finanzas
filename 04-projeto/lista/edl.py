# Só corta silêncios: mantém TODAS as falas (inclusive repetições), sem sobreposição.
import json, subprocess, re
B="/home/user/elite-finanzas/01-bruto/lista"; TOTAL=358.58
out=subprocess.run(["ffmpeg","-i",f"{B}/audio16k.wav","-af","silencedetect=n=-42dB:d=0.35","-f","null","-"],capture_output=True,text=True).stderr
st=[float(x) for x in re.findall(r"silence_start: ([\d.]+)",out)]; en=[float(x) for x in re.findall(r"silence_end: ([\d.]+)",out)]
if len(en)<len(st): en.append(TOTAL)
speech=[]; cur=0.0
for s0,s1 in zip(st,en):
    if s0>cur: speech.append([cur,s0])
    cur=s1
if cur<TOTAL: speech.append([cur,TOTAL])
PAD_IN,PAD_OUT=0.10,0.18
r=[[max(0,a-PAD_IN),min(TOTAL,b+PAD_OUT)] for a,b in speech if b-a>0.12]
m=[]
for a,b in r:
    if m and a<=m[-1][1]+0.05: m[-1][1]=max(m[-1][1],b)   # funde: nunca sobrepõe
    else: m.append([a,b])
clips=[]; tl=0
for a,b in m:
    d=round(round((b-a)*30)/30,4)
    if d<0.2: continue
    clips.append(dict(src=round(a,3),dur=d,at=round(tl,4))); tl+=d
# itens: primeira vez que ela diz cada dica (tempo no bruto)
ITEM_SRC={1:0.0,2:4.80,3:11.46,4:18.66,5:24.54,6:32.34,7:55.04,8:90.84,9:122.32,10:150.34,11:168.60,
          12:198.20,13:213.86,14:228.10,15:288.06,-1:324.48}
def tmap(t):
    for c in clips:
        if t<c['src']+c['dur']: return round(c['at']+max(0,t-c['src']),3)
    return round(tl,3)
json.dump(clips,open("edl.json","w"),indent=0)
json.dump({str(k):tmap(v) for k,v in ITEM_SRC.items()},open("items.json","w"),indent=0)
print(len(clips),"clips",round(tl,2),"s"); print(json.load(open("items.json")))
for i in range(1,len(clips)): assert clips[i]['src']>=clips[i-1]['src']+clips[i-1]['dur']-0.001
