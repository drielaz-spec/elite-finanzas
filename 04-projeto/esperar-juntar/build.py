"""«Esperar juntar tudo pode te deixar no aluguel» — Reel editorial em tela dividida (Kit de Marca Driele Hipotecas).
- 0–3,9 s: rosto dela em filme antigo P&B, gancho abaixo do queixo, voz com efeito de microfone de podcast (só aqui), som ambiente discreto.
- Depois: em cima (1/3) imagens de apoio desenhadas em linha, fundo Areia; embaixo (2/3) a Driele (vídeo original).
- Legendas Inter, grupos de 3 palavras, numa caixa Linho abaixo do queixo.
Sem cortes. Única troca: a frase «seria 65 mil euros financiados» (34,40–37,47 s do bruto) foi substituída pela regravação dela «Seriam 160 mil euros financiados» (01-bruto/esperar-juntar/fix/fix.mp4); tudo depois anda +1,0 s.
Zonas seguras: conteúdo entre y 260 e 1450, esquerda ≥ 80, direita ≥ 150.
python3 build.py → index.html + compositions/*.html
"""
import html, json, re

W, H, DUR = 1080, 1920, 62.2
SPLIT = 640                    # 1/3 de cima
VSTART = 3.88                  # fim do gancho (filme P&B) → tela dividida
AREIA, LINHO, PEDRA, TINTA, CINZA, CARAMELO = "#F4EFE8", "#FBF8F3", "#D9CFC3", "#1E1B18", "#6B635B", "#8A5C3A"
FONTS = """
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-normal.woff2') format('woff2'); font-style: normal; }
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-italic.woff2') format('woff2'); font-style: italic; }
@font-face { font-family: 'Inter'; src: url('assets/fonts/inter-var.woff2') format('woff2'); font-weight: 100 900; }
"""

# ---------- mapa bruto → saída ----------
SEGS = [(0.0, 62.3, 0.0)]   # sem cortes: tempo do bruto = tempo final
def out(t):
    for a, b, o in SEGS:
        if a - 0.05 <= t < b - 0.01:
            return o + (t - a)
    return None

# ---------- legendas (a partir do vídeo dela) ----------
d = json.load(open("assets/transcript-whisper.json"))
words = []
for s in d["segments"]:
    for w in s["words"]:
        t = w["word"].strip()
        o = out(w["start"])
        if o is None or o < VSTART - 0.05:
            continue
        if words and t in ("%",):
            words[-1][0] += t; words[-1][3] = w is s["words"][-1]; continue
        words.append([t, o, out(w["end"]) or o + 0.3, w is s["words"][-1]])
# «200 mil euros» → «200.000 €» (leitura mais limpa, mesma informação)
txt = " ".join(w[0] for w in words)
merged = []
i = 0
while i < len(words):
    t = words[i][0]
    if re.fullmatch(r"\d+", t) and i + 2 < len(words) and words[i + 1][0] == "mil" and words[i + 2][0].rstrip(",.") == "euros":
        tail = words[i + 2][0][len("euros"):]
        merged.append([f"{t}.000 €{tail}", words[i][1], words[i + 2][2], words[i + 2][3]]); i += 3; continue
    merged.append(words[i]); i += 1
words = merged
FIX = {"Da": "da", "Que": "que", "E": "e"}
for k, w in enumerate(words):
    if k and w[0] in FIX and not re.search(r"[.?!]$", words[k - 1][0]):
        w[0] = FIX[w[0]]
KEY = re.compile(r"^(65\.000|160\.000|80%|40\.000|impostos|€|200\.000)")
groups, cur = [], []
for k, w in enumerate(words):
    cur.append(w)
    gap = words[k + 1][1] - w[2] if k + 1 < len(words) else 9
    last_next = k + 1 < len(words) and words[k + 1][3] and len(cur) == 3 and not re.search(r"[.,?!]$", w[0])
    if (len(cur) == 3 and not last_next) or len(cur) == 4 or w[3] or re.search(r"[.,?!]$", w[0]) or gap > 0.35 or k + 1 == len(words):
        groups.append(cur); cur = []
