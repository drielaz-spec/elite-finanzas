// ESCENA «JURADO»: una sola toma continua por una sala: botón LANZAR, el chat que a todo dice sí, el jurado
// de clientas, la jueza y el veredicto. La cámara viaja con la voz: t.json trae un guion de ejemplo con el segundo
// de cada palabra (ini = inicio de cada frase, pal = palabras). Cambia t.json por los tiempos de tu voz.
import * as THREE from "three";
import { Batch, boxGeo, V, lam } from "../../motor/build";
import { ctex, rep } from "../../motor/paint";
import { TONE, CHAR } from "../../motor/shade";
import { LIGHTS, LOOK } from "../../motor/lights";
import { NOINK } from "../../motor/ink";
import { Actor, Fx, Pool } from "../../motor/cast";
import { Pen, bodyFront, fxContact, Outfit, Expr, FrontOpts } from "../../motor/toon";
import T from "./t.json";

export const FPS = 30;
export const TOTAL = Math.round(T.T * FPS);
const INI = T.ini as number[];
const llano = (s: string) => s.normalize("NFD").replace(/[^a-zA-Z0-9]/g, "").toLowerCase();
/** segundo en que la voz dice la palabra w (o su comienzo) en la frase i */
const en = (i: number, w: string) => {
  const hit = (T.pal[i] as [string, number][]).find(([p]) => llano(p).startsWith(llano(w)));
  return INI[i] + (hit ? hit[1] : 0);
};
type V3 = [number, number, number];

// ---------------- cámara: toma continua, viaja en la palabra y nunca queda quieta ----------------
const ss = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * t * (t * (t * 6 - 15) + 10); };
type Key = { t: number; pos: V3; look: V3; fov: number; cInf: number; v: number };
const K = (t: number, look: V3, d: number, dx = 0, dy = 0.25, v = 0.6, cInf = 5): Key => ({ t, look, pos: [look[0] + dx, look[1] + dy, look[2] + d], fov: 36, cInf, v });
const KEYS: Key[] = [
  K(0, [0, 1.75, -0.4], 7.4, -0.3, 0.2, 0),
  K(1.25, [0, 1.65, -0.4], 8.3, 0.5, 0.35, 0.8),
  K(en(0, "cuatro"), [0, 1.5, -1.2], 7.9, -0.5, 0.5),
  K(INI[1], [10.2, 1.65, -0.3], 8.2, 0.7, 0.3, 0.8),
  K(en(1, "inteligencia"), [10.4, 1.9, -0.7], 7.2, -0.6, 0.15),
  K(en(1, "dice"), [10.3, 1.85, -0.5], 7.6, 0.5, 0.4),
  K(en(1, "todo"), [10.55, 2.3, -0.7], 6.6, -0.3, 0.1, 0.4),
  K(INI[2], [22, 1.55, -0.8], 11.2, -1.0, 1.0, 0.8),
  K(en(2, "sient"), [22, 1.35, -0.6], 10.0, 0.8, 0.7),
  K(INI[3], [20.35, 1.45, -0.1], 5.6, 0.6, 0.25),
  K(en(3, "todo"), [20.4, 1.35, 0], 4.9, -0.4, 0.2, 0.4),
  K(INI[4], [22.05, 1.65, -0.1], 5.5, -0.5, 0.25),
  K(en(4, "hueco") - 0.3, [22.15, 1.5, 0], 4.7, 0.45, 0.15, 0.5),
  K(INI[5], [23.75, 1.7, -0.5], 6.2, 0.5, 0.25),
  K(en(5, "compara") - 0.15, [23.9, 1.9, -0.9], 5.6, -0.6, 0.2, 0.5),
  K(INI[6], [22, 2.45, -2.2], 8.2, 0.7, 0.2, 0.7),
  K(en(6, "veredicto") - 0.3, [22, 2.5, -2.0], 7.4, -0.5, 0.25, 0.5),
  K(INI[7], [22, 2.6, -1.9], 6.8, 0.35, 0.15, 0.4),
  K(INI[8], [34, 1.75, -0.6], 7.4, -0.7, 0.35, 0.8),
  K(en(8, "manana") - 0.15, [33.98, 1.95, -0.7], 6.4, 0.6, 0.25, 0.5),
  K(INI[9], [46, 1.75, -0.4], 7.0, 0.55, 0.3, 0.8),
  K(en(9, "cuando"), [46, 1.65, -0.4], 8.0, -0.6, 0.5, 0.6),
];
const lerp3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const pose = (k: Key, t: number) => { // deriva: empuje lento + giro lateral
  const u = Math.min(4, Math.max(0, t - k.t)), s = Math.round(k.t * 7) % 2 ? 1 : -1;
  const pos: V3 = [k.look[0] + (k.pos[0] - k.look[0]) * (1 - 0.03 * u) + s * 0.11 * u, k.look[1] + (k.pos[1] - k.look[1]), k.look[2] + (k.pos[2] - k.look[2]) * (1 - 0.028 * u)];
  return { pos, look: k.look, fov: k.fov, cInf: k.cInf };
};
export const camAt = (f: number) => {
  const t = f / FPS; let i = 0;
  for (let n = 1; n < KEYS.length; n++) if (t >= KEYS[n].t - KEYS[n].v * 0.45) i = n;
  const k = KEYS[i], c = pose(k, t);
  if (i) {
    const a = k.t - k.v * 0.45, u = (t - a) / k.v;
    if (u < 1) {
      const p = pose(KEYS[i - 1], a), s = ss(u), lejos = Math.abs(k.look[0] - p.look[0]) > 5 ? Math.sin(Math.PI * s) * 3 : 0;
      const pos = lerp3(p.pos, c.pos, s); pos[2] += lejos;
      return { pos, look: lerp3(p.look, c.look, s), fov: c.fov, cInf: c.cInf };
    }
  }
  return c;
};

