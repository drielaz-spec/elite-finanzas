"""«Os 5 números» — edição minimalista no estilo do modelo (@thehomebuyercoach),
com a identidade da marca (Cakelan/Lufga → Cormorant Garamond/Urbanist; paleta dourada).

Elementos: título fixo no topo (pílula creme + pílula preta), painel com a lista que se
monta enquanto ela fala, e legenda de 2–3 palavras com a palavra-chave numa caixinha dourada.
python3 build.py  → index.html + compositions/*.html
"""
import html, json, os, re

VIDEO, DUR, W, H = "assets/source-cut.mp4", 83.9, 1080, 1920
CREME, OURO, PRETO = "#ECCB99", "#BD9B68", "#202020"
FONTS = """
@font-face { font-family: 'Cakelan'; src: url('assets/fonts/cakelan-alt.woff2') format('woff2'); font-weight: 600; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-500.woff2') format('woff2'); font-weight: 500; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""

def comp(cid, css, body, js):
    return f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
"""

# ---------- Título fixo ----------
titulo = comp("titulo", f"""
    .wrap {{ position: absolute; left: 80px; right: 180px; top: 1290px; display: flex; flex-direction: column; align-items: center; gap: 8px; }}
    .p1 {{ background: {CREME}; color: {PRETO}; font-family: 'Cakelan'; font-weight: 600; font-size: 44px; line-height: 1.05;
           padding: 10px 26px 12px; border-radius: 14px; text-align: center; }}
    .p2 {{ background: {PRETO}; color: {CREME}; font-family: 'Lufga'; font-weight: 700; font-size: 30px; padding: 6px 20px; border-radius: 12px; }}
""", """    <div class="wrap">
      <div id="t1" class="p1">Você consegue comprar casa na Espanha?</div>
      <div id="t2" class="p2">Os 5 números que você precisa</div>
    </div>""",
"""    tl.fromTo("#t1", { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.1);
    tl.fromTo("#t2", { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.35);""")

# ---------- Números grandes em cima da cabeça (um item por vez; só números falados) ----------
# (n, linha1, entra1, linha2, entra2, [linha2 nova, entra]) — âncora + ~0,4 s no vídeo cortado
ITENS = [
    (1, "Preço × 0,2", 4.0, "= entrada de 20%", 6.8, None),
    (2, "+ 10% de gastos", 17.4, "imposto · cartório · registro", 19.9, None),
    (3, "160.000 € · 3% · 30 anos", 43.7, "parcela ≈ 675 €/mês", 46.0, ("renda ≥ 1.950 €/mês", 51.3)),
    (4, "Salário líquido × 0,35", 58.4, "= parcela máxima", 61.0, None),
    (5, "Salário líquido × 2", 65.2, "= reserva de emergência", 67.4, None),
]
body, js = [], []
for k, (n, l1, t1, l2, t2, l3) in enumerate(ITENS):
    fim = ITENS[k + 1][2] - 0.05 if k + 1 < len(ITENS) else DUR - 0.05
    body.append(f'''    <div id="it{n}" class="it">
      <div class="nb">Número {n}</div>
      <div id="it{n}a" class="l1">{html.escape(l1)}</div>
      <div class="l2wrap"><div id="it{n}b" class="l2">{html.escape(l2)}</div>{f'<div id="it{n}c" class="l2">{html.escape(l3[0])}</div>' if l3 else ''}</div>
    </div>''')
    js.append(f'    tl.set("#it{n}", {{ visibility: "visible" }}, {t1 - 0.01}); tl.fromTo("#it{n}", {{ opacity: 0, y: -10 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {t1});')
    js.append(f'    tl.fromTo("#it{n}b", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, {t2});')
    if l3:
        js.append(f'    tl.to("#it{n}b", {{ opacity: 0, duration: 0.15 }}, {l3[1] - 0.15}); tl.fromTo("#it{n}c", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, {l3[1]});')
    js.append(f'    tl.to("#it{n}", {{ opacity: 0, duration: 0.15 }}, {fim - 0.15}); tl.set("#it{n}", {{ visibility: "hidden" }}, {fim});')
