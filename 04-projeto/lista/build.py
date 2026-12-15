import json, html
cl=json.load(open("edl.json")); DUR=round(sum(c['dur'] for c in cl),4)
T={int(k):v for k,v in json.load(open('items.json')).items()}
ITEMS=["Carro financiado? Cuidado","Novo aluguel? Faça contas","Primeiro o patrimônio","O aluguel pode virar plano",
"Declare a renda real","Sem 20%? Há alternativas","1º imóvel ≠ dos sonhos","40 m² já é um começo",
"Perfeito não existe","Prestação = patrimônio","Simulação ≠ aprovação","Comprove a sua renda",
"Organize os documentos","Amortizar reduz juros","Não espere uma fortuna"]
TINTA,LINHO,PEDRA="#1E1B18","#FBF8F3","#D9CFC3"
X=[80,545]; Y0,LH=1340,48
rows=[]
for i,t in enumerate(ITEMS):
    col=0 if i<8 else 1; r=i if i<8 else i-8
    rows.append(f'<div class="it" data-layout-allow-safe-zone id="it{i+1}" style="left:{X[col]}px;top:{Y0+r*LH}px"><b>{i+1})</b> {html.escape(t)}</div>')
js=[]
js.append('tl.fromTo("#title",{opacity:0,y:-14},{opacity:1,y:0,duration:0.5,ease:"power2.out"},0.15);')
for i in range(15):
    t=T[i+1]+0.05
    js.append(f'tl.fromTo("#it{i+1}",{{opacity:0,x:-24}},{{opacity:1,x:0,duration:0.35,ease:"power2.out"}},{t:.3f});')
    if i: js.append(f'tl.to("#it{i}",{{opacity:0.8,duration:0.3}},{t:.3f});')
tc=T[-1]
js.append(f'tl.to("#it15",{{opacity:0.8,duration:0.3}},{tc:.3f});')
js.append(f'tl.to("#title",{{opacity:0,y:-10,duration:0.3}},{tc:.3f});')
js.append(f'tl.fromTo("#cta",{{opacity:0,y:12}},{{opacity:1,y:0,duration:0.45,ease:"power2.out"}},{tc+0.3:.3f});')
open("index.html","w").write(f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-normal.woff2') format('woff2'); font-style: normal; }}
@font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-var.woff2') format('woff2'); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #F4EFE8; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #F4EFE8; }}
#footage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.top {{ position: absolute; top: 268px; left: 80px; width: 850px; text-align: center; opacity: 0;
        font-family: 'Instrument Serif'; font-size: 60px; line-height: 1.1; }}
.top span {{ background: {LINHO}; color: {TINTA}; padding: 0 22px 6px; border-radius: 14px; }}
.top em {{ font-style: normal; color: #8A5C3A; }}
.it {{ position: absolute; width: 450px; white-space: nowrap; opacity: 0; font-family: 'Inter'; font-weight: 600;
       font-size: 30px; line-height: 1.2; color: {LINHO}; -webkit-text-stroke: 5px {TINTA}; paint-order: stroke fill; }}
.it b {{ font-weight: 800; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="{DUR}">
  <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1"></audio>
  <div id="ov" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" style="position:absolute;inset:0">
    <div class="top" id="title"><span>15 dicas antes de comprar casa</span></div>
    <div class="top" id="cta"><span>Comente <em>CASA</em></span></div>
    {"".join(rows)}
  </div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join(js)}
  tl.set({{}}, {{}}, {DUR});
  window.__timelines["main"] = tl;
</script>
</body></html>''')
print(DUR)