cap_html, cap_js = [], []
for g, ws in enumerate(groups):
    st = ws[0][1]
    en = groups[g + 1][0][1] if g + 1 < len(groups) else DUR - 0.05
    en = min(en, ws[-1][2] + 0.6)
    spans = " ".join(f'<span class="{"k" if KEY.match(t) else ""}">{html.escape(t)}</span>' for t, *_ in ws)
    cap_html.append(f'    <div id="g{g}" class="cap"><span class="pill">{spans}</span></div>')
    cap_js.append(f'    tl.set("#g{g}", {{ opacity: 1 }}, {st:.3f}); tl.set("#g{g}", {{ opacity: 0 }}, {en:.3f});')

# ---------- ilustrações em linha (Tinta, traço fino) ----------
ST = f'fill="none" stroke="{TINTA}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
KEY_SVG = f'''<svg viewBox="0 0 200 90" width="200" height="90"><circle cx="40" cy="45" r="26" {ST.replace(TINTA, AREIA)}/>
<circle cx="40" cy="45" r="8" {ST.replace(TINTA, AREIA)}/><path d="M66 45H186M150 45v18M170 45v14" {ST.replace(TINTA, AREIA)}/></svg>'''
RECIBO = f'''<svg viewBox="0 0 200 260" width="170" height="221"><path d="M20 10h160v230l-20-12-20 12-20-12-20 12-20-12-20 12-20-12-20 12z" {ST}/>
<path d="M45 50h110M45 80h80M45 110h95M45 140h60" {ST}/><path d="M45 190h50" {ST}/><path d="M120 182h35v20h-35z" {ST}/></svg>'''
CASA = f'''<svg viewBox="0 0 220 200" width="190" height="173"><path d="M20 95L110 20l90 75" {ST}/><path d="M40 80v105h140V80" {ST}/>
<path d="M92 185v-55h36v55" {ST}/><path d="M60 105h22v22H60zM138 105h22v22h-22z" {ST}/><path d="M150 45V22h18v38" {ST}/></svg>'''

def label(t): return f'<div class="lab">{t}</div>'

# Cenas da parte de cima: (id, entra, sai, html, [animações extra (seletor, tempo)])
KEY_INK = KEY_SVG.replace(AREIA, TINTA)
SCENES = [
    ("s0", 3.90, 9.78, f'''<div class="center">{KEY_INK}{label("O que quase ninguém diz")}
        <div class="big">Esperar juntar tudo pode te deixar no aluguel <span class="hl">para sempre</span></div></div>''', []),
    ("s1", 9.78, 16.78, f'''<div class="row">{RECIBO}<div class="col">{label("Recibo de aluguel")}
        <div class="big" id="s1a">Só compra casa quem tem o dinheiro todo?</div>
        <div class="mid" id="s1b"><span class="hl">13 anos</span> no aluguel esperando juntar</div></div></div>''', [("#s1b", 13.40)]),
    ("s2", 16.78, 20.14, f'''<div class="center">{label("Pagos em aluguel")}
        <div class="num"><span class="hl">65.000 €</span></div><div class="mid soft">em cerca de 13 anos</div></div>''', []),
    ("s3", 20.14, 28.98, f'''<div class="row">{CASA}<div class="col">{label("Financiamento")}
        <div class="big">Normalmente, o banco financia até <span class="hl">80%</span></div>
        <div class="mid" id="s3b">Você precisa da parte que falta: entrada e gastos</div></div></div>''', [("#s3b", 25.62)]),
    ("s4", 28.98, 39.98, f'''<div class="ex">{label("Exemplo")}
        <div class="big">Imóvel de 200.000 €</div>
        <div class="bar" id="s4bar"><div class="fin" id="s4fin"><span>80%</span></div><div class="ent" id="s4ent" data-layout-allow-occlusion><span data-layout-allow-occlusion>20%</span></div></div>
        <div class="legend"><div id="s4l1"><b>Financiamento</b> 160.000 €</div><div id="s4l2" class="r"><b class="hl">Entrada 40.000 €</b></div></div>
        <div class="note" id="s4n">Impostos e despesas da compra à parte</div></div>''', [("#s4l1", 34.45), ("#s4l2", 38.52), ("#s4n", 38.52)]),
    ("s5", 39.98, 48.32, f'''<div class="center">{label("Além da entrada")}
        <div class="big">Reserve para <span class="hl">impostos e despesas</span></div>
        <div class="mid soft" id="s5b">Variam conforme a região e se o imóvel é novo ou usado</div></div>''', [("#s5b", 44.08)]),
    ("s6", 48.32, 52.30, f'''<div class="center">{label("O que era verdade")}
        <div class="quote" id="s6b">«Não gastar o que você não tem.»</div></div>''', [("#s6b", 50.28)]),
    ("s7", 52.30, 58.42, f'''<div class="center list">{label("Para quem serve")}
        <div class="li"><span class="dot ok"></span>Renda estável e contas em dia</div>
        <div class="li" id="s7b"><span class="dot no"></span>Não serve com dívida atrasada</div></div>''', [("#s7b", 55.70)]),
    ("s8", 58.42, DUR, f'''<div class="center">
        <div class="brand">Driele Hipotecas</div><div class="lab c">Bróker hipotecária independente</div>
        <div class="cta">Quer saber quanto pode financiar?<br>Envie <span class="hl">CASA</span> no privado.</div></div>''', []),
]
sc_html, sc_js = [], []
for sid, a, b, body, extra in SCENES:
    sc_html.append(f'    <div id="{sid}" class="scene">{body}</div>')
    sc_js.append(f'    tl.fromTo("#{sid}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.7, ease: "power2.out" }}, {a + 0.05:.2f});')
    if b < DUR:
        sc_js.append(f'    tl.to("#{sid}", {{ opacity: 0, duration: 0.4, ease: "power1.in" }}, {b - 0.4:.2f});')
    for sel, t in extra:
        sc_js.append(f'    tl.fromTo("{sel}", {{ opacity: 0, y: 8 }}, {{ opacity: 1, y: 0, duration: 0.6, ease: "power2.out" }}, {t:.2f});')
