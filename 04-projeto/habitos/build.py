"""«Ajuda | O banco não vê | Atrapalha» — Reel de hábitos financeiros (Kit de Marca Driele Hipotecas).
Topo: três colunas fixas com linhas verticais. Cada hábito: voz IA pergunta → card (ícone + frase) no centro →
a Driele responde (gravação original) → o ícone voa para a coluna. Legendas das duas vozes abaixo do queixo.
Zonas seguras: texto entre y 260 e 1450, esquerda ≥ 80, direita ≥ 150.
python3 edl.py && python3 build.py → index.html
"""
import html, json, re

W, H = 1080, 1920
P = json.load(open("assets/edl.json"))
DUR = round(sum(p["dur"] for p in P), 3)
AREIA, LINHO, PEDRA, TINTA, CINZA, CARAMELO = "#F4EFE8", "#FBF8F3", "#D9CFC3", "#1E1B18", "#6B635B", "#8A5C3A"
FONTS = """
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-normal.woff2') format('woff2'); font-style: normal; }
@font-face { font-family: 'Instrument Serif'; src: url('assets/fonts/instrumentserif-400-italic.woff2') format('woff2'); font-style: italic; }
@font-face { font-family: 'Inter'; src: url('assets/fonts/inter-var.woff2') format('woff2'); font-weight: 100 900; }
"""
L, R = 80, 930                      # área segura horizontal
COLW = (R - L) / 3
COLS = ["Ajuda", "O banco não vê", "Atrapalha"]

# ícones em linha (viewBox 48)
ICON = {
 "wallet": '<rect x="7" y="13" width="34" height="24" rx="4"/><path d="M7 20h34"/><circle cx="33" cy="28" r="2"/>',
 "cash": '<rect x="5" y="13" width="38" height="22" rx="3"/><circle cx="24" cy="24" r="5"/><path d="M11 19v10M37 19v10"/>',
 "car": '<path d="M7 31h34v-7l-4-8H11l-4 8z"/><circle cx="14" cy="33" r="3"/><circle cx="34" cy="33" r="3"/><path d="M7 24h34"/>',
 "plane": '<path d="M6 23 42 8 34 40 24 29z"/><path d="M24 29 42 8"/>',
 "dice": '<rect x="10" y="10" width="28" height="28" rx="6"/><circle cx="18" cy="18" r="1.6"/><circle cx="24" cy="24" r="1.6"/><circle cx="30" cy="30" r="1.6"/>',
 "minus": '<circle cx="24" cy="24" r="15"/><path d="M16 24h16"/>',
 "card": '<rect x="6" y="12" width="36" height="24" rx="4"/><path d="M6 19h36M12 30h9"/>',
 "docs": '<rect x="14" y="7" width="24" height="30" rx="2"/><path d="M10 12v29h22M19 15h14M19 21h14M19 27h9"/>',
 "jar": '<path d="M14 17h20v19a5 5 0 0 1-5 5H19a5 5 0 0 1-5-5z"/><path d="M17 10h14v7H17z"/><circle cx="24" cy="29" r="4"/>',
 "bag": '<path d="M10 18h28l-2 22H12z"/><path d="M18 18v-4a6 6 0 0 1 12 0v4"/>',
 "clock": '<circle cx="24" cy="24" r="15"/><path d="M24 15v9l6 4"/>',
 "eyeoff": '<path d="M6 24s7-11 18-11 18 11 18 11-7 11-18 11S6 24 6 24z"/><circle cx="24" cy="24" r="5"/><path d="M10 38 38 10"/>',
}
def svg(name, size, color=LINHO, sw=2.9):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 48 48" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICON[name]}</svg>')

# hábito i (1..12): frase do card, ícone, coluna (0 ajuda, 1 não vê, 2 atrapalha), atraso do «voo» após o início da resposta
HAB = {
 1: ("Salário sempre na mesma conta", "wallet", 0, 0.9),
 2: ("Pagar o aluguel em dinheiro", "cash", 1, 2.4),
 3: ("Financiar um carro", "car", 2, 0.9),
 4: ("Mandar dinheiro à família", "plane", 2, 1.0),
 5: ("Apostas online", "dice", 2, 1.0),
 6: ("Conta no negativo", "minus", 2, 1.2),
 7: ("Usar cartão de crédito", "card", 0, 0.8),
 8: ("Vários empréstimos pequenos", "docs", 2, 0.9),
 9: ("Guardar dinheiro todo mês", "jar", 0, 0.8),
 10: ("Comprar tudo parcelado", "bag", 2, 1.0),
 11: ("Atrasar pagamentos", "clock", 2, 0.8),
 12: ("Renda extra sem declarar", "eyeoff", 1, 2.6),
}
qpiece = {p["i"]: p for p in P if p["kind"] == "q"}
apiece = []
for k, p in enumerate(P):
    if p["kind"] == "a":
        apiece.append(p)
