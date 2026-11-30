"""«Brasileiros na Espanha» — estilo «Episódio 2» (banco-de-estilos/diario-30-dias).

python3 build.py   → gera index.html e compositions/*.html
Tempos no vídeo cortado. Cada texto entra ~0,4 s depois da palavra-âncora.
"""
import html, json, os

VIDEO = "assets/source.mp4"
DUR = 75.1
SPEECH_START = 3.25           # antes disso: você pondo o telefone na mesa (sem texto)
W, H = 1080, 1920

FONTS = """
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrument-serif.woff2') format('woff2'); }
@font-face { font-family: 'Poppins Italic'; src: url('assets/fonts/poppins-800-italic.woff2') format('woff2'); font-weight: 800; font-style: italic; }
@font-face { font-family: 'Courier Prime'; src: url('assets/fonts/courier-prime-700-italic.woff2') format('woff2'); font-weight: 700; font-style: italic; }
"""
CSS = FONTS + """
#root { position: absolute; inset: 0; }
.top { position: absolute; left: 80px; right: 80px; top: 250px; display: flex; flex-direction: column; align-items: center; gap: 18px; text-align: center; }
.serif { font-family: 'Instrument Serif'; color: #fff; font-size: 74px; line-height: 1.0; text-shadow: 0 2px 4px rgba(0,0,0,.7), 0 0 18px rgba(0,0,0,.45); }
.tipo { font-family: 'Courier Prime'; font-weight: 700; font-style: italic; color: #fff; font-size: 40px;
        text-shadow: 0 2px 4px rgba(0,0,0,.95), 0 0 16px rgba(0,0,0,.75); }
.cur { font-family: 'Poppins Italic'; font-weight: 800; font-style: italic; color: #fff; font-size: 64px; line-height: 1.1;
       text-shadow: 0 2px 4px rgba(0,0,0,.6), 0 0 16px rgba(0,0,0,.4); }
.list { display: flex; flex-direction: column; align-items: flex-start; gap: 6px; }
.li { font-family: 'Poppins Italic'; font-weight: 800; font-style: italic; color: #fff; font-size: 44px; line-height: 1.15;
      text-shadow: 0 2px 4px rgba(0,0,0,.7), 0 0 14px rgba(0,0,0,.45); }
.ch { opacity: 0; }
"""

def scene(sid, dur, body, js):
    return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const FADE = (s, t) => tl.fromTo(s, {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, t);
    const POP = (s, t) => tl.fromTo(s, {{ opacity: 0, scale: 0.88 }}, {{ opacity: 1, scale: 1, duration: 0.28, ease: "back.out(1.7)" }}, t);
    const TYPE = (s, t, step) => document.querySelectorAll(s + " .ch").forEach((c, i) => tl.set(c, {{ opacity: 1 }}, t + i * step));
{js}
    tl.to("#{sid}-out", {{ opacity: 0, duration: 0.15, ease: "power2.in" }}, {dur - 0.17:.2f});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def typed(text):
    return "".join(f'<span class="ch">{html.escape(c)}</span>' for c in text)

# (id, início, fim, corpo, js)  — tempos locais no js
S = [
    # âncoras: brasileiro 4.00 → 4.4 ; cansado 6.24 → 6.7
    ("hook", 4.4, 17.7, f"""    <div id="hook-out" class="top">
      <div id="hook-t" class="serif">Se você é brasileiro<br>e mora na Espanha 🇪🇸</div>
      <div id="hook-l" class="tipo">{typed("e está cansado de pagar aluguel…")}</div>
    </div>""", '    FADE("#hook-t", 0);\n    TYPE("#hook-l", 2.3, 0.05);'),
    # âncora: mensagem 17.58 → 18.0
    ("msg", 18.0, 22.4, """    <div id="msg-out" class="top"><div id="msg-t" class="cur">Essa mensagem<br>é para você 👇</div></div>""",
     '    POP("#msg-t", 0);'),
    # âncora: broker 22.26 → 22.7
    ("quem", 22.7, 29.3, """    <div id="quem-out" class="top"><div id="quem-t" class="cur" style="font-size:58px">Driele · broker<br>hipotecária 🏠</div></div>""",
     '    POP("#quem-t", 0);'),
    # âncoras: residência 30.46 → 30.9 ; trabalho 34.54 → 35.0 ; dívidas 36.60 → 37.0 ; principal 41.44 → 41.9
    ("lista", 30.9, 52.3, """    <div id="lista-out">
      <div class="top"><div id="lista-h" class="cur" style="font-size:52px">✅ Requisito principal<br>para pedir hipoteca</div></div>
      <div class="list" style="position:absolute; left:120px; right:80px; top:1190px">
        <div id="lista-1" class="li">1. Residência legal na Espanha</div>
        <div id="lista-2" class="li">2. Trabalho estável</div>
        <div id="lista-3" class="li">3. Sem dívidas muito altas</div>
      </div>
    </div>""",
     '    FADE("#lista-1", 0); FADE("#lista-2", 4.1); FADE("#lista-3", 6.1);\n'
     '    tl.to("#lista-out .li", { color: "#FFD400", duration: 0.2, stagger: 0.12 }, 11.0);\n'
     '    POP("#lista-h", 11.0);'),
    # âncoras: gastos 53.74 → 54.2 ; podemos 55.68 → 56.1
    ("gastos", 54.2, 59.0, f"""    <div id="gastos-out" class="top">
      <div id="gastos-t" class="cur">Não tem para<br>os gastos?</div>
      <div id="gastos-l" class="tipo">{typed("podemos buscar outras soluções")}</div>
    </div>""", '    POP("#gastos-t", 0);\n    TYPE("#gastos-l", 1.9, 0.045);'),
    # âncora: comentários 67.40 → 67.9 (chamada parada até o fim)
    ("cta", 67.9, DUR, """    <div id="cta-out" class="top"><div id="cta-t" class="cur" style="font-size:76px">Comenta<br>“CASA” 🏠</div></div>""",
     '    POP("#cta-t", 0);'),
]

os.makedirs("compositions", exist_ok=True)
hosts = []
for sid, st, en, body, js in S:
    dur = round(min(en, DUR) - st, 2)
    open(f"compositions/{sid}.html", "w").write(scene(sid, dur, body, js))
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" '
                 f'data-duration="{dur}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')