painel = comp("painel", f"""
    .it {{ position: absolute; left: 60px; right: 60px; top: 226px; display: flex; flex-direction: column; align-items: center;
           gap: 6px; text-align: center; visibility: hidden; background: rgba(32,32,32,.62); border-radius: 18px; padding: 14px 18px 16px; }}
    .nb {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; background: {OURO}; font-size: 30px; padding: 2px 16px; border-radius: 10px; }}
    .l1 {{ font-family: 'Lufga'; font-weight: 700; color: #fff; font-size: 64px; line-height: 1.05;
           text-shadow: 0 2px 6px rgba(0,0,0,.75), 0 0 18px rgba(0,0,0,.45); }}
    .l2wrap {{ position: relative; height: 60px; width: 100%; }}
    .l2 {{ position: absolute; left: 0; right: 0; font-family: 'Lufga'; font-weight: 700; color: {CREME}; font-size: 46px;
           text-shadow: 0 2px 6px rgba(0,0,0,.85), 0 0 16px rgba(0,0,0,.5); }}
""", "\n".join(body), "\n".join(js))

# ---------- Legenda curta com palavra-chave dourada ----------
d = json.load(open("assets/transcript-whisper.json"))
Wd = [[w["word"].strip(), w["start"], w["end"]] for s in d["segments"] for w in s["words"]]
# junta tokens de número que o Whisper separou («0» «,2.» → «0,2.»; «10» «%» → «10%»)
M = []
for t, s, e in Wd:
    if M and (t.startswith(",") and M[-1][0].isdigit() or t == "%"):
        M[-1][0] += t; M[-1][2] = e
    else:
        M.append([t, s, e])
for i in range(len(M) - 1):
    if M[i][0] == "Se" and M[i + 1][0] == "acaso":   # «Cada caso é diferente»
        M[i][0], M[i + 1][0] = "Cada", "caso"
groups, cur = [], []
for i, w in enumerate(M):
    cur.append(w)
    gap = M[i + 1][1] - w[2] if i + 1 < len(M) else 9
    if len(cur) == 3 or re.search(r"[.,?!]$", w[0]) or gap >= 0.3 or i + 1 == len(M):
        groups.append(cur); cur = []
key = re.compile(r"\d|^(entrada|gastos|imposto|parcela|renda|salário|reserva|emergência|banco|bancos|bolso)\b", re.I)
body, js = [], []
for g, ws in enumerate(groups):
    st = max(0.1, ws[0][1]); en = min(groups[g + 1][0][1] if g + 1 < len(groups) else DUR - 0.05, ws[-1][2] + 0.35)
    en = max(en, st + 0.3)
    spans = " ".join(
        f'<span class="{"k" if key.search(t) else "w"}">{html.escape(re.sub(r"[.,;:!?]+$", "", t).upper())}</span>' for t, s, e in ws)
    body.append(f'    <div id="cg{g}" class="cg">{spans}</div>')
    js.append(f'    tl.set("#cg{g}", {{ visibility: "visible", opacity: 1 }}, {st:.3f}); tl.set("#cg{g}", {{ opacity: 0, visibility: "hidden" }}, {en:.3f});')
legenda = comp("legenda", f"""
    .cg {{ position: absolute; left: 80px; right: 180px; top: 1435px; text-align: center; line-height: 1.2; opacity: 0; visibility: hidden;
           font-family: 'Lufga'; font-weight: 700; font-size: 46px; letter-spacing: .01em; color: #fff;
           text-shadow: 0 2px 4px rgba(0,0,0,.85), 0 0 12px rgba(0,0,0,.5); }}
    .k {{ background: {OURO}; color: {PRETO}; padding: 0 10px; border-radius: 8px; text-shadow: none; }}
""", "\n".join(body), "\n".join(js))

os.makedirs("compositions", exist_ok=True)
for name, src in [("titulo", titulo), ("painel", painel), ("legenda", legenda)]:
    open(f"compositions/{name}.html", "w").write(src)
hosts = "\n".join(
    f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="0" data-duration="{DUR}" '
    f'data-track-index="{i + 2}" data-track-kind="{"captions" if n == "legenda" else "graphics"}" data-width="{W}" data-height="{H}" style="z-index:{i + 3}"></div>'
    for i, n in enumerate(["titulo", "painel", "legenda"]))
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
{hosts}
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("legenda:", len(groups), "frases | ex.:", " / ".join(" ".join(t for t, s, e in g) for g in groups[:6]))