# a resposta do hábito i é a peça «a» logo depois da pergunta i
ans = {}
for k, p in enumerate(P):
    if p["kind"] == "q" and 1 <= p["i"] <= 12:
        nxt = next(x for x in P[k + 1:] if x["kind"] == "a")
        ans[p["i"]] = nxt

SLOT, GAP, ROW0, ROWH = 72, 12, 330, 84
count = [0, 0, 0]
slots = {}
for i in range(1, 13):
    c = HAB[i][2]; n = count[c]; count[c] += 1
    row, col = divmod(n, 3)
    x0 = L + c * COLW + (COLW - (3 * SLOT + 2 * GAP)) / 2
    slots[i] = (x0 + col * (SLOT + GAP), ROW0 + row * ROWH)

CARD_Y = 600          # topo do card central
CARD_H = 112
CX = (L + R) / 2

# ---------- legendas (transcrição das duas vozes juntas) ----------
d = json.load(open("assets/transcript-voices.json"))
FIXES = json.load(open("assets/caption-fixes.json"))    # correções do Whisper (o que foi realmente dito)
def speaker(t):
    for p in P:
        if p["out"] - 0.05 <= t < p["out"] + p["dur"]:
            return "ia" if p["kind"] == "q" else "ela"
    return "ela"
words = []
for s in d["segments"]:
    for w in s["words"]:
        t = w["word"].strip()
        if not t:
            continue
        words.append([t, w["start"], w["end"], w is s["words"][-1], speaker((w["start"] + w["end"]) / 2)])
for old, new in FIXES:
    for k in range(len(words) - len(old) + 1):
        if [w[0] for w in words[k:k + len(old)]] == old:
            for j, n in enumerate(new):
                words[k + j][0] = n
words = [w for w in words if w[0]]
KEY = re.compile(r"^(ajuda|atrapalha|depende|aten[çc][ãa]o|200|150|mil|poupan[çc]a|d[íi]vidas|extrato|coluna)", re.I)
groups, cur = [], []
ela = [w for w in words if w[4] == "ela"]
for k, w in enumerate(ela):
    cur.append(w)
    nxt = ela[k + 1] if k + 1 < len(ela) else None
    brk = (nxt is None or w[3] or re.search(r"[.,?!:]$", w[0]) or (nxt[1] - w[2]) > 0.35 or len(cur) >= 3)
    if brk:
        groups.append(cur); cur = []
QTXT = json.load(open("assets/questions.json"))
QTXT[0] = "Hábitos do dia a dia: ajudam, o banco não vê, ou atrapalham a sua hipoteca?"
caps_html, caps_js = [], []
for gi, g in enumerate(groups):
    a = g[0][1]
    b = max(g[-1][2], a + 0.4)
    later = [x[0][1] for x in groups[gi + 1:]]
    nxt = later[0] if later else DUR
    b = min(b + 0.25, nxt - 0.02)
    # não invadir a pergunta seguinte
    for p in P:
        if p["kind"] == "q" and a < p["out"] < b:
            b = p["out"] - 0.02
    spans = []
    for w in g:
        t = html.escape(w[0].rstrip(","))
        cls = ' class="k"' if KEY.match(w[0]) else ""
        spans.append(f"<span{cls}>{t}</span>")
    cid = f"c{gi}"
    caps_html.append(f'<div class="cap ela" id="{cid}">{" ".join(spans)}</div>')
    caps_js.append(f'tl.set("#{cid}", {{ opacity: 1 }}, {a:.2f}); tl.set("#{cid}", {{ opacity: 0 }}, {b:.2f});')
for p in P:
    if p["kind"] != "q":
        continue
    i = p["i"]; cid = f"qa{i}"
    caps_html.append(f'<div class="qcap" id="{cid}"><span>{html.escape(QTXT[i])}</span></div>')
    caps_js.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {p["voice_at"]:.2f}); '
                   f'tl.set("#{cid}", {{ opacity: 0 }}, {p["out"] + p["dur"] - 0.02:.2f});')

# ---------- cabeçalho, linhas, slots ----------
head = []
for c, name in enumerate(COLS):
    x = L + c * COLW
    head.append(f'<div class="colh" id="h{c}" style="left:{x:.1f}px;width:{COLW:.1f}px">{html.escape(name)}'
                '</div>')
lines = "".join(f'<div class="vline" id="vl{c}" style="left:{L + c * COLW:.1f}px"></div>' for c in (1, 2))

