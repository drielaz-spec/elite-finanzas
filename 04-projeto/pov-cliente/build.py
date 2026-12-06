"""POV — financiamento impossível. Meme (18 s) com o texto da Driele aparecendo frase por frase,
num cartão claro na parede acima da cabeça (y 140–620), identidade da marca.
python3 build.py → index.html + compositions/pov.html
"""
import html

VIDEO, DUR, W, H = "assets/source.mp4", 18.2, 1080, 1920
CREME, OURO, BRONZE, PRETO = "#ECCB99", "#BD9B68", "#987342", "#202020"
FONTS = """
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-500.woff2') format('woff2'); font-weight: 500; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""
TITLE = "POV: Tentando conseguir um financiamento para um cliente com:"
ITENS = [  # (texto, entra)
    ("💸 3 pensões alimentícias (3 filhos, 3 mães)", 2.0),
    ("🚗 400 € de prestação do carro", 4.6),
    ("💳 300 € de mensalidade do cartão de crédito", 7.0),
    ("🏦 250 € de empréstimo pessoal", 9.4),
    ("📉 Taxa de esforço já a pedir socorro", 11.8),
    ("🏡 E o cliente quer 100% de financiamento + despesas", 14.3),
]
rows = "\n".join(
    f'      <div id="i{k}" class="it{" last" if k == len(ITENS) - 1 else ""}">{html.escape(t)}</div>' for k, (t, _) in enumerate(ITENS))
js = "\n".join(
    f'    tl.fromTo("#i{k}", {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.32, ease: "power2.out" }}, {t});'
    for k, (_, t) in enumerate(ITENS))
pov = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .card {{ position: absolute; left: 50px; right: 50px; top: 140px; background: rgba(255,251,245,.93); border-radius: 22px;
             padding: 22px 28px 24px; box-shadow: 0 10px 30px rgba(0,0,0,.18); border-left: 10px solid {OURO}; }}
    .t {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; font-size: 40px; line-height: 1.15; margin-bottom: 14px; }}
    .t b {{ color: {BRONZE}; }}
    .it {{ font-family: 'Lufga'; font-weight: 500; color: {PRETO}; font-size: 34px; line-height: 1.2; margin-top: 8px; opacity: 0; }}
    .last {{ font-weight: 700; background: {CREME}; border-radius: 10px; padding: 4px 10px; margin-left: -10px; }}
  </style>
  <div id="root" data-composition-id="pov" data-width="{W}" data-height="{H}">
    <div id="card" class="card">
      <div id="tt" class="t"><b>POV:</b> {html.escape(TITLE[5:])}</div>
{rows}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#card", {{ opacity: 0, y: -16 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }}, 0.2);
{js}
    tl.fromTo("#i{len(ITENS) - 1}", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.18, yoyo: true, repeat: 1, ease: "power1.inOut" }}, {ITENS[-1][1] + 0.35});
    window.__timelines["pov"] = tl;
  </script>
</template>
"""
open("compositions/pov.html", "w").write(pov)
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
      <div id="pov" data-composition-id="pov" data-composition-src="compositions/pov.html" data-start="0" data-duration="{DUR}"
           data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("ok")
