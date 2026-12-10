"""«10 coisas ruins de morar de aluguel na Espanha» (V19) — vídeo já cortado: não se corta nada.
Um card por vez no suéter (abaixo do queixo), sincronizado com a fala.
Marca nova (Kit de marca): Instrument Serif nos títulos, Inter no texto, Linho/Tinta, caramelo como único destaque,
fundidos suaves, sem rebote nem golpes de escala. ✕ terracota (ruim) e ✓ verde-sálvia (bom), tons não saturados.
Zonas seguras (REGRAS-DE-EDICAO.md): esquerda ≥ 80, direita ≥ 150, base ≤ 1450; rosto livre.
python3 build.py → index.html + compositions/cards.html
"""
import html

VIDEO, DUR, W, H = "assets/source.mp4", 94.6, 1080, 1920
LINHO, TINTA, CINZA, CARAMELO = "#FBF8F3", "#1E1B18", "#6B635B", "#8A5C3A"
RUIM, BOM = "#A04A3C", "#5C7A57"
FONTS = """
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-normal.woff2') format('woff2'); font-style: normal; }
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-italic.woff2') format('woff2'); font-style: italic; }
@font-face { font-family: 'Inter'; src: url('assets/fonts/inter-var.woff2') format('woff2'); font-weight: 100 900; }
"""
# (início, fim, tipo, etiqueta, texto). tipo: t = título serifado, x = ruim, v = bom, i = informação, c = CTA
# [palavra] → caramelo (um destaque por card)
CARDS = [
    (0.10, 1.80, "t", "", "O lado ruim de viver de [aluguel]"),
    (1.90, 5.35, "x", "01", "Todo mês o dinheiro sai e não volta como [patrimônio]"),
    (5.45, 9.00, "x", "02", "Você já paga uma hipoteca: a do [proprietário]"),
    (9.15, 15.80, "x", "03", "Na renovação, o aluguel pode [subir]"),
    (15.95, 20.50, "x", "04", "O proprietário pode [não renovar] o contrato"),
    (20.65, 24.90, "x", "05", "Fiança e garantias: dinheiro parado que [não é seu]"),
    (25.05, 30.40, "x", "06", "Contrato, nóminas, avalista… e você [não constrói nada]"),
    (30.60, 35.15, "x", "07", "Visitar apartamento com [mais 30 pessoas] na fila"),
    (35.30, 38.80, "x", "08", "Pintar a parede? Primeiro, [permissão]"),
    (38.95, 43.20, "x", "09", "Cachorro, gato, criança? Para muitos, [é um não]"),
    (43.35, 47.65, "x", "10", "Cada mudança custa dinheiro, energia e [caixas]"),
    (47.85, 50.10, "t", "", "E o que muda com a sua [casa própria]?"),
    (50.30, 55.00, "v", "01", "Parte do que você paga vira [patrimônio seu]"),
    (55.10, 59.10, "v", "02", "Tipo fixo: a prestação [não muda] durante o prazo"),
    (59.25, 61.80, "v", "03", "Ninguém te pede [para sair]"),
    (61.95, 65.60, "v", "04", "A parede, o pet e a reforma: [decisão sua]"),
    (65.75, 70.20, "v", "05", "Pode [amortizar antes], conforme o contrato"),
    (70.35, 75.15, "i", "", "Comprar também tem custos: entrada, impostos, comunidade, IBI, [seguro]"),
    (75.30, 80.80, "i", "", "O primeiro passo é [fazer as contas]"),
    (83.10, 87.20, "i", "", "Pagar aluguel não significa que você [pode pagar] uma hipoteca"),
    (87.30, 89.55, "i", "", "Mas vale a pena [estudar os números]"),
    (89.70, 94.55, "c", "", "Comente [CASA]"),
]
LABEL = {"x": "O lado ruim do aluguel", "v": "Com a casa própria", "i": "Antes de comprar"}

def rich(t):
    t = html.escape(t)
    return t.replace("[", f'<span class="hl">').replace("]", "</span>")

ICON = {
    "x": f'<span class="ic" style="background:{RUIM}"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/></svg></span>',
    "v": f'<span class="ic" style="background:{BOM}"><svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5" stroke="#fff" stroke-width="3.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></span>',
}