TILE_X, TILE_Y, TILE = 96, 840, 124        # quadrado grande à esquerda do rosto (como na referência)
icons, cards, js, sfx = [], [], [], []
for i in range(1, 13):
    phrase, ic, c, fly = HAB[i]
    q, a = qpiece[i], ans[i]
    t_in = q["out"] + 0.05
    t_fly = a["out"] + fly
    sx, sy = slots[i]
    icons.append(f'<div class="slot" id="s{i}" style="left:{sx:.1f}px;top:{sy}px">{svg(ic, 44)}</div>')
    dx = TILE_X + TILE / 2 - (sx + SLOT / 2); dy = TILE_Y + TILE / 2 - (sy + SLOT / 2); sc = TILE / SLOT
    js.append(f'tl.fromTo("#s{i}", {{ opacity: 0, scale: {sc * 0.7:.2f}, x: {dx:.1f}, y: {dy:.1f} }}, '
              f'{{ opacity: 1, scale: {sc:.2f}, duration: 0.35, ease: "back.out(1.6)" }}, {t_in:.2f});')
    js.append(f'tl.to("#s{i}", {{ scale: 1, x: 0, y: 0, duration: 0.7, ease: "power3.inOut" }}, {t_fly:.2f});')
    sfx.append(("pop", round(t_in, 3)))
    sfx.append(("whoosh", round(t_fly, 3)))
json.dump(sfx, open("assets/sfx-times.json", "w"))

# abertura: cabeçalhos entram enquanto a voz IA diz «ajudam, o banco não vê, ou atrapalham»
q0 = qpiece[0]
OPEN = json.load(open("assets/open-times.json"))      # instantes das três palavras na pergunta 0
for c in range(3):
    js.insert(0, f'tl.fromTo("#h{c}", {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.45, ease: "power2.out" }}, {OPEN[c]:.2f});')
js.insert(0, 'tl.fromTo(".vline", { scaleY: 0 }, { scaleY: 1, duration: 0.8, ease: "power2.out", stagger: 0.15 }, 0.2);')

# fechamento / CTA
cta_t = P[-1]["out"] + 0.6
cta = (f'<div class="card cta" id="cta"><div class="kt">Comenta <span class="acc">EXTRATO</span><br>e diz em qual coluna cai o seu mês</div></div>')
js.append(f'tl.fromTo("#cta", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: "power2.out" }}, {cta_t:.2f});')

css = f"""
{FONTS}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {AREIA}; }}
#root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: {AREIA}; }}
#footage {{ position: absolute; inset: 0; width: {W}px; height: {H}px; object-fit: cover; }}
.colh {{ position: absolute; top: 262px; text-align: center; font-family: 'Instrument Serif'; font-size: 42px; white-space: nowrap;
        line-height: 1; color: {TINTA}; }}
.vline {{ position: absolute; top: 262px; width: 0; height: 520px; border-left: 3px dashed {CARAMELO}; transform-origin: top; }}
.slot {{ position: absolute; width: {SLOT}px; height: {SLOT}px; border-radius: 16px; background: {CARAMELO};
         display: flex; align-items: center; justify-content: center; opacity: 0; }}
.card {{ position: absolute; top: 600px; left: {L}px; width: {R - L}px; height: 112px; display: flex;
         align-items: center; justify-content: center; opacity: 0; }}
.kt {{ font-family: 'Instrument Serif'; font-size: 48px; line-height: 1.04; color: {TINTA}; background: {LINHO};
       padding: 8px 22px 12px; border-radius: 14px; text-align: center; max-width: 820px; }}
.acc {{ color: {CARAMELO}; }}
.cap {{ position: absolute; top: 1330px; left: {L}px; width: {R - L}px; text-align: center; opacity: 0;
        font-family: 'Inter'; font-weight: 700; font-size: 52px; line-height: 1.15; color: {LINHO};
        -webkit-text-stroke: 7px {TINTA}; paint-order: stroke fill; }}
.cap span.k {{ font-weight: 800; color: {PEDRA}; }}
.qcap {{ position: absolute; top: 1300px; left: {L}px; width: {R - L}px; text-align: center; opacity: 0;
         font-family: 'Instrument Serif'; font-size: 62px; line-height: 1.25; }}
.qcap span {{ background: {LINHO}; color: {TINTA}; padding: 2px 18px 8px; border-radius: 14px;
              -webkit-box-decoration-break: clone; box-decoration-break: clone; }}
"""

body = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width={W}, height={H}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>{css}</style></head>
<body>
<div id="root" data-composition-id="main" data-width="{W}" data-height="{H}" data-start="0" data-duration="{DUR}">
  <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
  <audio id="mix" src="assets/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="1"></audio>
  <div id="top" class="clip" data-start="0" data-duration="{DUR}" data-track-index="2" style="position:absolute;inset:0">
    {lines}
    {''.join(head)}
    {''.join(icons)}
    {cta}
    {''.join(caps_html)}
  </div>
</div>
<script>
  window.__timelines = window.__timelines || {{}};
  const tl = gsap.timeline({{ paused: true }});
  {chr(10).join('  ' + j for j in js)}
  {chr(10).join('  ' + j for j in caps_js)}
  tl.set({{}}, {{}}, {DUR});
  window.__timelines["main"] = tl;
</script>
</body></html>
"""
open("index.html", "w").write(body)
print("duração", DUR, "| grupos de legenda", len(groups))
