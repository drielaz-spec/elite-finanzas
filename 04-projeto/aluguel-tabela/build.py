R=0.03/12; N=360
ROWS=[]
for p in range(150,501,50):
    c=p*1000*0.8*R/(1-(1+R)**-N)
    ROWS.append((f"{round(c):,}".replace(",","."), f"{p*1000:,}".replace(",",".")))
DUR=12
rows="".join(f'<div class="row" id="r{i}"><span class="l">{a} €</span><span class="r">{b} €</span></div>' for i,(a,b) in enumerate(ROWS))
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
#title {{ position: absolute; top: 262px; left: 80px; width: 850px; text-align: center; opacity: 0;
          font-family: 'Instrument Serif'; font-size: 60px; line-height: 1.12; color: #1E1B18; }}
#title span {{ background: #FBF8F3; padding: 2px 20px 8px; border-radius: 14px;
               -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
#card {{ position: absolute; top: 560px; left: 80px; width: 850px; background: #FBF8F3; border-radius: 28px;
         padding: 36px 44px 30px; opacity: 0; }}
.hdr {{ display: flex; justify-content: space-between; border-bottom: 2px solid #D9CFC3; padding-bottom: 16px; margin-bottom: 10px; }}
.hd {{ width: 50%; font-family: 'Inter'; font-weight: 500; font-size: 26px; color: #6B635B; line-height: 1.25; }}
.hd b {{ display: block; font-family: 'Instrument Serif'; font-weight: 400; font-size: 52px; color: #1E1B18; }}
.hd.c2 {{ text-align: right; }} .hd.c2 b {{ color: #8A5C3A; }}
.row {{ display: flex; justify-content: space-between; opacity: 0; padding: 4px 0; border-bottom: 1px solid #EDE6DC; }}
.row span {{ font-family: 'Instrument Serif'; font-style: italic; font-size: 58px; line-height: 1.12; color: #1E1B18; }}
.row .r {{ color: #8A5C3A; }}
#foot {{ margin-top: 18px; font-family: 'Inter'; font-weight: 500; font-size: 25px; line-height: 1.4; color: #6B635B; text-align: center; opacity: 0; }}
#cta {{ position: absolute; top: 1500px; left: 80px; width: 850px; text-align: center; opacity: 0;
        font-family: 'Inter'; font-weight: 600; font-size: 34px; line-height: 1.3; color: #1E1B18; }}
#cta span {{ background: #FBF8F3; padding: 6px 18px 8px; border-radius: 12px;
             -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
</style></head>
<body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="{DUR}">
  <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1"></audio>
  <div id="title" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2"><span>Se você paga este aluguel na Espanha, veja que casa poderia comprar com uma prestação parecida</span></div>
  <div id="card" class="clip" data-start="0" data-duration="{DUR}" data-track-index="3">
    <div class="hdr"><div class="hd"><b>Aluguel</b>por mês</div><div class="hd c2"><b>Casa própria</b>valor de compra</div></div>
    {rows}
    <div id="foot">Hipoteca a 30 anos · 3% fixo · 80% de financiamento<br>Requer 20% de entrada + impostos e gastos, e aprovação do banco</div>
  </div>
  <div id="cta" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4"><span>Salve este vídeo e envie para quem paga aluguel e quer a casa própria</span></div>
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