# barra 80/20 cresce quando ela fala «o 80%»
sc_js.append('    tl.fromTo("#s4fin", { width: "0%" }, { width: "80%", duration: 1.0, ease: "power2.inOut" }, 31.90);')
sc_js.append('    tl.fromTo("#s4ent", { width: "0%" }, { width: "20%", duration: 0.6, ease: "power2.out" }, 38.52);')

top = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .scene {{ position: absolute; left: 80px; right: 150px; top: 262px; height: 360px; opacity: 0; color: {TINTA};
              display: flex; align-items: center; justify-content: center; }}
    .row {{ display: flex; align-items: center; gap: 34px; width: 100%; }}
    .col {{ flex: 1; }}
    .center {{ text-align: center; width: 100%; }}
    .lab {{ font-family: 'Inter'; font-weight: 500; font-size: 22px; letter-spacing: .16em; text-transform: uppercase; color: {CINZA}; margin-bottom: 12px; }}
    .lab.c {{ margin-top: 8px; }}
    .big {{ font-family: 'Instrument Serif'; font-size: 58px; line-height: 1.02; letter-spacing: -0.02em; }}
    .mid {{ font-family: 'Inter'; font-weight: 500; font-size: 32px; line-height: 1.25; margin-top: 14px; }}
    .soft {{ color: {CINZA}; }}
    .num {{ font-family: 'Instrument Serif'; font-style: italic; font-size: 150px; line-height: 1; letter-spacing: -0.02em; }}
    .hl {{ color: {CARAMELO}; }}
    .ex {{ width: 100%; }}
    .ex .big {{ font-size: 54px; }}
    .bar {{ display: flex; height: 58px; margin-top: 20px; border-radius: 10px; overflow: hidden; background: {LINHO}; }}
    .fin {{ overflow: hidden; background: {PEDRA}; display: flex; align-items: center; padding-left: 16px; }}
    .ent {{ overflow: hidden; background: {CARAMELO}; display: flex; align-items: center; justify-content: center; color: {LINHO}; }}
    .bar span {{ font-family: 'Inter'; font-weight: 600; font-size: 26px; white-space: nowrap; }}
    .legend {{ display: flex; justify-content: space-between; margin-top: 12px; font-family: 'Inter'; font-size: 28px; }}
    .legend b {{ font-weight: 600; }}
    .note {{ font-family: 'Inter'; font-size: 24px; color: {CINZA}; margin-top: 12px; }}
    .quote {{ font-family: 'Instrument Serif'; font-style: italic; font-size: 72px; line-height: 1.05; letter-spacing: -0.02em; }}
    .list .li {{ font-family: 'Inter'; font-weight: 500; font-size: 36px; margin-top: 14px; display: flex; align-items: center; justify-content: center; gap: 16px; }}
    .dot {{ width: 16px; height: 16px; border-radius: 50%; flex: none; }}
    .dot.ok {{ background: {TINTA}; }}
    .dot.no {{ background: none; border: 3px solid {TINTA}; width: 18px; height: 18px; }}
    .brand {{ font-family: 'Instrument Serif'; font-size: 84px; line-height: 1; letter-spacing: -0.025em; }}
    .cta {{ font-family: 'Inter'; font-weight: 500; font-size: 32px; line-height: 1.3; margin-top: 22px; }}
  </style>
  <div id="root" data-composition-id="top" data-width="{W}" data-height="{H}">
{chr(10).join(sc_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sc_js)}
    window.__timelines["top"] = tl;
  </script>