body, js = [], []
for k, (a, b, kind, num, txt) in enumerate(CARDS):
    if kind in ("t", "c"):
        inner = f'<div class="ttl">{rich(txt)}</div>'
        if kind == "c":
            inner += '<div class="sub">e vamos estudar o seu financiamento</div><div class="sig">@drielehipotecas</div>'
    else:
        lab = LABEL[kind] + (f' <i class="n">{num}</i>' if num else "")
        inner = (f'<div class="lab">{lab}</div><div class="row">{ICON.get(kind, "")}'
                 f'<div class="txt">{rich(txt)}</div></div>')
    body.append(f'    <div id="c{k}" class="card k-{kind}">{inner}</div>')
    js.append(f'    tl.fromTo("#c{k}", {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: "power2.out" }}, {a:.2f});')
    if kind in ("x", "v"):
        js.append(f'    tl.fromTo("#c{k} .ic", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4, ease: "sine.out" }}, {a + 0.25:.2f});')
    js.append(f'    tl.to("#c{k}", {{ opacity: 0, duration: 0.35, ease: "power1.in" }}, {b - 0.35:.2f});')

cards = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .card {{ position: absolute; left: 80px; right: 150px; bottom: 480px; opacity: 0;
             background: rgba(251,248,243,.95); color: {TINTA}; border-radius: 22px; padding: 20px 28px 24px; }}
    .lab {{ font-family: 'Inter'; font-weight: 600; font-size: 24px; letter-spacing: .14em; text-transform: uppercase; color: {CINZA};
            margin-bottom: 10px; }}
    .lab .n {{ font-family: 'Instrument Serif'; font-style: italic; font-size: 34px; letter-spacing: 0; text-transform: none;
               color: {CARAMELO}; margin-left: 6px; position: relative; top: 3px; }}
    .row {{ display: flex; align-items: center; gap: 22px; }}
    .ic {{ flex: none; width: 76px; height: 76px; border-radius: 50%; display: flex; align-items: center; justify-content: center; }}
    .ic svg {{ width: 44px; height: 44px; }}
    .txt {{ font-family: 'Inter'; font-weight: 600; font-size: 54px; line-height: 1.1; letter-spacing: -0.01em; }}
    .k-i .txt {{ font-size: 50px; }}
    .ttl {{ font-family: 'Instrument Serif'; font-size: 92px; line-height: 0.98; letter-spacing: -0.02em; text-align: center; }}
    .sig {{ font-family: 'Inter'; font-weight: 500; font-size: 24px; letter-spacing: .14em; color: {CINZA}; text-align: center; margin-top: 12px; }}
    .sub {{ font-family: 'Inter'; font-weight: 500; font-size: 36px; line-height: 1.2; text-align: center; margin-top: 6px; }}
    .hl {{ color: {CARAMELO}; }}
    .k-t .ttl, .k-c .ttl {{ padding: 4px 0; }}
    .top {{ position: absolute; left: 80px; right: 150px; top: 262px; opacity: 0; background: rgba(251,248,243,.95); color: {TINTA};
            border-radius: 20px; padding: 14px 24px 16px; text-align: center; }}
    .top .h {{ font-family: 'Instrument Serif'; font-size: 58px; line-height: 1.0; letter-spacing: -0.02em; }}
    .top .h .n {{ font-style: italic; color: {CARAMELO}; }}
    .top .s {{ font-family: 'Inter'; font-weight: 500; font-size: 30px; line-height: 1.2; color: {CINZA}; margin-top: 6px; }}
  </style>
  <div id="root" data-composition-id="cards" data-width="{W}" data-height="{H}">
    <div id="top" class="top"><div class="h"><span class="n">10</span> coisas ruins de morar<br>de aluguel na Espanha</div><div class="s">(e o que muda com a casa própria) 🇪🇸🏠</div></div>
{chr(10).join(body)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    tl.fromTo("#top", {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.8, ease: "power2.out" }}, 0.1);
    window.__timelines["cards"] = tl;
  </script>
</template>
"""
open("compositions/cards.html", "w").write(cards)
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
      <div id="cards" data-composition-id="cards" data-composition-src="compositions/cards.html" data-start="0" data-duration="{DUR}"
           data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("cards:", len(CARDS))
