"""«Brasil x Espanha: juros» — edição dinâmica inspirada na referência (ciudad 3D + cartões de dados),
com a identidade da marca. Cartões entram ancorados na fala (~0,4 s depois da palavra).

Zonas livres (o enquadramento muda entre as gravações):
  - trechos da gravação antiga: parede acima da cabeça → TOP (y 225–585)
  - tomadas novas (26,1–39,9 s e 50,8–73,7 s): rosto mais alto → PEITO (y 1095–1405)
Legenda: uma palavra por vez numa pílula clara, y ~1430. Tudo entre x 70 e 900 (fora dos botões).
python3 build.py → index.html + compositions/*.html
"""
import html, json, os, re

VIDEO, DUR, W, H = "assets/source.mp4", 157.6, 1080, 1920
CREME, OURO, BRONZE, ROSA, PRETO, PAPEL = "#ECCB99", "#BD9B68", "#987342", "#F9E0E0", "#202020", "#FFFBF5"
FONTS = """
@font-face { font-family: 'Cakelan'; src: url('assets/fonts/cakelan-alt.woff2') format('woff2'); font-weight: 600; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-500.woff2') format('woff2'); font-weight: 500; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
"""
TOP, PEITO = 225, 1095
CSS = FONTS + f"""
#root {{ position: absolute; inset: 0; }}
.zone {{ position: absolute; left: 70px; right: 180px; display: flex; flex-direction: column; align-items: center; gap: 12px; }}
.card {{ width: 100%; background: {PAPEL}; border-radius: 20px; overflow: hidden; box-shadow: 0 12px 34px rgba(0,0,0,.28); }}
.hd {{ font-family: 'Lufga'; font-weight: 700; font-size: 36px; letter-spacing: .06em; text-transform: uppercase; color: #fff;
       padding: 10px 22px; text-align: center; }}
.br {{ background: {BRONZE}; }} .es {{ background: {OURO}; }} .nt {{ background: {PRETO}; color: {CREME}; }}
.bd {{ padding: 14px 24px 18px; display: flex; flex-direction: column; gap: 8px; }}
.row {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; font-size: 50px; line-height: 1.1; display: flex; align-items: baseline; gap: 14px; }}
.big {{ font-family: 'Lufga'; font-weight: 700; color: {PRETO}; font-size: 76px; line-height: 1; text-align: center; }}
.small {{ font-family: 'Lufga'; font-weight: 500; color: #5a4a36; font-size: 32px; text-align: center; }}
.pill {{ font-family: 'Lufga'; font-weight: 700; font-size: 32px; padding: 8px 22px; border-radius: 40px; letter-spacing: .04em; }}
.p-dark {{ background: {PRETO}; color: {CREME}; }} .p-rosa {{ background: {ROSA}; color: {PRETO}; }} .p-ouro {{ background: {OURO}; color: {PRETO}; }}
.title {{ font-family: 'Cakelan'; font-weight: 600; font-size: 66px; line-height: 1.02; color: #fff; text-align: center; text-transform: uppercase;
          background: rgba(32,32,32,.82); padding: 14px 26px 16px; border-radius: 18px; }}
.title .g {{ color: {CREME}; }}
.cols {{ display: flex; gap: 14px; width: 100%; }}
.col {{ flex: 1; }}
.chk {{ color: {BRONZE}; }}
[data-hidden-start] {{ opacity: 0; }}
.coins {{ display: flex; flex-direction: column-reverse; align-items: center; gap: 0; height: 120px; justify-content: flex-start; }}
.coin {{ width: 110px; height: 22px; border-radius: 50%; background: linear-gradient({CREME}, {OURO}); border: 2px solid {BRONZE}; margin-top: -6px; }}
"""