// ---------------- texturas ----------------
const wood = () => ctex("j_madera", 512, 512, (g, r) => {
  const cols = ["#a8683c", "#995a32", "#b47446", "#a06038"];
  for (let i = 0; i < 8; i++) { g.fillStyle = cols[i % 4]; g.fillRect(i * 64, 0, 64, 512);
    for (let k = 0; k < 20; k++) { g.strokeStyle = `rgba(${r() < 0.5 ? "60,30,15" : "205,135,80"},0.3)`; g.lineWidth = 1 + r() * 2; const x = i * 64 + 4 + r() * 56; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 7, 170, x - 7, 340, x + 3, 512); g.stroke(); }
    g.fillStyle = "rgba(35,18,10,0.8)"; g.fillRect(i * 64, 0, 3, 512); g.fillRect(i * 64, (i * 197) % 512, 64, 3); }
});
const wall = (key: string, a: string, b: string) => ctex("j_pared" + key, 512, 512, (g, r) => {
  for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(i * 64, 0, 64, 512); g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(i * 64 + 30, 0, 3, 512); }
  for (let i = 0; i < 700; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},0.05)`; g.fillRect(r() * 512, r() * 512, 3 + r() * 8, 2 + r() * 4); }
});
type L = { s: string; y: number; px: number; c: string; f?: string };
const letrero = (key: string, w: number, h: number, bg: string, borde: string, ls: L[], extra?: (g: CanvasRenderingContext2D) => void) =>
  ctex("j_" + key, w, h, (g) => {
    g.fillStyle = borde; g.fillRect(0, 0, w, h); g.fillStyle = bg; g.fillRect(16, 16, w - 32, h - 32);
    g.textAlign = "center"; g.textBaseline = "middle";
    for (const l of ls) { g.fillStyle = l.c; g.font = `${l.f ?? "900"} ${l.px}px "Arial Black", Arial, sans-serif`; g.fillText(l.s, w / 2, l.y); }
    extra?.(g);
  });
const hoja = (key: string, sello?: string) => letrero(key, 512, 640, "#fff8e8", "#3a2a30",
  [{ s: "MI CURSO", y: 90, px: 62, c: "#2a1c24" }], (g) => {
    g.fillStyle = "#d9a441"; g.fillRect(90, 140, 332, 12);
    for (let i = 0; i < 5; i++) { g.fillStyle = "#c9bda8"; g.fillRect(70, 200 + i * 72, 372 - (i % 3) * 60, 20); g.fillStyle = "#2f9a58"; g.fillRect(40, 198 + i * 72, 18, 24); }
    if (sello) { g.save(); g.translate(256, 470); g.rotate(-0.16); g.strokeStyle = "#1f8a4c"; g.lineWidth = 14; g.fillStyle = "rgba(255,248,232,0.92)"; g.fillRect(-215, -62, 430, 124); g.strokeRect(-215, -62, 430, 124);
      g.fillStyle = "#1f8a4c"; g.font = '900 66px "Arial Black", Arial'; g.fillText(sello, 0, 4); g.restore(); }
  });
const chat = (n: number) => letrero("chat" + n, 720, 800, "#fbf7ef", "#2c2530",
  [{ s: "TU IA", y: 70, px: 46, c: "#6b5f6e" }], (g) => {
    const burbuja = (x: number, y: number, w: number, h: number, bg: string, s: string, c: string, px: number) => {
      g.fillStyle = bg; g.beginPath(); g.roundRect(x, y, w, h, 34); g.fill(); g.fillStyle = c; g.font = `900 ${px}px "Arial Black", Arial`; g.textAlign = "center"; g.fillText(s, x + w / 2, y + h / 2 + 3);
    };
    g.fillStyle = "#e2d8c8"; g.fillRect(40, 112, 640, 5);
    burbuja(150, 145, 520, 96, "#e8743b", "¿Está bueno?", "#ffffff", 50);
    const sis = ["¡Sí!", "¡Buenísimo!", "¡Sí, a todo!", "¡Perfecto!"];
    for (let i = 0; i < n; i++) burbuja(50, 272 + i * 122, 330 + (i % 3) * 70, 100, "#e7e0d2", sis[i], "#241726", 50);
  });

// ---------------- personajes ----------------
const TU: Outfit = { jacket: "#e8743b", pants: "#3b3f52", boots: "#2c2420", hat: "melena", hair: "#4a2c1c", buttons: "#ffe0a8" };
const FAN: Outfit = { jacket: "#35a05e", pants: "#2f5a44", boots: "#f4f1ea", hat: "melena", hair: "#d9922e", dress: "#35a05e" };
const CARO: Outfit = { jacket: "#c8363a", pants: "#4a2430", boots: "#2c2420", hat: "hair", hair: "#2a1c22", buttons: "#f4d08a" };
const OTRA: Outfit = { jacket: "#3f6fc4", pants: "#2c3a62", boots: "#2c2420", hat: "melena", hair: "#8a3f22", skin: "#f5c9a0" };
const JUEZA: Outfit = { jacket: "#2e2a3a", pants: "#2e2a3a", boots: "#201c24", hat: "melena", hair: "#cfc8d2", dress: "#2e2a3a", buttons: "#e8c45a", skin: "#ecd0b6" };
type Who = { id: string; o: Outfit; x: number; y: number; z: number; seed: number; mode: FrontOpts["mode"]; expr: (t: number) => Expr; on?: (t: number) => boolean; wave?: (t: number) => number | undefined; look?: (t: number) => number };
const golpe = 0.42;
const s2 = en(2, "haga");
const CAST: Who[] = [
  // gancho
  { id: "tu0", o: TU, x: -0.62, y: 0, z: 0.5, seed: 3, mode: "stand", expr: (t) => (t < golpe ? "grin" : t < en(0, "cuatro") ? "shock" : "nervous"), look: () => 0.6 },
  { id: "f0", o: FAN, x: -1.65, y: 0, z: -2.1, seed: 5, mode: "stand", expr: () => "grin" },
  { id: "c0", o: CARO, x: -0.6, y: 0, z: -2.35, seed: 2, mode: "stand", expr: () => "stern" },
  { id: "o0", o: OTRA, x: 0.55, y: 0, z: -2.35, seed: 6, mode: "stand", expr: () => "smile" },
  { id: "j0", o: JUEZA, x: 1.65, y: 0, z: -2.1, seed: 4, mode: "stand", expr: () => "stern" },
  // chat
  { id: "tu1", o: TU, x: 9.68, y: 0, z: 0.55, seed: 3, mode: "stand", expr: (t) => (t < en(1, "dice") ? "neutral" : t < en(1, "todo") ? "smile_closed" : "nervous"), look: () => 0.8 },
  // jurado
  { id: "f2", o: FAN, x: 20.5, y: 0.38, z: 0, seed: 5, mode: "sit", expr: (t) => (t < INI[3] ? "smile" : "laugh"), on: (t) => t >= s2 && t < INI[6] - 0.2, wave: (t) => (t >= INI[3] ? Math.round(Math.sin(t * 7)) : undefined) },
  { id: "c2", o: CARO, x: 22, y: 0.38, z: 0, seed: 2, mode: "sit", expr: (t) => (t < en(4, "hueco") ? "stern" : "pained"), on: (t) => t >= s2 + 0.22 && t < INI[6] - 0.2, look: (t) => (t >= INI[4] ? 0.7 : 0) },
  { id: "o2", o: OTRA, x: 23.5, y: 0.38, z: 0, seed: 6, mode: "sit", expr: (t) => (t < INI[5] ? "neutral" : "smile"), on: (t) => t >= s2 + 0.44 && t < INI[6] - 0.2, wave: (t) => (t >= INI[5] ? 0 : undefined) },
  { id: "j2", o: JUEZA, x: 22, y: 0.95, z: -2.25, seed: 4, mode: "stand", expr: (t) => (t < INI[7] ? "stern" : "smile_closed"), on: (t) => t >= s2 + 0.66 },
  // arreglo
  { id: "tu3", o: TU, x: 33.45, y: 0, z: 0.35, seed: 3, mode: "stand", expr: (t) => (t < en(8, "manana") ? "neutral" : "smile_closed"), look: () => 0.8 },
  // cierre
  { id: "tu4", o: TU, x: 46, y: 0, z: 0.4, seed: 3, mode: "stand", expr: (t) => (t < en(9, "cuando") ? "grin" : "relief"), wave: (t) => Math.round(Math.sin(t * 6)) },
];
const tier = (d: number): [number, number, number] => (d < 5.2 ? [1800, 3000, 3.0] : d < 8.5 ? [1080, 1800, 1.8] : [600, 1000, 1.0]);

// ---------------- mundo ----------------
type Din = (t: number) => void;
export class Mundo {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private din: Din[] = [];
  private sun: THREE.DirectionalLight; private hemi: THREE.HemisphereLight;
  private sunDir = new THREE.Vector3(0.45, 0.72, 0.52).normalize();

  constructor() {
    const R = this.root;
    this.hemi = new THREE.HemisphereLight("#fff0dc", "#b08868", 0.6);
    this.sun = new THREE.DirectionalLight("#fff0dc", 2.6);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(2048, 2048);
    R.add(this.hemi, this.sun, this.sun.target);
    const col = (k: string, c: string) => lam("j_" + k, () => ({ color: c }));
    const M = {
      floor: lam("j_piso", () => ({ map: rep(wood(), 30, 5) })), wood: lam("j_mad", () => ({ map: wood() })),
      dark: col("oscuro", "#4a2c22"), gold: col("oro", "#e0b44c"), red: col("rojo", "#c4302c"), redD: col("rojoD", "#8c2024"),
      green: col("verde", "#2f9a58"), teal: col("teal", "#2f7f86"), cream: col("crema", "#f4e6c8"), white: col("blanco", "#fbf6ea"),
      ink: col("tinta", "#2a2430"), yellow: col("amar", "#f4c430"), blue: col("azul", "#3f6fc4"), leaf: col("hoja", "#4f9a46"), pot: col("maceta", "#c8653c"),
    };
    const walls = [lam("j_w0", () => ({ map: rep(wall("a2", "#4c2340", "#43203a"), 4, 2) })), lam("j_w1", () => ({ map: rep(wall("b", "#9fc9c4", "#92bdb9"), 4, 2) })),
      lam("j_w2", () => ({ map: rep(wall("c", "#c98a72", "#bd7e68"), 4, 2) })), lam("j_w3", () => ({ map: rep(wall("d", "#b9c78e", "#adbc82"), 4, 2) })), lam("j_w4", () => ({ map: rep(wall("e", "#e8b98c", "#dfad80"), 4, 2) }))];
    const b = new Batch();
    const T3 = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);
    const box = (x0: number, y0: number, z0: number, x1: number, y1: number, z1: number, m: THREE.Material, tile = 0) => b.add(boxGeo(V(x0, y0, z0), V(x1, y1, z1), tile), m);
    box(-8, -0.3, -4, 54, 0, 14, M.floor);
    const tramos: [number, number][] = [[-8, 5.4], [5.4, 15.5], [15.5, 28.4], [28.4, 40], [40, 54]];
    tramos.forEach(([a, c], i) => box(a, 0, -3.7, c, 9, -3.4, walls[i]));
    for (let x = -8; x <= 54; x += 0.9) box(x + 0.06, 0.1, -3.4, x + 0.8, 0.95, -3.34, M.wood, 0.9);
    box(-8, 0.98, -3.4, 54, 1.1, -3.28, M.dark); box(-8, 0, -3.4, 54, 0.1, -3.28, M.dark); box(-8, 4.75, -3.4, 54, 4.95, -3.25, M.dark);
    for (const [x] of [[5.4], [15.5], [28.4], [40]]) { box(x - 0.18, 0, -3.45, x + 0.18, 9, -3.05, M.dark); b.add(new THREE.SphereGeometry(0.2, 14, 10), M.gold, T3(x, 3.4, -3.0)); }
    // cuadros, lámparas, plantas en cada tramo
    const cuadro = (x: number, y: number, w: number, h: number, c: THREE.Material) => { box(x - w / 2 - 0.08, y - h / 2 - 0.08, -3.42, x + w / 2 + 0.08, y + h / 2 + 0.08, -3.34, M.gold); box(x - w / 2, y - h / 2, -3.38, x + w / 2, y + h / 2, -3.3, c); b.add(new THREE.CircleGeometry(Math.min(w, h) * 0.24, 20), M.cream, T3(x, y + h * 0.08, -3.28)); };
    const planta = (x: number, z: number) => { b.add(new THREE.CylinderGeometry(0.28, 0.2, 0.5, 16), M.pot, T3(x, 0.25, z)); for (let k = 0; k < 9; k++) { const c = new THREE.ConeGeometry(0.13, 1.0, 6); c.scale(1, 1, 0.35); c.translate(0, 0.5, 0); c.rotateZ((k - 4) * 0.2); c.rotateY(k * 0.7); b.add(c, M.leaf, T3(x, 0.45, z)); } };
    for (const [x, y, c] of [[7.2, 3.3, M.yellow], [13.4, 3.0, M.red], [17.6, 3.1, M.teal], [26.6, 3.0, M.yellow], [30.4, 3.3, M.blue], [37.9, 3.1, M.red], [42.6, 3.2, M.teal], [49.4, 3.4, M.yellow]] as [number, number, THREE.Material][]) cuadro(x, y, 0.8, 1.0, c);
    for (const x of [-3.2, 3.3, 7.0, 13.2, 17.5, 26.5, 31, 37, 43, 49]) planta(x, -2.6);
    // banderines
    for (let x = -7; x < 53; x += 0.55) { if (x < 5.4) continue; // arriba del gancho, pared limpia
 const c = new THREE.ConeGeometry(0.2, 0.42, 3); c.rotateX(Math.PI); c.scale(1, 1, 0.1); b.add(c, [M.red, M.yellow, M.teal, M.white][Math.abs(Math.round(x / 0.55)) % 4], T3(x, 4.52 - 0.16 * Math.sin(x * 1.1) ** 2, -3.2)); }
    // jurado: cortinas, estrado de la jueza y alfombra
    for (let k = 0; k < 7; k++) for (const x of [18.4 + k * 0.24, 25.4 + k * 0.24]) b.add(new THREE.CylinderGeometry(0.15, 0.17, 5.2, 12), k % 2 ? M.red : M.redD, T3(x - (x > 22 ? 0.0 : 0), 2.4, -3.1));
    box(20.4, 0, -2.0, 23.6, 1.25, -1.55, M.wood, 1.2); box(20.3, 1.25, -2.05, 23.7, 1.37, -1.5, M.dark); box(20.5, 0.15, -1.56, 23.5, 1.1, -1.53, M.dark);
    box(20.9, 0, -2.9, 23.1, 0.95, -2.05, M.dark);
    for (const x of [20.65, 21.65, 22.65]) { box(x, 0.2, -1.55, x + 0.75, 1.05, -1.5, M.gold); box(x + 0.06, 0.26, -1.52, x + 0.69, 0.99, -1.48, M.redD); b.add(new THREE.CircleGeometry(0.18, 24), M.gold, T3(x + 0.375, 0.62, -1.47)); }
    box(19.4, 0.0, -0.7, 24.6, 0.04, 1.0, M.redD);
    // botón LANZAR en su pedestal (gancho)
    box(0.05, 0, 0.45, 0.85, 0.72, 1.05, M.wood, 0.8); box(-0.02, 0.72, 0.38, 0.92, 0.82, 1.12, M.dark);
    // estantería del cuarto del chat
    for (const y of [1.6, 2.4]) { box(5.9, y, -3.35, 7.9, y + 0.08, -2.95, M.dark); for (let i = 0; i < 9; i++) box(6.0 + i * 0.2, y + 0.08, -3.3, 6.15 + i * 0.2, y + 0.55 - (i % 3) * 0.08, -3.05, [M.red, M.blue, M.yellow, M.green][i % 4]); }
    b.build(R, false);

    // ---------- objetos animados ----------
    const mesh = (g: THREE.BufferGeometry, m: THREE.Material, p: THREE.Object3D = R, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); p.add(o); return o; };
    const grupo = (x = 0, y = 0, z = 0, p: THREE.Object3D = R) => { const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g; };
    const panel = (tex: THREE.Texture, w: number, h: number, x: number, y: number, z: number, a = 0, fin = 1e9, rz = 0, p: THREE.Object3D = R) => {
      const o = mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(0.93, 0.93, 0.93) }), p, x, y, z); o.rotation.z = rz;
      this.din.push((t) => { o.visible = t >= a && t < fin; }); return o;
    };
    // 0 · botón + mazo gigante que lo aplasta
    const boton = grupo(0.45, 0.82, 0.75);
    mesh(new THREE.CylinderGeometry(0.3, 0.33, 0.24, 32), M.red, boton, 0, 0.12, 0); mesh(new THREE.SphereGeometry(0.3, 28, 14, 0, Math.PI * 2, 0, Math.PI / 2), M.red, boton, 0, 0.22, 0).scale.y = 0.55;
    panel(letrero("lanzar", 512, 180, "#fff8e8", "#c4302c", [{ s: "LANZAR", y: 94, px: 96, c: "#c4302c" }]), 0.82, 0.29, 0.45, 0.46, 1.14);
    const mazo = grupo(1.6, 1.15, 0.75);
    const cab = mesh(new THREE.CylinderGeometry(0.34, 0.34, 0.9, 28), M.wood, mazo, -1.15, 0, 0);
    for (const y of [-0.46, 0.46]) mesh(new THREE.CylinderGeometry(0.37, 0.37, 0.1, 28), M.gold, cab, 0, y, 0);
    mesh(new THREE.CylinderGeometry(0.09, 0.11, 1.7, 14).rotateZ(Math.PI / 2), M.dark, mazo, -0.15, 0, 0);
    this.din.push((t) => {
      const u = Math.min(1, Math.max(0, (t - 0.12) / (golpe - 0.12))), sube = ss((t - 0.75) / 0.8);
      const alto = Math.max(1 - u * u, 0.9 * sube);
      mazo.rotation.z = -0.5 * alto; mazo.position.y = 1.15 + 0.42 * alto; // arriba -> golpe -> se levanta
      const ap = t < golpe ? 1 : t < 1.5 ? 0.35 : 0.35 + 0.65 * ss((t - 1.5) / 0.4);
      boton.scale.set(1 + (1 - ap) * 0.45, ap, 1 + (1 - ap) * 0.45);
    });
    const polvo: THREE.Mesh[] = [];
    for (let i = 0; i < 16; i++) polvo.push(mesh(new THREE.IcosahedronGeometry(0.07, 0), i % 2 ? M.yellow : M.white, R));
    this.din.push((t) => polvo.forEach((o, i) => { const u = (t - golpe) / 0.6; o.visible = u >= 0 && u < 1; const a = (i / 16) * Math.PI * 2; o.position.set(0.45 + Math.cos(a) * u * 1.1, 1.0 + Math.sin(i * 2.3) * 0.3 + u * 0.7 - u * u * 0.9, 0.9 + Math.sin(a) * u * 0.5); o.scale.setScalar(1 - u * 0.7); }));

    // 1 · chat que a todo dice sí + contador
    const tSi = [en(1, "te"), en(1, "dice"), en(1, "que"), en(1, "todo")];
    panel(chat(0), 1.75, 1.94, 10.75, 2.15, -0.9, 0, en(1, "te"));
    tSi.forEach((t0, i) => panel(chat(i + 1), 1.75, 1.94, 10.75, 2.15, -0.9, t0, i < 3 ? tSi[i + 1] : 20));
    const pasos = 9, ta = en(1, "dice"), tb = en(1, "todo") + 0.3;
    for (let n = 1; n <= pasos; n++) panel(letrero("si" + n, 512, 190, "#2f9a58", "#fff8e8", [{ s: `SÍ × ${n}`, y: 100, px: 108, c: "#ffffff" }]), 1.2, 0.45, 10.75, 3.45, -0.75, ta + ((tb - ta) * (n - 1)) / pasos, n < pasos ? ta + ((tb - ta) * n) / pasos : 20, 0.04);

    const sillas = grupo();
    for (const x of [20.5, 22, 23.5]) {
      const c = (w: number, h: number, d: number, m: THREE.Material, y: number, z: number, dx = 0) => mesh(new THREE.BoxGeometry(w, h, d), m, sillas, x + dx, y, z);
      c(0.95, 0.12, 0.55, M.gold, 0.55, -0.28); c(0.9, 1.1, 0.1, M.teal, 1.12, -0.55); c(1.0, 0.12, 0.16, M.gold, 1.72, -0.55);
      for (const dx of [-0.4, 0.4]) { c(0.09, 0.5, 0.09, M.dark, 0.27, -0.08, dx); c(0.09, 0.5, 0.09, M.dark, 0.27, -0.5, dx); }
    }
    this.din.push((t) => { sillas.visible = t < INI[6] - 0.2; });
    // 2 · focos de cada silla (se encienden uno por uno) + hoja sobre el estrado
    [[20.5, 0], [22, 0.22], [23.5, 0.44]].forEach(([x, d]) => {
      const o = mesh(new THREE.CircleGeometry(0.72, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.5, 1.25, 0.6), transparent: true, opacity: 0.55 }), R, x, 0.06, 0.15);
      this.din.push((t) => { o.visible = t >= s2 + d && t < INI[6] - 0.2; });
    });
    panel(hoja("oferta"), 0.9, 1.12, 22, 2.9, -3.0, INI[2], INI[6] - 0.2);
    // pompones de la fan
    for (const dx of [-0.58, 0.58]) {
      const p = grupo(20.5 + dx, 0.85, 0.18);
      mesh(new THREE.SphereGeometry(0.13, 12, 10), M.yellow, p);
      for (let i = 0; i < 46; i++) { const u = 1 - (2 * (i + 0.5)) / 46, a = i * 2.4, s = Math.sqrt(1 - u * u); const c = mesh(new THREE.ConeGeometry(0.035, 0.26, 5), i % 2 ? M.yellow : M.white, p, s * Math.cos(a) * 0.2, u * 0.2, s * Math.sin(a) * 0.2); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(s * Math.cos(a), u, s * Math.sin(a))); }
      this.din.push((t) => { p.visible = t >= s2 && t < INI[6] - 0.2; const k = t >= INI[3] ? ss((t - INI[3]) / 0.5) : 0; p.position.y = 0.85 + k * (0.9 + 0.12 * Math.sin(t * 8 + dx * 5)); p.rotation.y = t * 2; });
    }
    const barra = mesh(new THREE.BoxGeometry(0.22, 1, 0.1).translate(0, 0.5, 0), new THREE.MeshBasicMaterial({ color: "#35c46e" }), R, 19.6, 0.6, 0.3);
    this.din.push((t) => { barra.visible = t >= INI[3] && t < INI[4]; barra.scale.y = 0.15 + 1.45 * ss((t - INI[3]) / 1.3); });
    panel(letrero("favor", 640, 170, "#2f9a58", "#fff8e8", [{ s: "A FAVOR", y: 90, px: 92, c: "#ffffff" }]), 1.35, 0.36, 20.5, 2.75, 0.1, en(3, "defiende"), INI[4] - 0.2, 0.05);
    // lupa de la que dice «está cara»
    const lupa = grupo(22.6, 1.2, 0.55);
    mesh(new THREE.TorusGeometry(0.27, 0.045, 14, 40), M.ink, lupa);
    mesh(new THREE.CircleGeometry(0.25, 36), new THREE.MeshBasicMaterial({ color: "#cfeaff", transparent: true, opacity: 0.35 }), lupa);
    mesh(new THREE.CylinderGeometry(0.05, 0.06, 0.45, 12), M.dark, lupa, 0.3, -0.34, 0).rotation.z = 0.72;
    this.din.push((t) => { lupa.visible = t >= INI[4] - 0.1 && t < INI[5]; const u = Math.max(0, t - INI[4]); lupa.position.set(22.85 - 0.4 * ss(u / 1.0) + 0.22 * Math.sin(u * 2.4), 0.85 + 0.25 * ss(u / 0.8) + 0.09 * Math.sin(u * 3.1), 0.55); });
    const th = INI[4] + 0.35;
    for (let n = 0; n <= 6; n++) panel(letrero("h" + n, 600, 190, "#c4302c", "#fff8e8", [{ s: `HUECOS: ${n}`, y: 100, px: 84, c: "#ffffff" }]), 1.4, 0.44, 22.05, 2.85, 0.1, n ? th + (n - 1) * 0.3 : INI[4], n < 6 ? th + n * 0.3 : INI[5] - 0.2, -0.04);
    // la que ya compró a otra: pega la tarjeta de otra oferta y la encierra
    const tp = INI[5] + 0.25;
    panel(letrero("otra", 512, 600, "#e4eefc", "#3f6fc4", [{ s: "OTRO", y: 110, px: 96, c: "#2c3a62" }, { s: "CURSO", y: 215, px: 90, c: "#2c3a62" }], (g) => { for (let i = 0; i < 4; i++) { g.fillStyle = "#9db4dc"; g.fillRect(80, 300 + i * 66, 350 - (i % 2) * 80, 22); } }), 1.0, 1.17, 24.25, 2.45, -0.8, tp, INI[6] - 0.2, -0.07);
    const aro = mesh(new THREE.TorusGeometry(0.76, 0.04, 10, 90), new THREE.MeshBasicMaterial({ color: "#e8302a" }), R, 24.25, 2.45, -0.65); aro.scale.y = 1.08;
    const tc = en(5, "compara");
    this.din.push((t) => { aro.visible = t >= tc && t < INI[6] - 0.2; const u = ss((t - tc) / 0.45); aro.geometry.setDrawRange(0, Math.floor(u * 90) * 60); });
    // jueza: mazo en la mano y 3 botones al frente del estrado
    const mj = grupo(22.85, 1.55, -1.7);
    const cj = mesh(new THREE.CylinderGeometry(0.15, 0.15, 0.42, 20), M.wood, mj, -0.5, 0, 0);
    mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.07, 20), M.gold, cj, 0, 0.2, 0); mesh(new THREE.CylinderGeometry(0.17, 0.17, 0.07, 20), M.gold, cj, 0, -0.2, 0);
    mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.75, 10).rotateZ(Math.PI / 2), M.dark, mj, -0.12, 0, 0);
    const tg = en(7, "ajust");
    this.din.push((t) => { mj.visible = t >= s2 + 0.66 && t < INI[8]; const golpes = [en(6, "veredicto") + 0.1, tg]; let a = -0.75; for (const g of golpes) { const u = t - g; if (u > -0.28 && u < 0.35) a = u < 0 ? -0.75 + 0.75 * ((u + 0.28) / 0.28) ** 2 : -0.75 * ss(u / 0.35); } mj.rotation.z = a; });
    const BT: [string, string, string, number][] = [["LÁNZALO", "#2f9a58", "#ffffff", 0], ["AJÚSTALO", "#f4c430", "#241726", 1], ["GUÁRDALO", "#c4302c", "#ffffff", 2]];
    const tbt = [en(6, "escucha"), en(6, "tres"), en(6, "veredicto") - 0.15];
    for (const [s, bg, c, i] of BT) {
      const y = 4.02 - i * 0.43;
      const o = panel(letrero("bt" + i, 640, 150, bg, "#fff8e8", [{ s, y: 80, px: 82, c }]), 1.5, 0.35, 22, y, -1.95, tbt[i], INI[8] - 0.1);
      this.din.push((t) => { if (t < tg) { o.scale.setScalar(1); o.position.z = -1.95; (o.material as THREE.MeshBasicMaterial).color.setScalar(0.93); return; }
        const u = ss((t - tg) / 0.25); o.scale.setScalar(i === 1 ? 1 + 0.42 * u : 1 - 0.2 * u); o.position.z = i === 1 ? -1.95 + 0.35 * u : -1.95; (o.material as THREE.MeshBasicMaterial).color.setScalar(i === 1 ? 0.93 + 0.2 * u : 0.93 - 0.65 * u); });
    }
    // 8 · arreglar los huecos y volver mañana
    const tm = en(8, "manana");
    panel(hoja("oferta"), 1.35, 1.68, 34.5, 2.08, -1.0, 0, en(8, "esos") + 0.3, 0.03);
    panel(hoja("oferta2", "AJUSTADO"), 1.35, 1.68, 34.5, 2.08, -1.0, en(8, "esos") + 0.3, 1e9, -0.02);
    const ha = en(8, "arreglas");
    for (let n = 6; n >= 1; n--) panel(letrero("q" + n, 600, 190, n > 1 ? "#c4302c" : "#2f9a58", "#fff8e8", [{ s: `HUECOS: ${n}`, y: 100, px: 84, c: "#ffffff" }]), 1.2, 0.38, 33.47, 3.3, -0.7, n === 6 ? 20 : ha + (5 - n) * 0.26, n > 1 ? ha + (6 - n) * 0.26 : 1e9, 0.04);
    const cal = (k: string, s: string, c: string) => letrero(k, 512, 512, "#fff8e8", "#241726", [{ s, y: 330, px: s.length > 4 ? 92 : 130, c: "#241726" }], (g) => { g.fillStyle = c; g.fillRect(16, 16, 480, 130); g.fillStyle = "#fff8e8"; for (const x of [130, 382]) { g.beginPath(); g.arc(x, 80, 24, 0, 7); g.fill(); } });
    panel(cal("hoy", "HOY", "#c4302c"), 0.76, 0.76, 34.6, 3.35, -0.65, INI[8], tm, -0.05);
    panel(cal("man", "MAÑANA", "#2f9a58"), 0.76, 0.76, 34.6, 3.35, -0.65, tm, 1e9, 0.05);
    // 9 · cierre
    panel(letrero("nohoy", 760, 200, "#2f9a58", "#fff8e8", [{ s: "UN NO HOY ✔", y: 105, px: 84, c: "#ffffff" }]), 2.0, 0.53, 45.6, 3.25, -1.0, en(9, "no"), 1e9, 0.04);
    panel(letrero("tarde", 760, 250, "#c4302c", "#fff8e8", [{ s: "YA LANZADO", y: 78, px: 76, c: "#ffffff" }, { s: "✖ TARDE", y: 178, px: 76, c: "#ffffff" }]), 1.7, 0.56, 46.5, 2.62, -1.4, en(9, "cuando"), 1e9, -0.06);
    panel(hoja("oferta2", "AJUSTADO"), 0.82, 1.02, 46.8, 1.5, 0.2, INI[9], 1e9, -0.09);
    const conf: THREE.Mesh[] = [];
    for (let i = 0; i < 70; i++) conf.push(mesh(new THREE.PlaneGeometry(0.07, 0.11), new THREE.MeshBasicMaterial({ color: ["#f4c430", "#e8743b", "#35c46e", "#4f8fe0", "#ffffff"][i % 5], side: THREE.DoubleSide }), R));
    this.din.push((t) => conf.forEach((o, i) => { o.visible = t >= INI[9]; const u = ((i * 0.137 + (t - INI[9]) * (0.22 + (i % 5) * 0.03)) % 1); o.position.set(43.8 + ((i * 0.613) % 1) * 4.4, 4.6 - u * 4.5, -2.2 + ((i * 0.291) % 1) * 2.4); o.rotation.set(t * 3 + i, t * 2 + i * 2, i); }));
    R.traverse((o) => { if ((o as THREE.Mesh).isMesh) (o as THREE.Mesh).frustumCulled = false; });
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const Lg = LIGHTS.day, Kk = LOOK.day, t = f / FPS;
    const c = camAt(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 200; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    this.hemi.color.set("#fff4e4"); this.hemi.groundColor.set("#b08868"); this.hemi.intensity = Lg.hemiI;
    this.sun.color.set("#fff0dc"); this.sun.intensity = Lg.sunI * 0.9;
    this.sun.position.copy(focus).addScaledVector(this.sunDir, 40); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -8; sc.right = 8; sc.top = 8; sc.bottom = -8; sc.near = 5; sc.far = 90; sc.updateProjectionMatrix();
    this.sun.shadow.bias = Lg.bias; this.sun.shadow.normalBias = Lg.normalBias * 0.4;
    TONE.uLitCol.value.set(...Lg.lit); TONE.uShadeCol.value.set(...Lg.shade); TONE.uShadeLift.value.set(...Lg.lift);
    TONE.uLambert.value = Lg.lambert; TONE.uSideK.value = Lg.sideK; TONE.uTerm.value = Lg.term; TONE.uBounce.value.set(...Kk.bounce); TONE.uSat.value = Kk.sat;
    CHAR.uCharTint.value.set(...Lg.charTint); CHAR.uCharShade.value = Lg.charShade; CHAR.uGrad.value = Lg.charGrad;
    CHAR.uBodyGrad.value = Lg.bodyGrad; CHAR.uSideTint.value.set(...Lg.sideTint);
    scene.fog = null; scene.background = new THREE.Color("#e9d3b0");
    for (const d of this.din) d(t);

    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const light = Math.round(Math.atan2(-this.sunDir.y, this.sunDir.dot(right)) / (Math.PI / 4)) * (Math.PI / 4);
    let ai = 0, fi = 0;
    const used: Actor[] = [], fused: Fx[] = [];
    for (const w of CAST) {
      if (w.on && !w.on(t)) continue;
      if (Math.abs(w.x - c.look[0]) > 5.5) continue;
      // las 4 clientas dan un paso al frente, una por una, cuando la voz dice «cuatro»
      const fila = ["f0", "c0", "o0", "j0"].indexOf(w.id);
      const wz = w.z + (fila >= 0 ? 1.15 * ss((t - (en(0, "cuatro") + fila * 0.2)) / 0.4) : 0);
      const d = cam.position.distanceTo(V(w.x, 1.2, wz));
      const [cw, ch, k] = tier(d);
      const blink = (f + w.seed * 11) % 97 < 4 ? 1 : 0;
      const fo: FrontOpts = { expr: w.expr(t), mode: w.mode, look: w.look ? w.look(t) : 0, blink, light, seed: w.seed, phase: 0, wave: w.wave?.(t), headTilt: Math.round(Math.sin(t * 2.2 + w.seed) * 3) };
      const a = this.actor(ai++);
      a.r = this.pool.req(`F|${w.seed}|${JSON.stringify(fo)}|${w.o.jacket}`, cw, ch, k, (p: Pen) => bodyFront(p, w.o, fo));
      a.mesh.visible = true; a.mesh.position.set(w.x, w.y + 0.02, wz);
      a.mesh.rotation.set(0, Math.atan2(cam.position.x - w.x, cam.position.z - wz), 0);
      a.mesh.scale.set(1, 1 + 0.008 * Math.sin(t * 3.1 + w.seed), 1);
      a.mesh.castShadow = false; used.push(a);
      const ef = this.fx(fi++);
      ef.r = this.pool.req("blob|contact|#4a2c30", 128, 128, 1, (p: Pen) => fxContact(p, "#4a2c30"));
      ef.use(false); ef.mesh.visible = true; ef.mesh.position.set(w.x, w.y + 0.03, wz); ef.mesh.rotation.set(-Math.PI / 2, 0, 0); ef.mesh.scale.set(0.8, 0.5, 1);
      fused.push(ef);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const x of fused) x.bind();
    return { focus, cInf: c.cInf };
  }
}
