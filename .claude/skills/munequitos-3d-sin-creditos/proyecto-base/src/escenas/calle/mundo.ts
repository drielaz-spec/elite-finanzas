// ESCENA «CALLE»: muñequita 2D + un robot de cajas en sets 3D. Cada set es una toma aparte (s = "fuera" es la
// calle de colores; también trae bus, cartel, sofa, celular, lupa, bolsa, levanta, mostrador, remate y trato).
// Elige el set con PROPS='{"shot":{"s":"bus","n":90,"talk":"","who":"t","cue":[]}}' al renderizar.
import * as THREE from "three";
import { Batch, boxGeo, V, lam, quad } from "../../motor/build";
import { ctex, rep } from "../../motor/paint";
import { TONE, CHAR, untone } from "../../motor/shade";
import { LIGHTS, LOOK } from "../../motor/lights";
import { NOINK } from "../../motor/ink";
import { Actor, Fx, Pool } from "../../motor/cast";
import { Pen, bodyFront, fxContact, headBlob, blobPts, Outfit, Expr, FrontOpts, INK } from "./toon";

export const FPS = 30;
export type Shot = { s: string; n: number; talk: string; who: "t" | "c" | "x"; cue: number[] };
type V3 = [number, number, number];

const TU: Outfit = { jacket: "#e8705f", pants: "#34405e", boots: "#f4f1ea", hat: "hair", hair: "#3b2419", buttons: "#fbe3c8", skin: "#f3c9a4" };
const GENTE: Outfit[] = [
  { jacket: "#4f9a8c", pants: "#3b3f52", boots: "#4a3426", hat: "cap", cap: "#3f4d6e", skin: "#ecd0b6" },
  { jacket: "#7b5ac9", pants: "#3b3f52", boots: "#5a3b2a", hat: "hair", hair: "#5a3b2a" },
  { jacket: "#e0a032", pants: "#44485e", boots: "#2c2420", hat: "fedora", cap: "#5b4a3c", skin: "#c99067" },
];

const clamp = (x: number) => Math.min(1, Math.max(0, x));
const ss = (x: number) => { const t = clamp(x); return t * t * (3 - 2 * t); };
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const T = (x: number, y: number, z: number) => new THREE.Matrix4().makeTranslation(x, y, z);

// ---------- texturas ----------
const txt = (key: string, w: number, h: number, bg: string, fg: string, lines: string[], size: number, font = "Georgia, serif", border?: string) =>
  ctex(key, w, h, (g) => {
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    if (border) { g.strokeStyle = border; g.lineWidth = 18; g.strokeRect(9, 9, w - 18, h - 18); }
    g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle";
    lines.forEach((l, i) => {
      let s = size; g.font = `bold ${s}px ${font}`;
      while (g.measureText(l).width > w - 60) { s -= 4; g.font = `bold ${s}px ${font}`; }
      g.fillText(l, w / 2, h / 2 + (i - (lines.length - 1) / 2) * size * 1.15);
    });
  });
