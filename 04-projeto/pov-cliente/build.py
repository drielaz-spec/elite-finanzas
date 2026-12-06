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
def typed(txt, cid):
    # cada caractere num span (emoji conta como 1), para o efeito de digitação
    return "".join(f'<span class="ch">{html.escape(c)}</span>' for c in txt)
STEP = 0.035
rows = "\n".join(
    f'      <div id="i{k}" class="it{" last" if k == len(ITENS) - 1 else ""}">{typed(t, k)}</div>' for k, (t, _) in enumerate(ITENS))
js = "\n".join(
    f'    document.querySelectorAll("#i{k} .ch").forEach((c, j) => tl.set(c, {{ opacity: 1 }}, {t} + j * STEP));'
    for k, (_, t) in enumerate(ITENS))
js = f"    const STEP = {STEP};\n" + '    document.querySelectorAll("#tt .ch").forEach((c, j) => tl.set(c, { opacity: 1 }, 0.2 + j * 0.03));\n' + js
pov = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .card {{ position: absolute; left: 90px; right: 150px; top: 270px; }}
    .t {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; font-size: 42px; line-height: 1.15; margin-bottom: 10px;\n          text-shadow: 0 0 14px rgba(255,255,255,.95), 0 0 4px rgba(255,255,255,.95); }}
    .t b {{ color: {BRONZE}; }}
    .it {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; font-size: 35px; line-height: 1.18; margin-top: 8px;\n           text-shadow: 0 0 14px rgba(255,255,255,.95), 0 0 4px rgba(255,255,255,.95); }}\n    .ch {{ opacity: 0; }}
    .last {{ color: {PRETO}; text-decoration: underline; text-decoration-color: {OURO}; text-decoration-thickness: 6px; text-underline-offset: 8px; }}
  </style>
  <div id="root" data-composition-id="pov" data-width="{W}" data-height="{H}">
    <div id="card" class="card">
      <div id="tt" class="t">{typed(TITLE, "t")}</div>
{rows}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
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
