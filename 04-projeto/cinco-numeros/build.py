"""«Os 5 números» — edição minimalista no estilo do modelo (@thehomebuyercoach),
com a identidade da marca (Cakelan/Lufga → Cormorant Garamond/Urbanist; paleta dourada).

Elementos: título fixo no topo (pílula creme + pílula preta), painel com a lista que se
monta enquanto ela fala, e legenda de 2–3 palavras com a palavra-chave numa caixinha dourada.
python3 build.py  → index.html + compositions/*.html
"""
import html, json, os, re

VIDEO, DUR, W, H = "assets/source.mp4", 85.2, 1080, 1920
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
    .wrap {{ position: absolute; left: 60px; right: 60px; top: 230px; display: flex; flex-direction: column; align-items: center; gap: 12px; }}
    .p1 {{ background: {CREME}; color: {PRETO}; font-family: 'Cakelan'; font-weight: 600; font-size: 54px; line-height: 1.05;
           padding: 10px 26px 12px; border-radius: 14px; text-align: center; }}
    .p2 {{ background: {PRETO}; color: {CREME}; font-family: 'Lufga'; font-weight: 700; font-size: 34px; padding: 8px 22px; border-radius: 12px; }}
""", """    <div class="wrap">
      <div id="t1" class="p1">Você consegue comprar casa na Espanha?</div>
      <div id="t2" class="p2">Os 5 números que você precisa</div>
    </div>""",
"""    tl.fromTo("#t1", { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.1);
    tl.fromTo("#t2", { opacity: 0, y: -12 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, 0.35);""")

# ---------- Painel com a lista (âncora + ~0,4 s; só números falados) ----------
# (id, texto, entra) — linhas com "+" acrescentam ao final da linha anterior
L = [
    ("l1a", "1. Preço × 0,2", 3.9),            # «multiplique por 0,2»
    ("l1b", "= entrada (20%)", 6.9),           # «entrada de 20%»
    ("l2", "2. + 10% gastos da compra", 17.6), # «sume mais 10%»
    ("l3a", "3. 160.000 € · 3% · 30 anos", 44.4),  # «160 mil… a 3% em 30 anos»
    ("l3b", "→ parcela ≈ 675 €/mês", 46.6),   # «675 euros ao mês»
    ("l3c", "→ renda ≥ 1.950 €/mês", 51.9),   # «pelo menos 1950 por mês»
    ("l4", "4. Salário líquido × 0,35", 59.2), # «multiplique… por 0,35»
    ("l5", "5. Salário líquido × 2", 66.2),    # «multiplique… por 2»
]
rows = "\n".join(
    f'      <div id="{i}" class="{"sub" if i[-1] in "bc" else "row"}">{html.escape(t)}</div>' for i, t, _ in L)
painel = comp("painel", f"""
    .panel {{ position: absolute; left: 590px; right: 40px; top: 1215px; padding: 14px 20px; border-radius: 16px;
              background: rgba(32,32,32,.62); border: 2px solid {OURO}; display: flex; flex-direction: column; gap: 3px; }}
    .row {{ font-family: 'Lufga'; font-weight: 700; color: {CREME}; font-size: 29px; white-space: nowrap; }}
    .sub {{ font-family: 'Lufga'; font-weight: 500; color: #fff; font-size: 28px; padding-left: 28px; }}
""", f"""    <div id="pn" class="panel">
{rows}
    </div>""",
    '    tl.fromTo("#pn", { opacity: 0 }, { opacity: 1, duration: 0.3 }, 3.6);\n' +
    "\n".join(f'    tl.fromTo("#{i}", {{ opacity: 0, x: -14 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power2.out" }}, {t});' for i, t, _ in [(a, c, b) for a, b, c in L]))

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
M = [[t.replace("salários", "").strip() or t, s, e] for t, s, e in M]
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
    .cg {{ position: absolute; left: 40px; width: 530px; top: 1300px; text-align: left; line-height: 1.25; opacity: 0; visibility: hidden;
           font-family: 'Lufga'; font-weight: 700; font-size: 50px; letter-spacing: .01em; color: #fff;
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
