"""Legenda (CC) nova, revisada, na identidade da marca. Roda depois do build.py.
Frases de até 4 palavras; a palavra falada fica dourada. Faixa: y ~1090–1200 (entre queixo e textos).
Tempos copiados do Whisper large-v3; só o texto foi corrigido."""
import json, html, re
DUR = 63.86
d = json.load(open("assets/transcript-whisper.json"))
W = [[w["word"].strip(), w["start"], w["end"]] for s in d["segments"] for w in s["words"]]
FIX = {"Avalico,": "Aval ICO,", "Avalico.": "Aval ICO."}
W = [[FIX.get(t, t), s, e] for t, s, e in W]
# «uma pessoa.» em 49,4 s é eco do Whisper (não foi dito): remover
W = [w for i, w in enumerate(W) if not (49.2 < w[1] < 49.5 and w[0] in ("uma", "pessoa."))]
groups, cur = [], []
for i, w in enumerate(W):
    cur.append(w)
    gap = W[i + 1][1] - w[2] if i + 1 < len(W) else 9
    if len(cur) == 4 or re.search(r"[.,?!]$", w[0]) or gap >= 0.25 or i + 1 == len(W):
        groups.append(cur); cur = []
body, js = [], []
for g, ws in enumerate(groups):
    st = max(0.1, ws[0][1]); en = min(groups[g + 1][0][1] if g + 1 < len(groups) else DUR - 0.05, ws[-1][2] + 0.4)
    en = max(en, st + 0.3)
    spans = " ".join(f'<span id="cw{g}_{k}" class="w">{html.escape(t)}</span>' for k, (t, s, e) in enumerate(ws))
    body.append(f'    <div id="cg{g}" class="cg">{spans}</div>')
    js.append(f'    tl.set("#cg{g}", {{ visibility: "visible", opacity: 1 }}, {st:.3f});')
    for k, (t, s, e) in enumerate(ws):
        js.append(f'    tl.set("#cw{g}_{k}", {{ color: "#ECCB99" }}, {max(st, s):.3f});')
        nxt = ws[k + 1][1] if k + 1 < len(ws) else en
        js.append(f'    tl.set("#cw{g}_{k}", {{ color: "#FFFFFF" }}, {max(max(st, s) + 0.05, min(nxt, en)):.3f});')
    js.append(f'    tl.set("#cg{g}", {{ opacity: 0, visibility: "hidden" }}, {en:.3f});')
open("compositions/legenda.html", "w").write(f"""<template>
  <style>
    @font-face {{ font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }}
    #root {{ position: absolute; inset: 0; }}
    .cg {{ position: absolute; left: 80px; right: 80px; top: 1290px; text-align: center; font-family: 'Lufga'; font-weight: 700;
           font-size: 48px; color: #fff; text-shadow: 0 2px 4px rgba(0,0,0,.85), 0 0 14px rgba(0,0,0,.55);
           opacity: 0; visibility: hidden; }}
    .w {{ color: #fff; }}
  </style>
  <div id="root" data-composition-id="legenda" data-width="1080" data-height="1920">
{chr(10).join(body)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    window.__timelines["legenda"] = tl;
  </script>
</template>
""")
idx = open("index.html").read()
host = ('      <div id="legenda" data-composition-id="legenda" data-composition-src="compositions/legenda.html" data-start="0" '
        f'data-duration="{DUR}" data-track-index="4" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:4"></div>\n')
if 'id="legenda"' not in idx:
    idx = idx.replace("    </div>\n    <script>", host + "    </div>\n    <script>", 1)
open("index.html", "w").write(idx)
print(len(groups), "frases |", " / ".join(" ".join(t for t, s, e in g) for g in groups[:8]), "…")
