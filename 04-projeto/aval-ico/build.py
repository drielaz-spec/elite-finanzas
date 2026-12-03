"""Aval ICO — mesmo estilo de stella-brasileiros (referência snapgram ypx96ff7rpij). Vídeo já cortado e com CC (app Edits) + overlays no estilo da referência
(textos grandes, etiquetas com borda, listas com quadradinhos), com a identidade visual
da marca: Cakelan (títulos) + Lufga (apoio) e a paleta dourada.

Fontes: enquanto não recebemos os arquivos de Cakelan e Lufga, usamos Cormorant Garamond
(semelhante à Cakelan) e Urbanist (semelhante à Lufga). Para trocar, basta pôr os arquivos
em assets/fonts/ e mudar as duas linhas @font-face abaixo.

python3 build.py  → gera index.html e compositions/*.html
"""
import os

VIDEO = "assets/source.mp4"
DUR = 63.86
W, H = 1080, 1920

# Paleta da marca
CREME, OURO, BRONZE, ROSA, PRETO = "#ECCB99", "#BD9B68", "#987342", "#F9E0E0", "#202020"

FONTS = """
@font-face { font-family: 'Cakelan'; src: url('assets/fonts/cakelan-alt.woff2') format('woff2'); font-weight: 600; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-500.woff2') format('woff2'); font-weight: 500; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""
# Zona dos textos: acima da cabeça (y 225–560); legenda abaixo do queixo (y 1290).
CSS = FONTS + f"""
#root {{ position: absolute; inset: 0; }}
.zone {{ position: absolute; left: 70px; right: 70px; top: 225px; display: flex; flex-direction: column; align-items: center; gap: 12px; text-align: center;
         background: rgba(32,32,32,.80); border: 2px solid rgba(189,155,104,.55); border-radius: 22px; padding: 22px 26px 26px; }}
.sub {{ font-family: 'Lufga'; font-weight: 500; color: {CREME}; font-size: 40px; letter-spacing: .02em;
        text-shadow: 0 2px 6px rgba(0,0,0,.8); }}
.big {{ font-family: 'Cakelan'; font-weight: 600; color: #fff; font-size: 76px; line-height: 1.0; text-transform: uppercase;
        letter-spacing: .01em; text-shadow: 0 3px 10px rgba(0,0,0,.6); max-width: 920px; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }}
.gold {{ color: {CREME}; }}
.badge {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; background: {CREME} !important; font-size: 36px; letter-spacing: .08em; text-transform: uppercase;
          border: 3px solid {OURO}; border-radius: 10px; padding: 8px 24px; background: rgba(32,32,32,.55); }}
.pill {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; background: {OURO}; font-size: 38px; letter-spacing: .04em;
         text-transform: uppercase; border-radius: 12px; padding: 8px 26px; }}
.list {{ display: flex; flex-direction: column; align-items: flex-start; gap: 10px; }}
.item {{ display: flex; align-items: center; gap: 18px; font-family: 'Lufga'; font-weight: 700; color: #fff; font-size: 46px;
         text-transform: uppercase; text-shadow: 0 2px 8px rgba(0,0,0,.7); }}