# Legenda pequena: uma palavra, serif fina, ao lado direito do corpo (como na referência)
words = json.load(open("words.json"))
items, sets = [], []
for i, (t, s, e) in enumerate(words):
    s = max(SPEECH_START, s); nxt = words[i + 1][1] if i + 1 < len(words) else DUR
    end = max(min(max(nxt, s + 0.12), max(e, s + 0.25) + 0.3, DUR - 0.05), s + 0.12)
    items.append(f'    <div id="pw{i}" class="pw">{html.escape(t)}</div>')
    sets.append(f'    tl.set("#pw{i}", {{ visibility: "visible", opacity: 1 }}, {s:.3f}); tl.set("#pw{i}", {{ opacity: 0, visibility: "hidden" }}, {end:.3f});')
open("compositions/palavras.html", "w").write(f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .pw {{ position: absolute; left: 660px; width: 340px; top: 1060px; text-align: center; font-family: 'Instrument Serif';
           font-size: 52px; color: #fff; text-shadow: 0 2px 4px rgba(0,0,0,.8), 0 0 12px rgba(0,0,0,.5); opacity: 0; visibility: hidden; }}
  </style>
  <div id="root" data-composition-id="palavras" data-width="{W}" data-height="{H}">
{chr(10).join(items)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
    window.__timelines["palavras"] = tl;
  </script>
</template>
""")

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
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 38%; }}
      #footage {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #scrim {{ position: absolute; left: 0; top: 0; width: {W}px; height: 820px; z-index: 2;
                background: linear-gradient(to bottom, rgba(0,0,0,.40) 0%, rgba(0,0,0,.2) 55%, rgba(0,0,0,0) 100%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="cam">
        <video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0"
               playsinline data-has-audio="true" data-volume="1"></video>
      </div>
      <div id="scrim" class="clip" data-start="0" data-duration="{DUR}" data-track-index="1" data-layout-ignore></div>
{chr(10).join(hosts)}
      <div id="palavras" data-composition-id="palavras" data-composition-src="compositions/palavras.html" data-start="0"
           data-duration="{DUR}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      // Zoom pedido no início: aproximação rápida quando você começa a falar, volta no «Essa mensagem…»
      tl.to("#cam", {{ scale: 1.08, duration: 0.4, ease: "power2.out" }}, {SPEECH_START});
      tl.to("#cam", {{ scale: 1.0, duration: 0.4, ease: "power2.out" }}, 17.75);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print("cenas:", len(S), "| palavras:", len(words))
