R=0.03/12; N=360
ROWS=[]
for p in range(150,501,50):
    c=p*1000*0.8*R/(1-(1+R)**-N)
    ROWS.append((f"{round(c):,}".replace(",","."), f"{p*1000:,}".replace(",",".")))
DUR=12
rows="".join(f'<div class="row st" id="r{i}"><span class="l">{a} €</span><span class="r">{b} €</span></div>' for i,(a,b) in enumerate(ROWS))
js=['tl.fromTo("#title",{opacity:0,y:-16},{opacity:1,y:0,duration:0.6,ease:"power2.out"},0.2);',
    'tl.fromTo("#card",{opacity:0,y:20},{opacity:1,y:0,duration:0.6,ease:"power2.out"},0.6);',
    'tl.fromTo(".hd",{opacity:0},{opacity:1,duration:0.4},0.9);']
for i in range(8): js.append(f'tl.fromTo("#r{i}",{{opacity:0,x:-18}},{{opacity:1,x:0,duration:0.35,ease:"power2.out"}},{1.2+i*0.32:.2f});')
js+=['tl.fromTo("#foot",{opacity:0},{opacity:1,duration:0.5},4.0);',
     'tl.fromTo("#cta",{opacity:0,y:14},{opacity:1,y:0,duration:0.6,ease:"power2.out"},4.6);']
open("index.html","w").write(f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face {{ font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-normal.woff2') format('woff2'); font-style: normal; }}
@font-face {{ font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-italic.woff2') format('woff2'); font-style: italic; }}
@font-face {{ font-family: 'Inter'; src: url('assets/fonts/inter-var.woff2') format('woff2'); font-weight: 100 900; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #F4EFE8; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #F4EFE8; }}
#footage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
#dim {{ position: absolute; inset: 0; background: rgba(30,27,24,0.30); }}
.st {{ -webkit-text-stroke: 9px #1E1B18; paint-order: stroke fill; }}
#title {{ position: absolute; top: 262px; left: 80px; width: 850px; text-align: center; opacity: 0;
          font-family: 'Inter'; font-weight: 800; font-size: 56px; line-height: 1.13; color: #FBF8F3; }}
#title em {{ font-style: normal; color: #E5483A; }}
#title em.g {{ color: #43C463; }}
#card {{ position: absolute; top: 560px; left: 60px; width: 900px; opacity: 0; }}
.hdr {{ display: flex; margin-bottom: 14px; }}
.hd {{ width: 50%; text-align: center; font-family: 'Inter'; font-weight: 700; font-size: 30px; color: #FBF8F3; line-height: 1.2; }}
.hd b {{ display: block; font-family: 'Inter'; font-weight: 900; font-size: 68px; line-height: 1.1; color: #FBF8F3; }}
.hd b {{ color: #E5483A; }}
.hd.c2 b {{ color: #43C463; }}
.row {{ display: flex; opacity: 0; }}
.row span {{ width: 50%; text-align: center; font-family: 'Inter'; font-weight: 800; font-size: 68px; line-height: 1.16; color: #FBF8F3; }}
#foot {{ margin-top: 20px; font-family: 'Inter'; font-weight: 600; font-size: 26px; line-height: 1.4; color: #FBF8F3; text-align: center; opacity: 0;
         -webkit-text-stroke: 6px #1E1B18; paint-order: stroke fill; }}
#cta {{ position: absolute; top: 1440px; left: 80px; width: 850px; text-align: center; opacity: 0;
        font-family: 'Inter'; font-weight: 800; font-size: 46px; line-height: 1.2; color: #FBF8F3; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="{DUR}">
  <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1"></audio>
  <div id="dim" class="clip" data-start="0" data-duration="{DUR}" data-track-index="5"></div>
  <div id="title" class="clip st" data-start="0" data-duration="{DUR}" data-track-index="2">Se você paga este <em>aluguel</em> na Espanha, veja que <em class="g">casa</em> poderia comprar com uma prestação parecida…</div>
  <div id="card" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3">
    <div class="hdr"><div class="hd st"><b>Aluguel</b>por mês</div><div class="hd c2 st"><b>Casa própria</b>valor de compra</div></div>
    {rows}
    <div id="foot">Hipoteca a 30 anos · 3% fixo · 80% de financiamento<br>Requer 20% de entrada + impostos e gastos, e aprovação do banco</div>
  </div>
  <div id="cta" class="clip st" data-start="0" data-duration="{DUR}" data-track-index="4">Salve este vídeo e envie para quem paga aluguel e quer a casa própria!</div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join(js)}
  tl.set({{}}, {{}}, {DUR});
  window.__timelines["main"] = tl;
</script>
</body></html>''')
print(ROWS)
