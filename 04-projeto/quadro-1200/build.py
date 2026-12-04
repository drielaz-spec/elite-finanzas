"""Quadro «1.200 €» — vídeo já cortado e tratado (som/imagem). Acrescenta:
- legenda complementar na parede livre acima do quadro (y ~300), frases curtas, texto #202020 e a palavra falada
  numa pílula dourada (marca);
- zooms rápidos (0,35 s) nas viradas do roteiro, para dar dinâmica.
python3 build.py → index.html + compositions/legenda.html
"""
import html, json, os, re

VIDEO, DUR, W, H = "assets/source.mp4", 86.38, 1080, 1920
CREME, OURO, PRETO = "#ECCB99", "#BD9B68", "#202020"
FONTS = """
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""

d = json.load(open("assets/transcript-whisper.json"))
Wd = [[w["word"].strip(), w["start"], w["end"]] for s in d["segments"] for w in s["words"]]
# juntar números que o Whisper separa («1» «.200» → «1.200», «35» «%» → «35%»)
M = []
for t, s, e in Wd:
    if M and (t.startswith((".", ",")) and t[1:2].isdigit() and M[-1][0][-1:].isdigit() or t == "%"):
        M[-1][0] += t; M[-1][2] = e
    else:
        M.append([t, s, e])
FIX = {"compra-venda.": "compra e venda."}
M = [[FIX.get(t, t), s, e] for t, s, e in M]

groups, cur = [], []
for i, w in enumerate(M):
    cur.append(w)
    gap = M[i + 1][1] - w[2] if i + 1 < len(M) else 9
    if len(cur) == 4 or re.search(r"[.,?!]$", w[0]) or gap >= 0.3 or i + 1 == len(M):
        groups.append(cur); cur = []

body, js = [], []
for g, ws in enumerate(groups):
    st = max(0.1, ws[0][1])
    en = min(groups[g + 1][0][1] if g + 1 < len(groups) else DUR - 0.05, ws[-1][2] + 0.45)
    en = max(en, st + 0.35)
    spans = " ".join(f'<span id="c{g}_{k}" class="w">{html.escape(t)}</span>' for k, (t, s, e) in enumerate(ws))
    body.append(f'    <div id="cg{g}" class="cg"><span class="pad">{spans}</span></div>')
    js.append(f'    tl.set("#cg{g}", {{ visibility: "visible", opacity: 1 }}, {st:.3f});')
    js.append(f'    tl.fromTo("#cg{g}", {{ y: 10 }}, {{ y: 0, duration: 0.18, ease: "power2.out" }}, {st:.3f});')
    for k, (t, s, e) in enumerate(ws):
        on = max(st, s)
        off = max(on + 0.06, min(ws[k + 1][1] if k + 1 < len(ws) else en, en))
        js.append(f'    tl.set("#c{g}_{k}", {{ backgroundColor: "{OURO}", color: "{PRETO}" }}, {on:.3f}); '
                  f'tl.set("#c{g}_{k}", {{ backgroundColor: "rgba(0,0,0,0)", color: "{PRETO}" }}, {off:.3f});')
    js.append(f'    tl.set("#cg{g}", {{ opacity: 0, visibility: "hidden" }}, {en:.3f});')

os.makedirs("compositions", exist_ok=True)
open("compositions/legenda.html", "w").write(f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .cg {{ position: absolute; left: 70px; right: 70px; top: 300px; text-align: center; opacity: 0; visibility: hidden;
           font-family: 'Lufga'; font-weight: 700; font-size: 52px; line-height: 1.35; color: {PRETO};
           text-shadow: 0 0 10px rgba(255,255,255,.9), 0 0 2px rgba(255,255,255,.9); }}
    .cg {{ display: flex; justify-content: center; }}
    .cg > .pad {{ display: inline-block; background: rgba(255,251,245,.88); border-radius: 18px; padding: 6px 14px; box-shadow: 0 4px 14px rgba(0,0,0,.12); }}
    .w {{ display: inline-block; padding: 0 8px; border-radius: 10px; }}
  </style>
  <div id="root" data-composition-id="legenda" data-width="{W}" data-height="{H}">
{chr(10).join(body)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    window.__timelines["legenda"] = tl;
  </script>
</template>
""")

# Zooms rápidos nas viradas (alternando aproximar/voltar); 90 mil é o mais forte.
Z = [(0.05, 1.06), (11.3, 1.0), (17.8, 1.06), (30.8, 1.0), (32.5, 1.07), (38.5, 1.0), (43.9, 1.06),
     (52.0, 1.0), (55.4, 1.12), (59.5, 1.0), (61.6, 1.06), (70.0, 1.0), (73.4, 1.08), (78.4, 1.0)]
zoom_js = "\n      ".join(f'tl.to("#cam", {{ scale: {z}, duration: 0.35, ease: "power2.out" }}, {t});' for t, z in Z)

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
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 42%; }}
      #footage {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="cam">
        <video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0"
               playsinline data-has-audio="true" data-volume="1"></video>
      </div>
      <div id="legenda" data-composition-id="legenda" data-composition-src="compositions/legenda.html" data-start="0"
           data-duration="{DUR}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cam", {{ scale: 1.0 }}, 0);
      {zoom_js}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print("frases:", len(groups), "|", " / ".join(" ".join(t for t, s, e in g) for g in groups[:10]))
