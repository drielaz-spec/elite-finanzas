"""Vídeo já cortado e com CC (app Edits) + overlays no estilo da referência
(textos grandes, etiquetas com borda, listas com quadradinhos), com a identidade visual
da marca: Cakelan (títulos) + Lufga (apoio) e a paleta dourada.

Fontes: enquanto não recebemos os arquivos de Cakelan e Lufga, usamos Cormorant Garamond
(semelhante à Cakelan) e Urbanist (semelhante à Lufga). Para trocar, basta pôr os arquivos
em assets/fonts/ e mudar as duas linhas @font-face abaixo.

python3 build.py  → gera index.html e compositions/*.html
"""
import os

VIDEO = "assets/source.mp4"
DUR = 57.56
W, H = 1080, 1920

# Paleta da marca
CREME, OURO, BRONZE, ROSA, PRETO = "#ECCB99", "#BD9B68", "#987342", "#F9E0E0", "#202020"

FONTS = """
@font-face { font-family: 'Cakelan'; src: url('assets/fonts/cakelan-alt.woff2') format('woff2'); font-weight: 600; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-500.woff2') format('woff2'); font-weight: 500; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""
# Zona dos textos: uns 3 cm abaixo do queixo (y 1250–1510). O vídeo não tem mais CC.
CSS = FONTS + f"""
#root {{ position: absolute; inset: 0; }}
.zone {{ position: absolute; left: 80px; right: 80px; top: 1260px; display: flex; flex-direction: column; align-items: center; gap: 14px; text-align: center; }}
.sub {{ font-family: 'Lufga'; font-weight: 500; color: {CREME}; font-size: 40px; letter-spacing: .02em;
        text-shadow: 0 2px 6px rgba(0,0,0,.8); }}
.big {{ font-family: 'Cakelan'; font-weight: 600; color: #fff; font-size: 76px; line-height: 1.0; text-transform: uppercase;
        letter-spacing: .01em; text-shadow: 0 3px 10px rgba(0,0,0,.6); max-width: 920px; font-variant-numeric: lining-nums; font-feature-settings: 'lnum' 1; }}
.gold {{ color: {CREME}; }}
.badge {{ font-family: 'Lufga'; font-weight: 700; color: {CREME}; font-size: 38px; letter-spacing: .08em; text-transform: uppercase;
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
    # brasileiro 0.90 → 1.3 ; Espanha 1.76 → 2.2 ; aluguel 3.70 → 4.1 ; piso 5.54 → 5.9 ; buscar 8.20 → 8.6
    ("hook", 1.3, 4.0, """    <div id="hook-out" class="zone">
      <div id="hook-s" class="sub">se você é brasileiro</div>
      <div id="hook-t" class="big">e mora na <span class="ul gold">Espanha<span id="hook-l" class="line"></span></span></div>
    </div>""", 'IN("#hook-s", 0); POP("#hook-t", 0.9); DRAW("#hook-l", 1.3);', [(0.9, "whoosh-short")]),
    ("dor", 4.1, 10.9, """    <div id="dor-out" class="zone">
      <div class="list">
        <div id="dor-1" class="item"><span class="sq"></span>Cansado de pagar aluguel</div>
        <div id="dor-2" class="item"><span class="sq"></span>De compartilhar piso</div>
        <div id="dor-3" class="item"><span class="sq"></span>De buscar aluguel</div>
      </div>
    </div>""", 'SL("#dor-1", 0); SL("#dor-2", 1.8); SL("#dor-3", 4.5);', []),
    # mensagem 11.20 → 11.6
    ("msg", 11.6, 14.2, """    <div id="msg-out" class="zone"><div id="msg-t" class="big">Essa mensagem<br>é para <span class="gold">você</span></div></div>""",
     'POP("#msg-t", 0);', []),
    # broker 13.92 → 14.3 ; brasileiros 15.92 → 16.3
    ("quem", 14.3, 19.3, """    <div id="quem-out" class="zone">
      <div id="quem-b" class="badge">Driele · Broker hipotecária</div>
      <div id="quem-t" class="big" style="font-size:66px">Ajudo brasileiros a<br><span class="gold">sair do aluguel</span></div>
    </div>""", 'POP("#quem-b", 0); IN("#quem-t", 2.0);', []),
    # residência 20.82 → 21.2 ; trabalho 24.56 → 25.0 ; dívidas 26.78 → 27.2 ; principal 30.20 → 30.6
    ("req", 21.2, 33.5, """    <div id="req-out" class="zone">
      <div class="list">
        <div id="req-1" class="item"><span class="sq"></span>Residência legal</div>
        <div id="req-2" class="item"><span class="sq"></span>Trabalho estável</div>
        <div id="req-3" class="item"><span class="sq"></span>Sem dívidas muito altas</div>
      </div>
      <div id="req-p" class="pill" style="margin-top:12px">Requisito principal</div>
    </div>""",
     'SL("#req-1", 0); SL("#req-2", 3.8); SL("#req-3", 6.0);\n'
     '    tl.to("#req-out .item", { color: "' + CREME + '", duration: 0.2, stagger: 0.1 }, 9.4); POP("#req-p", 9.4);',
     [(9.4, "whoosh-short")]),
    # casos 35.20 → 35.6 ; 100% 37.28 → 37.6
    ("pct", 35.6, 39.3, """    <div id="pct-out" class="zone">
      <div id="pct-s" class="sub">em alguns casos</div>
      <div id="pct-t" class="big" style="font-size:120px">até <span class="gold">100%</span></div>
    </div>""", 'IN("#pct-s", 0); POP("#pct-t", 2.0);', []),
    # gastos 38.90 → 39.3 ; podemos 40.52 → 40.9
    ("gastos", 39.35, 43.4, """    <div id="gastos-out" class="zone">
      <div id="gastos-t" class="big">Não tem para<br>os gastos?</div>
      <div id="gastos-p" class="pill">Podemos buscar outras soluções</div>
    </div>""", 'POP("#gastos-t", 0); POP("#gastos-p", 1.55);', []),
    # comentários 50.64 → 51.0 (chamada parada até o fim)
    ("cta", 51.0, DUR, """    <div id="cta-out" class="zone">
      <div id="cta-s" class="sub">escreva nos comentários ↓</div>
      <div id="cta-t" class="big" style="font-size:110px"><span class="gold">“Casa”</span></div>
    </div>""", 'IN("#cta-s", 0); POP("#cta-t", 0.3);', []),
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
