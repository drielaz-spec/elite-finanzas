"""Montagem «Hábitos: ajuda / o banco não vê / atrapalha».
Cada hábito = pergunta da voz IA (sobre um trecho em que a Driele está calada, ouvindo) + resposta original dela.
Só se removem as tomadas repetidas (fica a versão completa de cada resposta)."""
import json
Q = json.load(open("assets/questions.json"))
# (tipo, ...): ("q", idx, janela_início_no_bruto, duração_da_janela) | ("a", início, fim)
EDL = [
 ("q", 0, 123.38, None), ("q", 1, 96.60, None), ("a", 4.42, 8.35),
 ("q", 2, None, 12.62), ("a", 12.62, 19.20),
 ("q", 3, None, 25.82), ("a", 25.82, 31.05),
 ("q", 4, 35.20, None), ("a", 42.32, 48.20),
 ("q", 5, 80.70, None), ("a", 72.05, 80.85),
 ("q", 6, 82.75, None), ("a", 91.58, 96.05),
 ("q", 7, None, 102.75), ("a", 102.75, 108.05),
 ("q", 8, None, 113.33), ("a", 113.33, 123.70),
 ("q", 9, 142.40, None), ("a", 134.00, 138.90),
 ("q", 10, 8.06, None), ("a", 146.28, 150.70),
 ("q", 11, None, 153.60), ("a", 153.60, 158.95),
 ("q", 12, None, 164.70), ("a", 164.70, 169.95),
 ("q", 13, None, 172.80), ("a", 172.80, 187.40),
 ("a", 189.45, 194.60),
]
LEAD, TAIL = 0.10, 0.30          # respiro antes/depois da pergunta
QDUR = json.load(open("assets/qdur.json"))
pieces, t = [], 0.0
for e in EDL:
    if e[0] == "q":
        _, i, ws, we = e
        L = round(round((LEAD + QDUR[i] + TAIL) * 30) / 30, 4)
        s = ws if ws is not None else round(we - L, 3)
        pieces.append({"kind": "q", "i": i, "src": s, "dur": L, "out": round(t, 3), "voice_at": round(t + LEAD, 3)})
    else:
        _, a, b = e
        L = round(round((b - a) * 30) / 30, 4)
        pieces.append({"kind": "a", "src": a, "dur": L, "out": round(t, 3)})
    t += L
json.dump(pieces, open("assets/edl.json", "w"), indent=1)
print("duração total", round(t, 2))