const clockT = () => ctex("reloj29", 256, 256, (g) => {
  g.fillStyle = "#fff8e8"; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill();
  g.strokeStyle = "#c8312a"; g.lineWidth = 20; g.beginPath(); g.arc(128, 128, 114, 0, 7); g.stroke();
  g.strokeStyle = INK; g.lineCap = "round";
  for (let i = 0; i < 12; i++) { const a = (i / 12) * 6.283; g.lineWidth = 7; g.beginPath(); g.moveTo(128 + Math.cos(a) * 80, 128 + Math.sin(a) * 80); g.lineTo(128 + Math.cos(a) * 94, 128 + Math.sin(a) * 94); g.stroke(); }
  g.lineWidth = 13; g.beginPath(); g.moveTo(128, 128); g.lineTo(128, 62); g.stroke(); g.beginPath(); g.moveTo(128, 128); g.lineTo(176, 146); g.stroke();
});
const feedT = () => ctex("feed29", 512, 1024, (g, r) => {
  g.fillStyle = "#15141c"; g.fillRect(0, 0, 512, 1024);
  const cols = ["#e8705f", "#5fb3c6", "#f2c21b", "#7b5ac9", "#6aab4f", "#f4a6b8"];
  for (let i = 0; i < 4; i++) {
    const y = i * 256; g.fillStyle = cols[(i * 2 + 1) % 6]; g.fillRect(14, y + 12, 484, 232);
    g.fillStyle = "rgba(255,255,255,0.85)"; g.beginPath(); g.moveTo(226, y + 90); g.lineTo(306, y + 128); g.lineTo(226, y + 166); g.fill();
    g.fillStyle = "rgba(0,0,0,0.35)"; g.fillRect(34, y + 196, 220 + r() * 150, 18);
    g.fillStyle = "#ff3d5e"; g.beginPath(); g.arc(456, y + 200, 20, 0, 7); g.fill();
  }
});
const ojoT = () => ctex("ojo29", 512, 512, (g) => {
  g.fillStyle = "#f3c9a4"; g.fillRect(0, 0, 512, 512);
  g.fillStyle = "#fff"; g.beginPath(); g.ellipse(256, 280, 190, 140, 0, 0, 7); g.fill();
  g.fillStyle = "#6b4128"; g.beginPath(); g.arc(270, 285, 96, 0, 7); g.fill();
  g.fillStyle = INK; g.beginPath(); g.arc(270, 285, 50, 0, 7); g.fill();
  g.fillStyle = "#fff"; g.beginPath(); g.arc(300, 250, 24, 0, 7); g.fill();
  g.strokeStyle = INK; g.lineWidth = 22; g.lineCap = "round";
  g.beginPath(); g.ellipse(256, 280, 190, 140, 0, 0, 7); g.stroke();
  g.lineWidth = 30; g.beginPath(); g.moveTo(80, 100); g.quadraticCurveTo(260, 20, 440, 90); g.stroke();
  g.lineWidth = 12; for (let i = 0; i < 6; i++) { const x = 130 + i * 50; g.beginPath(); g.moveTo(x, 170 - Math.sin((i / 5) * 3.14) * 28); g.lineTo(x + (i - 2.5) * 10, 128 - Math.sin((i / 5) * 3.14) * 28); g.stroke(); }
});
const webT = () => ctex("telarana29", 512, 512, (g) => {
  g.clearRect(0, 0, 512, 512); g.strokeStyle = "#f4f4fa"; g.lineWidth = 6;
  for (let i = 0; i <= 6; i++) { const a = (i / 6) * 1.5708; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(a) * 520, Math.sin(a) * 520); g.stroke(); }
  for (let k = 1; k <= 7; k++) { const R = k * 68; g.beginPath(); for (let i = 0; i <= 6; i++) { const a = (i / 6) * 1.5708, x = Math.cos(a) * R, y = Math.sin(a) * R; if (i) { const m = a - 0.13; g.quadraticCurveTo(Math.cos(m) * R * 0.86, Math.sin(m) * R * 0.86, x, y); } else g.moveTo(x, y); } g.stroke(); }
});
const bagT = () => ctex("bolsa29", 256, 256, (g, r) => {
  g.fillStyle = "#c99a62"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 200; i++) { g.fillStyle = "rgba(90,60,30,0.18)"; g.fillRect(r() * 256, r() * 256, 12, 3); }
  g.fillStyle = INK; g.beginPath(); g.ellipse(84, 124, 15, 20, 0, 0, 7); g.ellipse(172, 124, 15, 20, 0, 0, 7); g.fill();
  g.strokeStyle = INK; g.lineWidth = 8; g.beginPath(); g.moveTo(96, 196); g.quadraticCurveTo(128, 178, 160, 196); g.stroke();
});
const plaster = (key: string, base: string) => ctex(key, 256, 256, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},0.05)`; g.fillRect(r() * 256, r() * 256, 4 + r() * 10, 2 + r() * 6); }
});
const woodT = () => ctex("madera29", 512, 512, (g, r) => {
  const cols = ["#b87a4a", "#a96c3e", "#c28552", "#b07344"];
  for (let i = 0; i < 8; i++) { g.fillStyle = cols[i % 4]; g.fillRect(i * 64, 0, 64, 512);
    for (let k = 0; k < 20; k++) { g.strokeStyle = "rgba(70,35,15,0.25)"; g.lineWidth = 1 + r() * 2; const x = i * 64 + 4 + r() * 56; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + 8, 170, x - 8, 340, x, 512); g.stroke(); }
    g.fillStyle = "rgba(35,18,10,0.8)"; g.fillRect(i * 64, 0, 3, 512); }
});
const stripes = (key: string, a: string, b: string) => ctex(key, 256, 64, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? a : b; g.fillRect(i * 32, 0, 32, 64); } });

const M = () => ({
  walk: lam("vereda29", () => ({ map: rep(plaster("vered", "#d4cbbb"), 12, 12) })),
  road: lam("calle29", () => ({ map: rep(plaster("calle", "#6c6f7c"), 10, 4) })),
  white: lam("blanco29", () => ({ color: "#f6f1e6" })),
  red: lam("rojo29", () => ({ color: "#c8312a" })),
  yellow: lam("amar29", () => ({ color: "#f5b82e" })),
  teal: lam("teal29", () => ({ color: "#3e9c9a" })),
  dark: lam("osc29", () => ({ color: "#2a2830" })),
  glass: lam("vidrio29", () => ({ color: "#4a6c8e" })),
  steel: lam("acero29", () => ({ color: "#b9bfc8" })),
  green: lam("verde29", () => ({ color: "#5c9e4a" })),
  pink: lam("rosa29", () => ({ color: "#ef9fae" })),
  sofa: lam("sofa29", () => ({ color: "#3f8f8c" })),
  sofa2: lam("sofa29b", () => ({ color: "#56aaa4" })),
  wall: lam("pared29", () => ({ map: rep(plaster("pared", "#f2d7a8"), 3, 2) })),
  wall2: lam("pared29b", () => ({ map: rep(plaster("pared2", "#b9d3e8"), 3, 2) })),
  wall3: lam("pared29c", () => ({ map: rep(plaster("pared3", "#8f7fa8"), 3, 2) })),
  floor: lam("piso29", () => ({ map: rep(woodT(), 4, 4) })),
  wood: lam("mad29", () => ({ map: woodT() })),
  claude: lam("robot29", () => ({ color: "#e8825c", emissive: "#3a1408" })),
  eye: new THREE.MeshBasicMaterial({ color: "#17100f" }),
});
const tex = (t: THREE.Texture, alpha = false) => new THREE.MeshBasicMaterial({ map: t, transparent: alpha, alphaTest: alpha ? 0.3 : 0, side: THREE.DoubleSide, color: "#e9e6df" });
const quadUp = (x0: number, x1: number, z0: number, z1: number, y: number) =>
  quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / 20, (z1 - z0) / 20);
const box = (b: Batch, m: THREE.Material, cx: number, cy: number, cz: number, w: number, h: number, d: number) =>
  b.add(boxGeo(V(cx - w / 2, cy - h / 2, cz - d / 2), V(cx + w / 2, cy + h / 2, cz + d / 2)), m);
const mesh = (g: THREE.BufferGeometry, m: THREE.Material, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; return o; };
const plane = (w: number, h: number, t: THREE.Texture, x: number, y: number, z: number, alpha = false) => { const o = mesh(new THREE.PlaneGeometry(w, h), tex(t, alpha), x, y, z); o.castShadow = false; o.layers.set(NOINK); return o; };

/** el robot: cuerpo de bloques; el grupo tiene el origen en el piso */
const robot = (m: ReturnType<typeof M>) => {
  const g = new THREE.Group(), body = new THREE.Group();
  body.add(mesh(new THREE.BoxGeometry(0.82, 0.52, 0.46), m.claude, 0, 0.5, 0));
  for (const x of [-0.3, -0.13, 0.13, 0.3]) body.add(mesh(new THREE.BoxGeometry(0.09, 0.25, 0.14), m.claude, x, 0.13, 0.08));
  const armL = new THREE.Group(), armR = new THREE.Group();
  armL.position.set(-0.41, 0.47, 0); armR.position.set(0.41, 0.47, 0);
  armL.add(mesh(new THREE.BoxGeometry(0.2, 0.14, 0.16), m.claude, -0.09, 0, 0)); armR.add(mesh(new THREE.BoxGeometry(0.2, 0.14, 0.16), m.claude, 0.09, 0, 0));
  const eyes: THREE.Mesh[] = [];
  for (const x of [-0.22, 0.22]) { const e = mesh(new THREE.BoxGeometry(0.085, 0.17, 0.02), m.eye, x, 0.58, 0.24); eyes.push(e); body.add(e); }
  body.add(armL, armR); g.add(body);
  return { g, body, armL, armR, eyes };
};
type Cl = ReturnType<typeof robot>;
const talkBounce = (c: Cl, f: number, talking: number) => {
  const k = talking ? 0.5 + 0.5 * Math.sin(f * 1.05) : 0;
  c.body.scale.set(1 - 0.05 * k, 1 + 0.09 * k, 1); c.body.position.y = 0.05 * k + 0.008 * Math.sin(f * 0.13);
  const blink = f % 71 < 3 ? 0.15 : 1; for (const e of c.eyes) e.scale.y = blink;
};

type P = { x: number; z: number; y?: number; o?: Outfit; expr: Expr; look?: number; tilt?: number; headTilt?: number; wave?: number; talk?: number; mode?: FrontOpts["mode"]; phase?: number; seed?: number; me?: boolean };
type Frame = { cam: V3; look: V3; fov?: number; cInf?: number; people: P[]; sky?: boolean };
type Set_ = { root: THREE.Group; up: (f: number, t: number, sh: Shot, talk: number) => Frame };

/** pelo largo detrás + muñequita */
const drawMe = (p: Pen, o: Outfit, fo: FrontOpts) => {
  const H = headBlob(fo.seed ?? 4, 118, 0), HH = 2 * H.b, chin = 975 - (1.4 + 1.1) * HH, hc = chin - H.b;
  const hp = blobPts(300, hc + 0.2 * HH, { ...H, a: H.a * 1.22, b: H.b * 1.38, egg: 0.14, nTop: 2, nBot: 2.6, seed: 11 });
  p.poly(hp, o.hair!, 11);
  bodyFront(p, o, fo);
};
const tier = (d: number): [number, number, number] => (d < 4.4 ? [1800, 3000, 3.0] : d < 9 ? [1080, 1800, 1.8] : [480, 800, 0.8]);

export class Mundo {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private sun: THREE.DirectionalLight; private hemi: THREE.HemisphereLight;
  private skyMat: THREE.ShaderMaterial; private sky: THREE.Mesh;
  private set: Set_;
  private sunDir = new THREE.Vector3(0.45, 0.72, 0.55).normalize();

  constructor(private shot: Shot) {
    const R = this.root;
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(900, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#dcecff", "#b49a78", 0.55);
    this.sun = new THREE.DirectionalLight("#fff3e0", 2.8);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);
    this.set = this.make(shot.s);
    R.add(this.set.root);
  }

  // ---------- piezas comunes ----------
  private calle(b: Batch, m: ReturnType<typeof M>) {
    b.add(quadUp(-60, 60, -2.6, 40, 0), m.walk);
    b.add(quadUp(-60, 60, -11, -2.6, -0.02), m.road);
    b.add(quadUp(-60, 60, -60, -11, 0), m.walk);
    box(b, m.white, 0, 0.04, -2.6, 120, 0.14, 0.22);
    const cols = [m.pink, m.teal, m.yellow, m.wall2, m.red];
    for (let i = -6; i <= 6; i++) {
      const h = 4.2 + ((i * 7 + 60) % 5) * 0.7, c = cols[(i + 10) % 5];
      box(b, c, i * 3.6, h / 2, -14, 3.4, h, 2);
      for (let wy = 1.2; wy < h - 0.8; wy += 1.5) for (const wx of [-0.8, 0.8]) box(b, m.glass, i * 3.6 + wx, wy, -12.96, 0.8, 0.9, 0.06);
      box(b, m.white, i * 3.6, h + 0.1, -14, 3.6, 0.24, 2.2);
    }
  }
  private cuarto(b: Batch, m: ReturnType<typeof M>, wall: THREE.Material) {
    b.add(quadUp(-12, 12, -4, 14, 0), m.floor);
    box(b, wall, 0, 4, -4.1, 24, 8, 0.2);
    box(b, m.white, 0, 0.1, -3.96, 24, 0.2, 0.06);
  }
  private cuadro(b: Batch, m: ReturnType<typeof M>, x: number, y: number, c: THREE.Material) { box(b, m.white, x, y, -3.96, 1.1, 1.35, 0.08); box(b, c, x, y, -3.9, 0.88, 1.12, 0.04); }
  private planta(b: Batch, m: ReturnType<typeof M>, x: number, z: number) {
    b.add(new THREE.CylinderGeometry(0.28, 0.2, 0.55, 18), m.red, T(x, 0.28, z));
    for (let i = 0; i < 9; i++) { const g = new THREE.SphereGeometry(0.2, 10, 8); g.scale(0.6, 1.7, 0.3); g.translate(0, 0.3, 0); g.rotateZ(((i % 5) - 2) * 0.42); g.rotateY(i * 0.7); b.add(g, m.green, T(x, 0.55, z)); }
  }

  private make(id: string): Set_ {
    const root = new THREE.Group(), m = M(), s = new Batch(), bg = new Batch(), sh = this.shot;
    const dyn = <O extends THREE.Object3D>(o: O) => { root.add(o); return o; };
    const done = (up: Set_["up"]): Set_ => { bg.build(root, false); s.build(root, true); return { root, up }; };
    const mouth = (f: number, talk: number) => (talk && sh.who === "t" ? (Math.floor(f / 3) % 3 === 0 ? 1 : 2) : 0);
    const cTalk = (talk: number) => (talk && sh.who === "c" ? 1 : 0);
    const dur = sh.n / FPS;

    if (id === "bus") {
      this.calle(bg, m);
      // parada
      for (const x of [-2.75, -1.75]) box(s, m.dark, x, 1.35, -1.5, 0.1, 2.7, 0.1);
      box(s, m.teal, -2.25, 2.75, -1.35, 1.4, 0.16, 0.9);
      dyn(plane(0.8, 0.5, txt("parada29", 256, 160, "#1f4e8c", "#ffffff", ["BUS"], 100, "Arial", "#ffffff"), -2.25, 2.2, -1.44));
      box(s, m.wood, -2.25, 0.55, -1.3, 0.9, 0.1, 0.4);
      const bus = dyn(new THREE.Group()), b = new Batch();
      box(b, m.yellow, 0, 1.55, 0, 6.4, 2.35, 1.6); box(b, m.red, 0, 0.62, 0.02, 6.45, 0.28, 1.62); box(b, m.white, 0, 2.8, 0, 6.2, 0.18, 1.5);
      for (let i = -2; i <= 2; i++) box(b, m.glass, i * 1.16, 1.97, 0.82, 0.92, 0.78, 0.04);
      for (const x of [-2.1, 2.1]) { const w = new THREE.CylinderGeometry(0.48, 0.48, 0.3, 24); w.rotateX(Math.PI / 2); b.add(w, m.dark, T(x, 0.48, 0.75)); const h = new THREE.CylinderGeometry(0.18, 0.18, 0.34, 16); h.rotateX(Math.PI / 2); b.add(h, m.steel, T(x, 0.48, 0.77)); }
      box(b, m.dark, -0.15, 2.02, 0.84, 3.2, 0.6, 0.06);
      b.build(bus, false);
      bus.add(plane(3.1, 0.54, txt("insp29b", 1024, 174, "#1c1b26", "#ffe14d", ["INSPIRACIÓN"], 134, "Arial Black, Arial"), -0.15, 2.02, 0.885));
      const leaves = Array.from({ length: 26 }, (_, i) => dyn(mesh(new THREE.PlaneGeometry(0.17, 0.1), new THREE.MeshBasicMaterial({ color: ["#e08a2c", "#c8502a", "#d9b13a"][i % 3], side: THREE.DoubleSide }), 0, -5, 0)));
      return done((f, t, _s, talk) => {
        // ya está en cuadro en t=0 y se va de largo hacia la izquierda
        bus.position.set(0.52 - 0.2 * t - 3.0 * Math.max(0, t - 1.2) ** 2, 0, -3.9);
        leaves.forEach((l, i) => { const u = (t * (0.9 + (i % 5) * 0.14) + i * 0.137) % 1.6; l.position.set(2.6 - 3.6 * u, 0.25 + ((i * 0.37) % 2.1) + 0.25 * Math.sin(t * 5 + i), -1.2 + ((i % 7) - 3) * 0.28); l.rotation.set(t * 5 + i, t * 3 + i * 2, i); });
        const gone = t > 1.5;
        return { cam: [lerp(0.25, 0.15, t / dur), 1.95, lerp(7.2, 6.2, ss(t / dur))], look: [0.12, 1.45, 0],
          people: [{ me: true, x: 0.3, z: 0, expr: gone ? "pained" : "shock", look: gone ? 0 : -1, tilt: gone ? -1.5 : -7 * Math.max(0, 1 - t), headTilt: -5, talk: mouth(f, talk) }], sky: true };
      });
    }

    if (id === "cartel") {
      this.calle(bg, m);
      const c = robot(m); dyn(c.g); c.g.position.set(0.55, 0, 0.35); c.g.scale.setScalar(1.05);
      const card = dyn(new THREE.Group());
      card.add(mesh(new THREE.BoxGeometry(1.34, 0.82, 0.05), m.white));
      const blank = plane(1.26, 0.74, txt("c0", 640, 380, "#fffdf6", "#b9b2a4", ["__________"], 70, "Arial"), 0, 0, 0.032);
      const full = plane(1.26, 0.74, txt("c1", 640, 380, "#fffdf6", "#1c1b26", ["1 SOLA FRASE:", "qué vendes"], 82, "Arial Black, Arial", "#e8825c"), 0, 0, 0.034);
      card.add(blank, full);
      return done((f, t, sh_, talk) => {
        const cue = sh_.cue[0] ?? dur * 0.5, k = ss((t - 0.15) / 0.45);
        talkBounce(c, f, cTalk(talk));
        card.position.set(lerp(0.75, 0.38, k), lerp(0.55, 1.2, k) + (t > cue ? 0.07 * Math.sin(Math.min(1, (t - cue) / 0.25) * 3.14) : 0), 0.75);
        card.rotation.z = lerp(-0.5, -0.05, k); card.scale.setScalar(t > cue ? 0.98 : 0.86);
        full.visible = t >= cue; blank.visible = t < cue;
        c.armL.rotation.z = -0.55 * k;
        return { cam: [0.1, 1.85, lerp(7.2, 6.2, ss(t / dur))], look: [0, 1.35, 0],
          people: [{ me: true, x: -0.72, z: -0.1, expr: t > cue ? "smile" : "neutral", look: 0.8 }], sky: true };
      });
    }

    if (id === "sofa") {
      this.cuarto(bg, m, m.wall); this.cuadro(bg, m, -1.5, 2.6, m.teal); this.cuadro(bg, m, 1.55, 2.9, m.pink); this.planta(s, m, -1.9, -2.6);
      box(s, m.sofa, 0, 0.45, -0.5, 3.3, 0.55, 1.1); box(s, m.sofa, 0, 1.05, -1.15, 3.3, 1.15, 0.35);
      for (const x of [-1.8, 1.8]) box(s, m.sofa, x, 0.72, -0.5, 0.38, 0.8, 1.15);
      const cush = [-1.0, 0.05, 1.05].map((x) => { const g = dyn(mesh(new THREE.BoxGeometry(0.95, 0.24, 0.95), m.sofa2, x, 0.85, -0.45)); return g; });
      const ct = clockT();
      const clocks = Array.from({ length: 16 }, (_, i) => {
        const g = dyn(new THREE.Group()); const rim = new THREE.CylinderGeometry(0.24, 0.24, 0.1, 28); rim.rotateX(Math.PI / 2);
        g.add(mesh(rim, m.red)); const face = mesh(new THREE.CircleGeometry(0.21, 28), tex(ct), 0, 0, 0.056); face.layers.set(NOINK); g.add(face); g.scale.setScalar(0.6 + (i % 4) * 0.14); return g;
      });
      return done((f, t, _s, talk) => {
        clocks.forEach((c, i) => {
          const per = 1.7, u = (t + i * (per / 16)) % per, a = ((i * 0.618) % 1) * 2 - 1;
          const sd = i % 2 ? 1 : -1; c.position.set(sd * (0.62 + Math.abs(a) * 0.35 + 0.5 * u), 0.9 + (3.4 - (i % 3) * 0.45) * u - 1.8 * u * u, 0.1 + ((i % 5) - 2) * 0.2);
          c.rotation.set(0.2 * Math.sin(i), 0.4 * Math.sin(i * 3), a * 4 * u + i);
        });
        cush.forEach((c, i) => { c.position.y = 0.85 + (i === 1 ? 0.14 * ss(t / 0.35) + 0.04 * Math.sin(t * 5) : 0.04 * Math.sin(t * 4 + i)); c.rotation.z = i === 1 ? 0.35 * ss(t / 0.35) : 0; });
        return { cam: [-0.15, 2.05, lerp(7.0, 6.0, ss(t / dur))], look: [0, 1.5, -0.3],
          people: [{ me: true, x: -0.05, z: -0.82, y: 0.16, expr: "nervous", tilt: 9 * Math.sin(t * 4.2), headTilt: 6 * Math.sin(t * 4.2), look: Math.sin(t * 3), talk: mouth(f, talk) }] };
      });
    }

    if (id === "celular") {
      this.cuarto(bg, m, m.wall2); this.cuadro(bg, m, -1.6, 2.9, m.yellow); this.planta(s, m, 2.1, -2.4);
      box(s, m.sofa, 0.2, 0.4, -1.5, 3.4, 0.55, 1.0); box(s, m.sofa, 0.2, 0.95, -2.1, 3.4, 1.1, 0.35);
      const ph = dyn(new THREE.Group()); ph.add(mesh(new THREE.BoxGeometry(1.5, 2.75, 0.14), m.dark));
      const ft = feedT().clone(); ft.wrapT = THREE.RepeatWrapping; ft.repeat.set(1, 0.72); ft.needsUpdate = true;
      const scr = plane(1.36, 2.58, ft, 0, 0, 0.085); ph.add(scr);
      const c = robot(m); dyn(c.g); c.g.position.set(-0.6, 0, 0.7); c.g.scale.setScalar(1.0);
      return done((f, t, _s, talk) => {
        const k = ss(t / 0.5);
        ph.position.set(0.5, lerp(0.9, 1.78, k), -1.05); ph.scale.setScalar(lerp(0.35, 1, k)); ph.rotation.z = -0.07 + 0.02 * Math.sin(t * 2);
        ft.offset.y = 1 - ((Math.floor(t / 0.45) + ss((t % 0.45) / 0.18)) * 0.25) % 1;
        talkBounce(c, f, cTalk(talk)); c.g.rotation.y = 0.35; c.armR.rotation.z = 0.75 * ss((t - 0.25) / 0.3) + 0.08 * Math.sin(t * 7);
        return { cam: [0, 2.2, lerp(7.8, 7.0, ss(t / dur))], look: [0, 1.75, -0.4], people: [] };
      });
    }

    if (id === "lupa") {
      this.cuarto(bg, m, m.wall3); this.cuadro(bg, m, 1.6, 3.0, m.yellow); this.planta(s, m, -2.0, -2.5);
      const lens = dyn(new THREE.Group());
      lens.add(mesh(new THREE.TorusGeometry(0.62, 0.09, 16, 48), m.dark));
      const eyeD = mesh(new THREE.CircleGeometry(0.6, 48), tex(ojoT()), 0, 0, 0.01); eyeD.layers.set(NOINK); lens.add(eyeD);
      const lid = mesh(new THREE.PlaneGeometry(1, 0.62), new THREE.MeshBasicMaterial({ color: "#e0b290" }), 0, 0, 0.02); lid.layers.set(NOINK); lens.add(lid);
      const handle = mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.95, 16), m.wood, -0.72, -0.78, 0); handle.rotation.z = -0.75; lens.add(handle);
      return done((f, t, _s, talk) => {
        const k = ss((t - 0.05) / 0.4);
        lens.position.set(lerp(-1.6, 0.12, k) + 0.07 * Math.sin(t * 2.4), lerp(0.7, 1.83, k) + 0.04 * Math.sin(t * 3.1), 0.6);
        const bl = (t % 0.9) > 0.78; lid.visible = false && bl; lid.scale.set(0.8, 1.2, 1);
        return { cam: [0, 1.85, lerp(6.2, 4.9, ss(t / dur))], look: [0, 1.52, 0],
          people: [{ me: true, x: 0.1, z: -0.1, expr: "nervous", look: Math.sin(t * 2.2), talk: mouth(f, talk) }] };
      });
    }

    if (id === "bolsa" || id === "levanta") {
      this.cuarto(bg, m, m.wall2);
      box(s, m.white, 0, 0.55, -2.9, 2.4, 1.1, 0.7);
      box(s, m.dark, 0, 2.55, -3.95, 2.1, 2.2, 0.08); box(bg, m.glass, 0, 2.55, -3.9, 1.9, 2.0, 0.04);
      for (const x of [-1.2, 1.2]) for (const y of [1.8, 2.55, 3.3]) dyn(mesh(new THREE.SphereGeometry(0.11, 12, 10), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 2.0, 1.5) }), x, y, -3.8));
      this.planta(s, m, 1.9, -2.3);
      const bag = dyn(new THREE.Group());
      bag.add(mesh(new THREE.BoxGeometry(0.74, 0.84, 0.3), lam("bolsac29", () => ({ color: "#c99a62" }))));
      bag.add(plane(0.72, 0.82, bagT(), 0, 0, 0.16));
      const lift = id === "levanta";
      const c = robot(m); if (lift) { dyn(c.g); c.g.scale.setScalar(1.1); }
      const headY = 1.62;
      return done((f, t, sh_, talk) => {
        if (!lift) {
          const cue = sh_.cue[0] ?? 0.7, k = clamp((t - cue + 0.3) / 0.3);
          bag.position.set(0, lerp(3.9, headY, k * k), 0.35); bag.rotation.z = (1 - k) * 0.5 + (k === 1 ? 0.04 * Math.sin((t - cue) * 9) * Math.max(0, 1 - (t - cue)) : 0);
          return { cam: [0, 1.85, lerp(5.8, 4.7, ss(t / dur))], look: [0, 1.4, 0],
            people: [{ me: true, x: 0, z: 0, expr: k < 1 ? "nervous" : "pained", tilt: 2 * Math.sin(t * 2), talk: k < 0.8 ? mouth(f, talk) : 0 }] };
        }
        const up = ss((t - 0.35) / 0.55), jump = ss(t / 0.35);
        c.g.position.set(lerp(1.5, 0.58, jump), lerp(0, 0.62, up) + 0.45 * Math.sin(jump * 3.14), 0.45);
        talkBounce(c, f, cTalk(talk)); c.armL.rotation.z = -0.65 * jump;
        bag.position.set(lerp(0, 0.28, up), headY + 0.92 * up, 0.35); bag.rotation.z = 0.5 * up;
        return { cam: [0.1, 2.35, lerp(7.2, 6.4, ss(t / dur))], look: [0.1, 1.85, 0],
          people: [{ me: true, x: -0.15, z: 0, expr: up < 0.35 ? "pained" : up < 0.9 ? "shock" : "smile", look: 0.8 }] };
      });
    }

    if (id === "mostrador") {
      this.cuarto(bg, m, m.wall3);
      box(s, m.wood, 0, 0.62, 0.45, 3.0, 1.0, 0.65); box(s, m.steel, 0, 1.15, 0.45, 3.15, 0.09, 0.78);
      for (const x of [-1.25, -0.75, 0.9]) box(s, x < 0 ? m.pink : m.teal, x, 1.38, 0.45, 0.36, 0.36, 0.36);
      this.cuadro(bg, m, -1.45, 3.0, m.wall2);
      const wt = webT();
      const w1 = dyn(plane(1.7, 1.7, wt, -1.05, 3.05, -0.2, true));
      const w2 = dyn(plane(1.5, 1.5, wt, 1.15, 3.1, -0.15, true)); w2.rotation.z = -Math.PI / 2;
      const w3 = dyn(plane(1.25, 1.1, wt, -0.55, 1.75, 0.9, true)); const w4 = dyn(plane(1.25, 1.1, wt, 0.62, 1.75, 0.9, true)); w4.rotation.y = Math.PI;
      const spider = dyn(new THREE.Group()); spider.add(mesh(new THREE.SphereGeometry(0.13, 14, 10), m.dark));
      for (let i = 0; i < 8; i++) { const l = mesh(new THREE.BoxGeometry(0.2, 0.025, 0.025), m.dark, (i < 4 ? -1 : 1) * 0.18, ((i % 4) - 1.5) * 0.07, 0); l.rotation.z = (i < 4 ? 1 : -1) * ((i % 4) - 1.5) * 0.35; spider.add(l); }
      const thread = dyn(mesh(new THREE.BoxGeometry(0.012, 3, 0.012), m.white));
      const hook = sh.cue.length > 1; // gancho C: se levanta y rompe la telaraña
      return done((f, t, _s, talk) => {
        const sy = 2.85 - 0.8 * ss(t / 1.4) + 0.06 * Math.sin(t * 5);
        spider.position.set(0.95, sy, 0.2); thread.position.set(0.95, sy + 1.55, 0.2);
        const br = hook ? ss((t - 0.05) / 0.4) : 0;
        w3.position.set(-0.55 - 0.9 * br, 1.75 - 0.5 * br, 0.9); w3.rotation.z = 0.7 * br;
        w4.position.set(0.62 + 0.9 * br, 1.75 - 0.5 * br, 0.9); w4.rotation.z = 0.7 * br;
        w3.visible = w4.visible = hook;
        w1.scale.setScalar(1 + 0.025 * Math.sin(t * 2)); w2.scale.setScalar(1 + 0.025 * Math.cos(t * 2.3));
        return { cam: [0.1, 2.1, lerp(6.4, 5.4, ss(t / dur))], look: [0, 1.75, 0],
          people: [{ me: true, x: -0.05, z: -0.15, y: hook ? lerp(-0.2, 0.42, br) : 0.38, expr: hook && t < 0.5 ? "shock" : "relief", look: Math.sin(t * 1.6), headTilt: 5 * Math.sin(t * 1.7), talk: mouth(f, talk) }] };
      });
    }

    if (id === "fuera" || id === "remate") {
      const fin = id === "remate";
      this.calle(bg, m);
      // local
      box(s, m.wall, 0.0, 1.6, -2.2, 3.6, 3.2, 0.3); box(s, m.dark, 0, 1.55, -2.02, 2.7, 1.9, 0.08); box(s, m.glass, 0, 1.55, -1.98, 2.5, 1.7, 0.04);
      for (let i = 0; i < 10; i++) box(s, i % 2 ? m.red : m.white, -1.71 + i * 0.38, 2.95, -1.7, 0.38, 0.14, 1.0);
      box(s, m.wood, 0, 0.55, -1.7, 2.9, 0.9, 0.4);
      const letrero = dyn(plane(2.6, 0.72, txt("let29", 1024, 284, "#fff6dc", "#c8312a", ["PASTELES POR ENCARGO"], 90, "Arial Black, Arial", "#c8312a"), 0, 3.55, -1.7));
      const clip = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0);
      (letrero.material as THREE.MeshBasicMaterial).clippingPlanes = [clip];
      // pasteles
      for (const x of [-0.9, 0, 0.9]) { s.add(new THREE.CylinderGeometry(0.25, 0.27, 0.24, 24), m.pink, T(x, 1.13, -1.65)); s.add(new THREE.CylinderGeometry(0.18, 0.2, 0.18, 24), m.white, T(x, 1.34, -1.65)); s.add(new THREE.SphereGeometry(0.05, 10, 8), m.red, T(x, 1.47, -1.65)); }
      const bus = dyn(new THREE.Group()), b = new Batch();
      box(b, m.yellow, 0, 1.55, 0, 5.2, 2.35, 1.2); box(b, m.red, 0, 0.62, 0.02, 5.25, 0.28, 1.22);
      for (let i = -1; i <= 1; i++) box(b, m.glass, i * 1.4, 1.98, 0.62, 1.1, 0.74, 0.04);
      for (const x of [-1.7, 1.7]) { const w = new THREE.CylinderGeometry(0.45, 0.45, 0.26, 24); w.rotateX(Math.PI / 2); b.add(w, m.dark, T(x, 0.45, 0.55)); }
      b.build(bus, false);
      bus.add(plane(3.7, 0.62, txt("insp29", 1024, 160, "#1c1b26", "#ffe14d", ["INSPIRACIÓN"], 128, "Arial Black, Arial"), 0, 1.05, 0.64));
      return done((f, t, sh_, talk) => {
        if (!fin) { // sin letrero y la gente pasa de largo
          letrero.visible = false; bus.visible = false;
          const ppl: P[] = [
            { me: true, x: 0, z: -1.25, y: 0, expr: "pained", look: Math.sin(t * 2.5) },
            ...[0, 1, 2].map((i): P => ({ o: GENTE[i], x: ((i % 2 ? -1 : 1) * (2.3 - ((t * 1.35 + i * 1.45) % 4.6))), z: 0.5 + i * 0.55, expr: "whistle", mode: "stroll", phase: (t * 1.7 + i * 0.3) % 1, seed: i + 7, look: i % 2 ? -1 : 1 })),
          ];
          return { cam: [lerp(-0.5, 0.4, t / dur), 2.25, lerp(8.8, 7.8, ss(t / dur))], look: [0, 1.65, -0.8], people: ppl, sky: true };
        }
        const wr = clamp((t - 0.15) / 1.0); letrero.visible = true; clip.constant = -1.35 + 2.7 * wr;
        const stop = 1.55, walk = clamp(t / stop), bt = (sh_.cue[0] ?? dur - 1.4);
        const bx = lerp(4.2, 0.12, ss((t - bt) / 0.6)); bus.visible = t >= bt; bus.position.set(bx, 0, 1.5); bus.scale.setScalar(0.4);
        const hop = t > stop && t < stop + 0.3 ? 0.14 * Math.sin(((t - stop) / 0.3) * 3.14) : 0;
        return { cam: [0.15, 2.2, lerp(7.6, 6.6, ss(t / dur))], look: [0.05, 1.75, -0.8], sky: true,
          people: [
            { me: true, x: -0.72, z: -0.1, expr: t > stop ? "grin" : "smile", look: 1, talk: 0, wave: t > stop + 0.2 ? Math.sin(t * 9) : undefined },
            { o: GENTE[1], x: lerp(2.7, 0.75, walk), z: 0.35, y: hop, expr: t > stop ? "grin" : "neutral", mode: walk < 1 ? "stroll" : "stand", phase: (t * 1.8) % 1, look: -1, seed: 9 },
          ] };
      });
    }

    // "trato": primer plano de ella + el robot + trípode
    this.cuarto(bg, m, m.wall); this.cuadro(bg, m, -1.35, 2.75, m.teal); this.planta(s, m, 1.8, -2.5);
    box(s, m.wood, 0, 0.5, -1.9, 2.8, 0.14, 0.7); for (const x of [-1.25, 1.25]) box(s, m.dark, x, 0.24, -1.9, 0.1, 0.46, 0.5);
    const c = robot(m); dyn(c.g); c.g.scale.setScalar(0.95);
    const trip = dyn(new THREE.Group());
    for (const [dx, rz] of [[-0.22, -0.28], [0.22, 0.28], [0, 0]]) { const l = mesh(new THREE.CylinderGeometry(0.022, 0.022, 1.15, 8), m.dark, dx, 0.55, dx === 0 ? -0.15 : 0); l.rotation.z = rz as number; trip.add(l); }
    trip.add(mesh(new THREE.BoxGeometry(0.4, 0.72, 0.07), m.dark, 0, 1.42, 0));
    const rec = mesh(new THREE.CircleGeometry(0.06, 20), new THREE.MeshBasicMaterial({ color: "#ff2b2b" }), 0.0, 1.65, 0.045); rec.layers.set(NOINK); trip.add(rec);
    return done((f, t, sh_, talk) => {
      const cue = sh_.cue[0] ?? dur * 0.5, second = t >= cue, k = ss((t - cue) / 0.35);
      c.g.position.set(lerp(2.3, 0.62, k), 0.45 * Math.sin(k * 3.14), 0.4); talkBounce(c, f, cTalk(talk)); c.g.rotation.y = -0.25;
      trip.position.set(lerp(-2.4, -0.68, k), 0, 0.55); trip.rotation.y = 0.5; rec.visible = second && f % 24 < 16;
      return { cam: [0, 1.85, second ? lerp(6.7, 6.0, ss((t - cue) / (dur - cue))) : lerp(4.2, 3.6, ss(t / cue))], look: [0, second ? 1.35 : 1.55, 0],
        people: [{ me: true, x: -0.05, z: 0, expr: second ? (t > cue + 0.5 ? "grin" : "smile") : "pained", headTilt: second ? 0 : -7, talk: mouth(f, talk), look: second ? 0.5 : 0 }] };
    });
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const L = LIGHTS.day, K = LOOK.day, t = f / FPS, talk = this.shot.talk[f] === "1" ? 1 : 0;
    const fr = this.set.up(f, t, this.shot, talk);
    cam.position.set(...fr.cam); cam.up.set(0, 1, 0); cam.lookAt(...fr.look);
    cam.fov = fr.fov ?? 36; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...fr.look);
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = 14;
    this.sun.position.copy(focus).addScaledVector(this.sunDir, 120); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 300; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position); scene.background = null;

    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const sx = this.sunDir.dot(right), light = Math.round(Math.atan2(-this.sunDir.y, sx) / (Math.PI / 4)) * (Math.PI / 4);
    let ai = 0, fi = 0;
    const used: Actor[] = [], fused: Fx[] = [];
    for (const w of fr.people) {
      const o = w.o ?? TU, d = cam.position.distanceTo(V(w.x, 1.2, w.z));
      const [cw, ch, k] = tier(d);
      const fo: FrontOpts = { expr: w.expr, mode: w.mode ?? "stand", look: Math.round((w.look ?? 0) * 4) / 4, blink: f % 89 < 4 ? 1 : 0, light, seed: w.seed ?? 4,
        phase: Math.round((w.phase ?? 0) * 24) / 24, tilt: Math.round((w.tilt ?? 0) * 2) / 2, headTilt: Math.round((w.headTilt ?? 0) * 2) / 2, talk: w.talk ?? 0,
        wave: w.wave === undefined ? undefined : Math.round(w.wave * 6) / 6 };
      const a = this.actor(ai++);
      a.r = this.pool.req(`F|${JSON.stringify(fo)}|${o.jacket}|${w.me ? 1 : 0}`, cw, ch, k, (p: Pen) => (w.me ? drawMe(p, o, fo) : bodyFront(p, o, fo)));
      a.mesh.visible = true; a.mesh.position.set(w.x, 0.03 + (w.y ?? 0), w.z);
      a.mesh.rotation.set(0, Math.atan2(cam.position.x - w.x, cam.position.z - w.z), 0); a.mesh.scale.set(1, 1, 1);
      a.mesh.castShadow = false; used.push(a);
      const ef = this.fx(fi++);
      ef.r = this.pool.req("blob|contact|#33354f", 128, 128, 1, (p: Pen) => fxContact(p, "#33354f"));
      ef.use(false); ef.mesh.visible = true; ef.mesh.position.set(w.x, 0.05, w.z); ef.mesh.rotation.set(-Math.PI / 2, 0, 0); ef.mesh.scale.set(0.8, 0.5, 1);
      fused.push(ef);
    }
    for (let i = ai; i < this.actors.length; i++) this.actors[i].mesh.visible = false;
    for (let i = fi; i < this.fxs.length; i++) this.fxs[i].mesh.visible = false;
    this.pool.flush();
    for (const a of used) a.bind();
    for (const x of fused) x.bind();
    return { focus, cInf: fr.cInf ?? 5 };
  }
}
