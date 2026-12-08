"""«Se você vai comprar casa em 2027» — lista EVITE / FAÇA ISSO sobre take do interior (estilo da referência),
com a identidade da marca. Fundo: o take de 8 s em ida e volta (16 s). Sem som (música pelo Instagram).
Zonas seguras (REGRAS-DE-EDICAO.md): topo ≥ 260 px, direita ≥ 150 px, base ≤ 1450 px.
python3 build.py → index.html + compositions/lista.html
"""
import html

VIDEO, DUR, W, H = "assets/source.mp4", 23.0, 1080, 1920
CREME, OURO, PRETO = "#ECCB99", "#BD9B68", "#202020"
FONTS = """
@font-face { font-family: 'Cakelan'; src: url('assets/fonts/cakelan-alt.woff2') format('woff2'); font-weight: 600; }
@font-face { font-family: 'Lufga'; src: url('assets/fonts/lufga-alt-700.woff2') format('woff2'); font-weight: 700; }
@font-face { font-family: 'Oswald'; src: url('assets/fonts/oswald-var.woff2') format('woff2'); font-weight: 200 700; }
"""
EVITE = ["Financiar carro ou moto", "Ser avalista de alguém", "Pedir empréstimo, jogos online ou conta no negativo",
         "Trazer dinheiro do Brasil sem comprovar a origem", "Trocar de emprego ou largar o contrato fixo", "Autônomo: declarar renda baixa ou prejuízo"]
FACA = ["Pague os cartões em dia", "Poupe o máximo possível para a entrada", "Tenha NIE e residência em dia",
        "Guarde nóminas e a declaração da Renta", "Autônomo: declare lucro real e estável", "Fale com uma broker que entende brasileiros 😉"]

def boxes(items, icon, pre):
    return "\n".join(f'        <div id="{pre}{k}" class="box"><span class="ic">{icon}</span><span>{html.escape(t)}</span></div>'
                     for k, t in enumerate(items))

# Entradas alternadas: evite 1, faça 1, evite 2, faça 2… (~0,85 s entre cada)
js = ['    tl.fromTo("#tt", { opacity: 0, y: -14 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, 0.2);',
      '    tl.fromTo("#h1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.8)" }, 1.0);',
      '    tl.fromTo("#h2", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(1.8)" }, 1.3);']
SHOTS = [0.2, 1.0, 1.3, 14.2]
t = 2.0
for k in range(max(len(EVITE), len(FACA))):
    for pre in ("e", "f"):
        if k >= len(EVITE if pre == "e" else FACA): continue
        js.append(f'    tl.fromTo("#{pre}{k}", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {t:.2f});')
        SHOTS.append(round(t, 2))
        t += 0.85

lista = f"""<template>
  <style>{FONTS}
    #root {{ position: absolute; inset: 0; }}
    .wrap {{ position: absolute; left: 82px; right: 150px; top: 270px; }}
    .tt {{ box-shadow: 0 6px 18px rgba(0,0,0,.18); background: rgba(255,255,255,.95); color: #111; font-family: 'Oswald'; font-weight: 700; font-size: 64px; line-height: 1.02;
           text-transform: uppercase; text-align: center; padding: 12px 18px 14px; border-radius: 18px; }}
    .cols {{ display: flex; gap: 14px; margin-top: 16px; }}
    .col {{ flex: 1; display: flex; flex-direction: column; gap: 8px; }}
    .hd {{ background: rgba(255,255,255,.95); color: #111; font-family: 'Oswald'; font-weight: 700; font-size: 56px; text-align: center;
           padding: 4px 10px 6px; border-radius: 14px; text-transform: uppercase; }}
    .box {{ background: rgba(255,255,255,.95); color: #111; font-family: 'Oswald'; font-weight: 700; font-size: 40px; line-height: 1.05;
            border-radius: 14px; padding: 10px 14px; display: flex; gap: 10px; align-items: center; min-height: 0; opacity: 0; }}
    .ic {{ font-size: 38px; flex: none; }}
    .rec {{ position: absolute; left: 82px; right: 150px; top: 520px; background: rgba(255,255,255,.95); color: #111; border-radius: 22px;
            padding: 30px 30px 34px; font-family: 'Oswald'; font-weight: 600; font-size: 52px; line-height: 1.15; text-align: center; opacity: 0; }}
    .rec .k {{ display: block; font-weight: 700; font-size: 58px; color: #987342; margin-bottom: 14px; text-transform: uppercase; }}
    .rec .sig {{ display: block; margin-top: 22px; font-size: 36px; color: #987342; font-weight: 500; }}
  </style>
  <div id="root" data-composition-id="lista" data-width="{W}" data-height="{H}">
    <div id="wrapL" class="wrap">
      <div id="tt" class="tt">Brasileiro, vai comprar<br>casa na Espanha<br>em 2027? 🇧🇷🏠</div>
      <div class="cols">
        <div class="col ev">
          <div id="h1" class="hd">EVITE 🚫</div>
{boxes(EVITE, "🚫", "e")}
        </div>
        <div class="col fa">
          <div id="h2" class="hd">FAÇA ISSO ✅</div>
{boxes(FACA, "✅", "f")}
        </div>
      </div>
    </div>
    <div id="rec" class="rec"><span class="k">💡 Minha recomendação</span>Economize o máximo que puder e comece a organizar suas finanças <b style="color:#987342;white-space:nowrap">desde já</b>.<br><br>Comprar uma casa é uma responsabilidade importante, e a organização começa desde o início.<span class="sig">— Driele, broker hipotecária</span></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
    tl.to("#wrapL", {{ opacity: 0, duration: 0.35, ease: "power2.in" }}, 13.8);
    tl.fromTo("#rec", {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)" }}, 14.2);
    window.__timelines["lista"] = tl;
  </script>
</template>
"""
open("compositions/lista.html", "w").write(lista)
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
      <video id="footage" class="clip" src="{VIDEO}" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline></video>
{chr(10).join(f'      <audio id="cam{i}" class="clip" src="assets/sfx/camera.mp3" data-start="{x}" data-duration="0.3" data-track-index="{5 + i % 2}" data-volume="0.7"></audio>' for i, x in enumerate(SHOTS))}
      <div id="lista" data-composition-id="lista" data-composition-src="compositions/lista.html" data-start="0" data-duration="{DUR}"
           data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("ok, última entrada em", round(t - 0.85, 2), "s")