</template>
"""
caps = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .cap {{ position: absolute; left: 80px; right: 150px; top: 1318px; display: flex; justify-content: center; opacity: 0; }}
    .pill {{ background: rgba(251,248,243,.94); color: {TINTA}; border-radius: 14px; padding: 8px 18px 10px;
             font-family: 'Inter'; font-weight: 600; font-size: 44px; line-height: 1.2; letter-spacing: -0.01em; text-align: center; }}
    .k {{ background: {PEDRA}; border-radius: 8px; padding: 0 6px; }}
  </style>
  <div id="root" data-composition-id="caps" data-width="{W}" data-height="{H}">
{chr(10).join(cap_html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
    window.__timelines["caps"] = tl;
  </script>
</template>
"""
open("compositions/top.html", "w").write(top)
open("compositions/caps.html", "w").write(caps)

open("index.html", "w").write(f"""<!doctype html>
<html lang="pt">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>{FONTS}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {AREIA}; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: {AREIA}; }}
      #frame {{ position: absolute; left: 0; top: {SPLIT}px; width: {W}px; height: {H - SPLIT}px; overflow: hidden; }}
      #footage {{ position: absolute; left: 0; top: -500px; width: {W}px; height: {H}px; object-fit: cover; }}
      #rule {{ position: absolute; left: 80px; right: 150px; top: {SPLIT - 1}px; height: 1px; background: {PEDRA}; }}
      #intro {{ position: absolute; inset: 0; }}
      #film {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #hook {{ position: absolute; left: 80px; right: 150px; top: 1190px; font-family: 'Instrument Serif'; font-size: 76px; line-height: 1.04;
               letter-spacing: -0.02em; color: #fff; text-align: center; }}
      #hook .hl {{ font-style: italic; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="frame">
        <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
      </div>
      <div id="rule"></div>
      <audio id="mix" class="clip" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1" data-volume="1"></audio>
      <div id="top" data-composition-id="top" data-composition-src="compositions/top.html" data-start="0" data-duration="{DUR}"
           data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
      <div id="caps" data-composition-id="caps" data-composition-src="compositions/caps.html" data-start="0" data-duration="{DUR}"
           data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
      <div id="intro" style="z-index:6">
        <video id="film" class="clip" src="assets/film.mp4" data-start="0" data-duration="4.6" data-track-index="5" muted playsinline></video>
        <div id="hook">Esperar juntar tudo pode te deixar no aluguel <span class="hl">para sempre.</span></div>
      </div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#hook", {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: 0.9, ease: "power2.out" }}, 0.30);
      tl.to("#hook", {{ opacity: 0, duration: 0.3 }}, 3.70);
      tl.to("#intro", {{ opacity: 0, duration: 0.3, ease: "sine.inOut" }}, 3.88);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print("grupos de legenda:", len(groups))
print(" | ".join(" ".join(t for t, *_ in g) for g in groups[:60]))