.sq {{ width: 22px; height: 22px; border-radius: 5px; background: {OURO}; flex: none; }}
.ul {{ position: relative; display: inline-block; }}
.line {{ position: absolute; left: 0; right: 0; bottom: -8px; height: 6px; border-radius: 3px; background: {OURO}; transform-origin: left center; }}
"""

def scene(sid, dur, body, js):
    return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const IN = (s, t) => tl.fromTo(s, {{ opacity: 0, y: 18 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, t);
    const POP = (s, t) => tl.fromTo(s, {{ opacity: 0, scale: 0.85 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.8)" }}, t);
    const SL = (s, t) => tl.fromTo(s, {{ opacity: 0, x: -28 }}, {{ opacity: 1, x: 0, duration: 0.32, ease: "power2.out" }}, t);
    const DRAW = (s, t) => tl.fromTo(s, {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4, ease: "power3.out" }}, t);
{js}
    tl.to("#{sid}-out", {{ opacity: 0, duration: 0.18, ease: "power2.in" }}, {dur - 0.2:.2f});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

# (id, início, fim, corpo, js, sons)  — âncora + ~0,4 s; tempos do js são locais
S = [
    # você quer comprar 0.6 → 0.4 ; entrada 3.8 → 4.2
    ("hook", 0.4, 6.4, """    <div id="hook-out" class="zone">
      <div id="hook-s" class="sub">você quer comprar casa na Espanha</div>
      <div id="hook-t" class="big">mas ainda não tem os <span class="ul gold">20% de entrada?<span id="hook-l" class="line"></span></span></div>
    </div>""", 'IN("#hook-s", 0); POP("#hook-t", 3.2); DRAW("#hook-l", 3.6);', [(3.2, "whoosh-short")]),
    # Avalico 7.3 → 7.7 ; 100% 10.3 → 10.7 ; cumpra 12.9 → 13.3
    ("aval", 7.7, 15.9, """    <div id="aval-out" class="zone">
      <div id="aval-b" class="badge">Aval ICO</div>
      <div id="aval-t" class="big" style="font-size:96px">financie até <span class="gold">100%</span></div>
      <div id="aval-p" class="pill" style="font-size:32px">cumprindo os requisitos</div>
    </div>""", 'POP("#aval-b", 0); POP("#aval-t", 3.0); POP("#aval-p", 5.6);', [(0, "whoosh-short")]),
    # semanas 16.9 → 17.3 ; bancos 18.6 → 19.0 ; 100% 22.3 → 22.6
    ("prazo", 17.1, 23.3, """    <div id="prazo-out" class="zone">
      <div id="prazo-s" class="sub">faltam algumas semanas para terminar o ano</div>
      <div id="prazo-t" class="big" style="font-size:66px">alguns bancos <span class="gold">ainda</span> trabalham com o Aval ICO</div>
    </div>""", 'IN("#prazo-s", 0); POP("#prazo-t", 1.9);', []),
    # simulação 25.1 → 25.4 ; banco 27.5 → 27.9
    ("real", 25.4, 30.8, """    <div id="real-out" class="zone">
      <div id="real-b" class="badge">não é uma simulação genérica</div>
      <div id="real-t" class="big" style="font-size:66px">condições <span class="gold">reais</span> de um banco</div>
    </div>""", 'POP("#real-b", 0); POP("#real-t", 2.1);', []),
    # 30 anos 33.1 → 33.5 ; 635 35.3 → 35.7 ; bonificações 39.8 → 40.2
    ("cond", 31.3, 42.2, """    <div id="cond-out" class="zone">
      <div id="cond-b" class="badge">aval ICO · 100%</div>
      <div class="list">
        <div id="cond-1" class="item"><span class="sq"></span>Prazo de 30 anos</div>
        <div id="cond-2" class="item"><span class="sq"></span>Prestação <span class="gold" style="font-size:60px">635 €/mês</span></div>
        <div id="cond-3" class="item" style="font-size:36px"><span class="sq"></span>com todas as bonificações</div>
      </div>
    </div>""", 'POP("#cond-b", 0); SL("#cond-1", 2.2); SL("#cond-2", 4.4); SL("#cond-3", 8.9);', [(0, "whoosh-short")]),
    # depende 43.3 → 43.6 ; renda 44.1 → 44.4 ; dívidas 45.0 → 45.3 ; estabilidade 45.8 → 46.1 ; perfil 47.9 → 48.2
    ("dep", 43.6, 49.5, """    <div id="dep-out" class="zone">
      <div id="dep-s" class="sub">cada operação depende de</div>
      <div class="list">
        <div id="dep-1" class="item"><span class="sq"></span>Renda</div>
        <div id="dep-2" class="item"><span class="sq"></span>Dívidas</div>
        <div id="dep-3" class="item"><span class="sq"></span>Estabilidade profissional</div>
        <div id="dep-4" class="item"><span class="sq"></span>Perfil</div>
      </div>
    </div>""", 'IN("#dep-s", 0); SL("#dep-1", 0.8); SL("#dep-2", 1.7); SL("#dep-3", 2.5); SL("#dep-4", 4.6);', []),
    # brasileiro 50.3 → 50.7 ; 100% 55.3 → 55.7 ; comentários 57.2 → 57.6
    ("cta", 50.7, DUR, """    <div id="cta-out" class="zone">
      <div id="cta-s" class="sub">brasileiro na Espanha?</div>
      <div id="cta-t" class="big" style="font-size:66px">financiamento de até <span class="gold">100%</span></div>
      <div id="cta-p" class="pill">escreva nos comentários ↓</div>
    </div>""", 'IN("#cta-s", 0); POP("#cta-t", 4.6); POP("#cta-p", 6.9);', [(6.9, "pop")]),
]

os.makedirs("compositions", exist_ok=True)
hosts, sfx = [], []
for sid, st, en, body, js, sons in S:
    dur = round(min(en, DUR) - st, 2)
    open(f"compositions/{sid}.html", "w").write(scene(sid, dur, body, "    " + js))
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" '
                 f'data-duration="{dur}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')
    sfx += [(round(st + t, 2), n) for t, n in sons]
audio = [f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t}" data-duration="0.55" data-track-index="5" data-volume="0.22"></audio>'
         for i, (t, n) in enumerate(sfx)]

open("index.html", "w").write(f"""<!doctype html>
<html lang="pt">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #footage {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0"
             playsinline data-has-audio="true" data-volume="1"></video>
{chr(10).join(hosts)}
{chr(10).join(audio)}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("cenas:", len(S), "| sons:", len(sfx))