def scene(sid, dur, body, js):
    return f"""<template>
  <style>{CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    <div id="{sid}-out">
{body}
    </div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const POP = (s, t) => tl.fromTo(s, {{ opacity: 0, scale: 0.86, y: 14 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.32, ease: "back.out(1.7)" }}, t);
    const IN = (s, t) => tl.fromTo(s, {{ opacity: 0, x: -24 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "power2.out" }}, t);
    const FADE = (s, t) => tl.fromTo(s, {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, t);
    const OUT = (s, t) => tl.to(s, {{ opacity: 0, duration: 0.15 }}, t);
    const COUNT = (sel, to, t, fmt) => {{ const o = {{ v: 0 }}; const el = document.querySelector(sel);
      tl.fromTo(o, {{ v: 0 }}, {{ v: to, duration: 0.9, ease: "power2.out", onUpdate: () => {{ el.textContent = fmt(o.v); }} }}, t); }};
    const BRL = (v) => "R$ " + Math.round(v).toLocaleString("pt-BR");
    const EUR = (v) => Math.round(v).toLocaleString("pt-BR") + " €";
{js}
    tl.to("#{sid}-out", {{ opacity: 0, duration: 0.18, ease: "power2.in" }}, {dur - 0.2:.2f});
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def at(y): return f'class="zone" style="top:{y}px"'

S = []  # (id, início, fim, corpo, js, sons[(t_local, nome)])

# 1 Gancho (gravação antiga → topo)
S.append(("hook", 0.2, 13.5, f"""      <div {at(TOP)}>
        <div id="h-p" data-hidden-start class="pill p-dark">🇧🇷 BRASIL × ESPANHA 🇪🇸</div>
        <div id="h-t1" data-hidden-start class="title">Financiar uma casa:<br><span class="g">Brasil ou Espanha?</span></div>
        <div id="h-t2" class="title" style="position:absolute;top:62px;left:0;right:0;opacity:0">A diferença está<br><span class="g">nos juros</span></div>
        <div id="h-f" data-hidden-start class="pill p-rosa" style="margin-top:8px">ASSISTA ATÉ O FINAL 👀</div>
      </div>""",
 'POP("#h-p", 0); POP("#h-t1", 0.4); OUT("#h-t1", 7.85); POP("#h-t2", 8.0); FADE("#h-f", 11.8);', [(0.4, "whoosh-short")]))

# 2 Simulação (antiga → topo)  100 mil reais 16,3 · 100 mil euros 18,2 · 30 anos 21,2
S.append(("sim", 13.7, 26.0, f"""      <div {at(TOP)}>
        <div id="s-c" data-hidden-start class="card"><div class="hd nt">Simulação</div><div class="bd">
          <div id="s-1" data-hidden-start class="row">🇧🇷 <span>R$ 100.000</span></div>
          <div id="s-2" data-hidden-start class="row">🇪🇸 <span>100.000 €</span></div>
          <div id="s-3" data-hidden-start class="row">📅 <span>30 anos</span></div></div></div>
      </div>""",
 'POP("#s-c", 0); IN("#s-1", 3.0); IN("#s-2", 4.9); IN("#s-3", 7.9);', [(0, "whoosh-short")]))

# 3 Juros Brasil (tomada nova → peito)  10% 33,2 · 12% 35,6 · TR 38,8
S.append(("jbr", 26.6, 39.9, f"""      <div {at(PEITO)}>
        <div id="jb-c" data-hidden-start class="card"><div class="hd br">🇧🇷 Juros no Brasil</div><div class="bd">
          <div id="jb-1" class="big" style="font-size:66px;opacity:0">10% a 12% ao ano</div>
          <div id="jb-2" data-hidden-start class="small" style="font-size:38px;font-weight:700;color:{BRONZE}">+ TR</div></div></div>
      </div>""",
 'POP("#jb-c", 0); FADE("#jb-1", 7.0); FADE("#jb-2", 12.6);', [(0, "whoosh-short")]))

# 4 Juros Espanha (antiga → topo)  3,05 44,0 · INE 49,1
S.append(("jes", 40.4, 49.6, f"""      <div {at(TOP)}>
        <div id="je-c" data-hidden-start class="card"><div class="hd es">🇪🇸 Juros na Espanha</div><div class="bd">
          <div id="je-1" class="big" style="opacity:0">≈ 3,05% ao ano</div>
          <div id="je-2" data-hidden-start class="small">fonte: INE · dados mais recentes</div></div></div>
      </div>""",
 'POP("#je-c", 0); POP("#je-1", 4.0); FADE("#je-2", 9.0);', [(0, "whoosh-short")]))

# 5 Parcelas (tomada nova → peito)  brasileiro 51,7 · 1.030 60,1 · Espanha 61,4 · 424 69,7
S.append(("parc", 51.4, 73.7, f"""      <div {at(PEITO)}>
        <div class="cols">
          <div id="pb" data-hidden-start class="col card"><div class="hd br">🇧🇷 12% a.a.</div><div class="bd">
            <div id="pb-v" class="big" style="font-size:58px">R$ 0</div><div class="small">por mês</div></div></div>
          <div id="pe" data-hidden-start class="col card"><div class="hd es">🇪🇸 3,05% a.a.</div><div class="bd">
            <div id="pe-v" class="big" style="font-size:58px">0 €</div><div class="small">por mês</div></div></div>
        </div>
        <div id="pc" data-hidden-start class="pill p-dark">100 mil · 30 anos · Price</div>
      </div>""",
 'POP("#pb", 0.3); COUNT("#pb-v", 1030, 9.1, BRL); POP("#pe", 10.4); COUNT("#pe-v", 424, 18.7, EUR); FADE("#pc", 19.8);',
 [(0, "whoosh-short"), (9.1, "pop"), (18.7, "pop")]))

# 6 Salário mínimo (antiga → topo)  1.621 83,3 · 1.221 86,4 · 14 88,3
S.append(("sal", 78.3, 89.5, f"""      <div {at(TOP)}>
        <div id="sm-c" data-hidden-start class="card"><div class="hd nt">Salário mínimo 2026</div><div class="bd">
          <div id="sm-1" data-hidden-start class="row">🇧🇷 <span>R$ 1.621</span></div>
          <div id="sm-2" data-hidden-start class="row">🇪🇸 <span>1.221 €</span> <span id="sm-3" data-hidden-start style="font-size:32px;color:{BRONZE}">× 14 pagas</span></div></div></div>
      </div>""",
 'POP("#sm-c", 0); IN("#sm-1", 5.4); IN("#sm-2", 8.5); FADE("#sm-3", 10.2);', [(0, "whoosh-short")]))

# 7 Atenção (antiga → topo)  atenção 89,8 · renda líquida 95,7
S.append(("aten", 89.6, 98.4, f"""      <div {at(TOP)}>
        <div id="a-1" data-hidden-start class="pill p-rosa" style="font-size:38px">⚠️ São apenas referências</div>
        <div id="a-2" data-hidden-start class="title" style="font-size:58px">Avalie pela<br><span class="g">renda líquida</span></div>
      </div>""",
 'POP("#a-1", 0.2); POP("#a-2", 6.5);', []))

# 8 Entrada (antiga → topo)  80% 104,9 · 20% 107,2 · impostos 109,5
S.append(("ent", 98.6, 110.25, f"""      <div {at(TOP)}>
        <div id="e-c" data-hidden-start class="card"><div class="hd nt">Não é só pedir ao banco</div><div class="bd">
          <div id="e-1" data-hidden-start class="row">🏦 <span>Banco financia até 80%</span></div>
          <div id="e-2" data-hidden-start class="row" style="justify-content:space-between">💰 <span style="flex:1">20% de entrada</span>
            <span class="coins">{''.join(f'<span id="e-k{i}" class="coin"></span>' for i in range(5))}</span></div>
          <div id="e-3" data-hidden-start class="row" style="font-size:36px">➕ <span>impostos e despesas</span></div></div></div>
      </div>""",
 'POP("#e-c", 0); IN("#e-1", 6.7); IN("#e-2", 9.0);' +
 "".join(f' tl.fromTo("#e-k{i}", {{ opacity: 0, y: -40 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "bounce.out" }}, {9.2 + i * 0.12:.2f});' for i in range(5)) +
 ' IN("#e-3", 10.6);', [(0, "whoosh-short")]))

# 9 O que o banco avalia (antiga → topo)  trabalho 112,9 · antiguidade 113,3 · histórico 115,3 · endividamento 117,1
S.append(("aval", 110.3, 119.5, f"""      <div {at(TOP)}>
        <div id="v-c" data-hidden-start class="card"><div class="hd nt">O banco avalia</div><div class="bd">
          <div id="v-1" data-hidden-start class="row" style="font-size:38px"><span class="chk">✓</span> Seu trabalho</div>
          <div id="v-2" data-hidden-start class="row" style="font-size:38px"><span class="chk">✓</span> Antiguidade profissional</div>
          <div id="v-3" data-hidden-start class="row" style="font-size:38px"><span class="chk">✓</span> Histórico financeiro</div>
          <div id="v-4" data-hidden-start class="row" style="font-size:38px"><span class="chk">✓</span> Nível de endividamento</div></div></div>
      </div>""",
 'POP("#v-c", 0); IN("#v-1", 3.0); IN("#v-2", 3.4); IN("#v-3", 5.4); IN("#v-4", 7.2);', []))

# 10 Brasileiro residente (antiga → topo)  brasileiro 118,5 · hipoteca 123,3
S.append(("res", 119.6, 125.6, f"""      <div {at(TOP)}>
        <div id="r-1" data-hidden-start class="title" style="font-size:58px">Brasileiro morando<br>legalmente na <span class="g">Espanha?</span></div>
        <div id="r-2" data-hidden-start class="pill p-ouro" style="font-size:36px">✓ Pode pedir hipoteca</div>
      </div>""",
 'POP("#r-1", 0.2); POP("#r-2", 4.0);', []))

# 11 Critérios (antiga → topo)  banco 125,3
S.append(("crit", 125.7, 128.5, f"""      <div {at(TOP)}>
        <div id="c-1" data-hidden-start class="title" style="font-size:58px">🏦 Cada banco tem<br><span class="g">seus critérios</span></div>
      </div>""",
 'POP("#c-1", 0.2);', []))

# 12 Seu serviço (antiga → topo)  broker 131,8 · analiso 138,2 · instituições 141,2 · documentação 144,9 · negociações 146,3
S.append(("serv", 128.6, 147.6, f"""      <div {at(TOP)}>
        <div id="sv-b" data-hidden-start class="pill p-ouro" style="font-size:34px">DRIELE · BROKER HIPOTECÁRIA</div>
        <div id="sv-c" class="card" style="opacity:0"><div class="bd">
          <div id="sv-1" data-hidden-start class="row" style="font-size:36px">📊 Analiso sua situação</div>
          <div id="sv-2" data-hidden-start class="row" style="font-size:36px">🏦 Encontro os bancos certos</div>
          <div id="sv-3" data-hidden-start class="row" style="font-size:36px">📄 Preparo a documentação</div>
          <div id="sv-4" data-hidden-start class="row" style="font-size:36px">🤝 Acompanho a negociação</div></div></div>
      </div>""",
 'POP("#sv-b", 3.6); FADE("#sv-c", 9.5); IN("#sv-1", 9.6); IN("#sv-2", 12.6); IN("#sv-3", 16.3); IN("#sv-4", 17.7);',
 [(3.6, "whoosh-short")]))

# 13 Chamada (antiga → topo)  casa 153,7 — parada até o fim
S.append(("cta", 147.8, DUR, f"""      <div {at(TOP)}>
        <div id="ct-1" data-hidden-start class="title" style="font-size:54px">Mora na Espanha e quer<br><span class="g">sair do aluguel?</span></div>
        <div id="ct-2" data-hidden-start class="pill p-ouro" style="font-size:50px;padding:12px 34px">COMENTA “CASA” 🏠</div>
      </div>""",
 'POP("#ct-1", 0.3); POP("#ct-2", 6.3);', [(6.3, "pop")]))

os.makedirs("compositions", exist_ok=True)
hosts, sfx = [], []
for sid, st, en, body, js, sons in S:
    dur = round(min(en, DUR) - st, 2)
    open(f"compositions/{sid}.html", "w").write(scene(sid, dur, body, "    " + js))
    hosts.append(f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{st}" '
                 f'data-duration="{dur}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>')
    sfx += [(round(st + t, 2), n) for t, n in sons]
VOL = {"whoosh-short": 0.18, "pop": 0.3}
audio = [f'      <audio id="sfx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{t}" data-duration="0.55" data-track-index="5" data-volume="{VOL[n]}"></audio>'
         for i, (t, n) in enumerate(sfx)]

# Legenda: uma palavra por vez numa pílula clara
d = json.load(open("assets/transcript-whisper.json"))
Wd = [[w["word"].strip(), w["start"], w["end"]] for s in d["segments"] for w in s["words"]]
M = []
for t, s, e in Wd:
    if M and (t in ("%", "$") or t.startswith(",") and M[-1][0][-1:].isdigit() or (t.startswith(".") and M[-1][0][-1:].isdigit())
              or (M[-1][0] in ("R", "R$") and t[:1].isdigit()) or (M[-1][0].endswith("$") and t[:1].isdigit())):
        M[-1][0] += ("" if t.startswith((",", ".", "%", "$")) or M[-1][0].endswith("$") else " ") + t; M[-1][2] = e
    else:
        M.append([t, s, e])
FIX = {"Driely,": "Driele,", "ajuda": "ajudo", "Analise": "analiso", "Identifique": "identifico", "Prepare": "preparo", "acompanhe": "acompanho"}
M = [[FIX.get(t, t), s, e] for t, s, e in M]
# «o salário mínimo é de R$ 1.221» na Espanha → euros
for i, (t, s, e) in enumerate(M):
    if "1.221" in t: M[i][0] = "1.221 €"
items, sets = [], []
for i, (t, s, e) in enumerate(M):
    s = max(0.1, s); nxt = M[i + 1][1] if i + 1 < len(M) else DUR
    end = max(min(max(nxt, s + 0.12), max(e, s + 0.25) + 0.3, DUR - 0.05), s + 0.12)
    txt = re.sub(r"[.,;:!?]+$", "", t)
    items.append(f'    <div id="w{i}" class="w"><span>{html.escape(txt)}</span></div>')
    sets.append(f'    tl.set("#w{i}", {{ visibility: "visible", opacity: 1 }}, {s:.3f}); tl.set("#w{i}", {{ opacity: 0, visibility: "hidden" }}, {end:.3f});')
open("compositions/legenda.html", "w").write(f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .w {{ position: absolute; left: 70px; right: 180px; top: 1428px; text-align: center; opacity: 0; visibility: hidden; }}
    .w span {{ display: inline-block; font-family: 'Lufga'; font-weight: 700; font-size: 40px; color: {PRETO}; background: rgba(255,251,245,.94);
               padding: 6px 22px; border-radius: 30px; box-shadow: 0 4px 14px rgba(0,0,0,.25); }}
  </style>
  <div id="root" data-composition-id="legenda" data-width="{W}" data-height="{H}">
{chr(10).join(items)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(sets)}
    window.__timelines["legenda"] = tl;
  </script>
</template>
""")

# Câmera: aproximação rápida (0,35 s) alternando 100%/105% em cada mudança de assunto; parado no resto.
cuts = [13.6, 26.2, 40.07, 50.77, 73.77, 77.97, 98.57, 118.5, 128.57, 147.67]
zoom_js = []
for k, t in enumerate(cuts):
    zoom_js.append(f'tl.to("#cam", {{ scale: {1.05 if k % 2 == 0 else 1.0}, duration: 0.35, ease: "power2.out" }}, {t});')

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
      #cam {{ position: absolute; inset: 0; transform-origin: 50% 45%; }}
      #footage {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
      <div id="cam">
        <video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0"
               playsinline data-has-audio="true" data-volume="0.75"></video>
      </div>
{chr(10).join(hosts)}
      <div id="legenda" data-composition-id="legenda" data-composition-src="compositions/legenda.html" data-start="0"
           data-duration="{DUR}" data-track-index="4" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:4"></div>
{chr(10).join(audio)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.set("#cam", {{ scale: 1.0 }}, 0);
      {(chr(10) + '      ').join(zoom_js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print("cenas:", len(S), "| sons:", len(sfx), "| palavras:", len(M))
print(" ".join(t for t, s, e in M[:40]))
