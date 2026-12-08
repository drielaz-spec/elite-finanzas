// ESCENA «FONDA» (las batidoras, 1954): estacionamiento -> un vendedor se asusta -> la cámara entra por la
// ventana -> fila de 8 batidoras. Una sola toma continua. Usa el look del motor (tinta, two-tone, tarjetas de
// personaje, desenfoque, grade) desde ../../motor; el mundo y la cámara son de esta escena. Cópiala para hacer las tuyas.
import * as THREE from "three";
import { Batch, boxGeo, V, lam, quad } from "../../motor/build";
import { ctex, rep } from "../../motor/paint";
import { twoTone, TONE, CHAR, untone } from "../../motor/shade";
import { LIGHTS, LOOK } from "../../motor/lights";
import { NOINK } from "../../motor/ink";
import { Actor, Fx, Pool } from "../../motor/cast";
import { Pen, bodyFront, fxContact, Outfit, Expr, FrontOpts } from "../../motor/toon";

export const FPS = 30;
export const TOTAL = 285;
type V3 = [number, number, number];

// ---------------- cámara: llaves con smootherstep (la ref planea 18-40 f, cada pausa "respira") ----------------
const ss = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * t * (t * (t * 6 - 15) + 10); };
type Key = { f: number; pos: V3; look: V3; fov: number; cInf: number };
// la toma: plano medio de Kroc -> se acerca a su cara (susto) -> sube y rodea -> entra por la ventana -> recorre la fila
const KEYS: Key[] = [
  { f: 0, pos: [2.6, 1.45, 9.8], look: [0.9, 1.35, 2.2], fov: 34, cInf: 10 },
  { f: 70, pos: [1.55, 1.55, 5.4], look: [1.05, 1.62, 2.4], fov: 32, cInf: 13 },
  { f: 95, pos: [1.5, 1.58, 5.15], look: [1.05, 1.64, 2.4], fov: 32, cInf: 13 },
  { f: 150, pos: [3.4, 2.3, 0.4], look: [0.4, 1.7, -9], fov: 36, cInf: 6 },
  { f: 192, pos: [0.3, 1.85, -7.4], look: [0.0, 1.45, -13.2], fov: 40, cInf: 4 },
  { f: 222, pos: [-3.9, 1.75, -10.2], look: [0.2, 1.15, -13.4], fov: 42, cInf: 12 },
  { f: 285, pos: [-0.2, 1.62, -10.5], look: [2.3, 1.4, -13.4], fov: 38, cInf: 14 },
];
const lerp3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const camAt = (f: number) => {
  let i = 0;
  while (i < KEYS.length - 2 && f >= KEYS[i + 1].f) i++;
  const a = KEYS[i], b = KEYS[i + 1], t = ss((f - a.f) / (b.f - a.f));
  // "creep": nunca quieta (deriva mínima continua)
  const cr = 0.004 * Math.sin(f * 0.07);
  const pos = lerp3(a.pos, b.pos, t);
  return { pos: [pos[0] + cr, pos[1] + cr * 0.5, pos[2]] as V3, look: lerp3(a.look, b.look, t), fov: a.fov + (b.fov - a.fov) * t, cInf: a.cInf + (b.cInf - a.cInf) * t };
};

// ---------------- texturas pintadas ----------------
const asphalt = () => ctex("asfalto", 512, 512, (g, r) => {
  g.fillStyle = "#6c6f78"; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 2600; i++) { g.fillStyle = r() < 0.5 ? "rgba(40,40,52,0.18)" : "rgba(200,200,210,0.12)"; g.fillRect(r() * 512, r() * 512, 2 + r() * 3, 2 + r() * 3); }
  for (let i = 0; i < 5; i++) { g.strokeStyle = "rgba(30,30,40,0.35)"; g.lineWidth = 2; g.beginPath(); let x = r() * 512, y = r() * 512; g.moveTo(x, y); for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 80; y += r() * 50; g.lineTo(x, y); } g.stroke(); }
});
const lines = () => ctex("rayas", 64, 512, (g) => { g.clearRect(0, 0, 64, 512); g.fillStyle = "#f3efe2"; g.fillRect(20, 0, 24, 512); });
const tiles = () => ctex("azulejo", 256, 256, (g) => {
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = (x + y) % 2 ? "#d8402f" : "#f4efe4"; g.fillRect(x * 32, y * 32, 32, 32); }
  g.strokeStyle = "rgba(60,30,30,0.45)"; g.lineWidth = 2; for (let k = 0; k <= 8; k++) { g.beginPath(); g.moveTo(k * 32, 0); g.lineTo(k * 32, 256); g.moveTo(0, k * 32); g.lineTo(256, k * 32); g.stroke(); }
});
const floor = () => ctex("piso", 256, 256, (g) => {
  for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? "#2e2c36" : "#efe8d8"; g.fillRect(x * 64, y * 64, 64, 64); }
});
const plaster = (key: string, base: string) => ctex(key, 256, 256, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "0,0,0" : "255,255,255"},0.05)`; g.fillRect(r() * 256, r() * 256, 4 + r() * 10, 2 + r() * 6); }
});
const grassT = () => ctex("pasto54", 256, 256, (g, r) => {
  g.fillStyle = "#6aa84c"; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 900; i++) { g.strokeStyle = r() < 0.5 ? "#5a9a40" : "#7fbc5c"; g.lineWidth = 1.5; const x = r() * 256, y = r() * 256; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 4, y - 6 - r() * 6); g.stroke(); }
});
const signT = () => ctex("letrero", 1024, 384, (g) => {
  g.fillStyle = "#c8312a"; g.fillRect(0, 0, 1024, 384);
  g.fillStyle = "#f6e7b8"; g.fillRect(18, 18, 988, 348);
  g.fillStyle = "#c8312a"; g.fillRect(34, 34, 956, 316);
  g.fillStyle = "#fff6dc"; g.font = "bold 150px Georgia, serif"; g.textAlign = "center"; g.textBaseline = "middle";
  g.fillText("HAMBURGERS", 512, 150);
  g.fillStyle = "#ffd45a"; g.font = "bold 110px Georgia, serif"; g.fillText("15¢", 512, 285);
});
const menuT = () => ctex("menu", 512, 256, (g) => {
  g.fillStyle = "#1f2a3a"; g.fillRect(0, 0, 512, 256);
  g.fillStyle = "#f4efe0"; g.font = "bold 44px Georgia, serif"; g.textAlign = "left";
  ["HAMBURGER .15", "CHEESEBURGER .19", "FRIES .10", "SHAKE .20"].forEach((s, i) => g.fillText(s, 30, 58 + i * 56));
});

const wood = () => ctex("madera54", 512, 512, (g, r) => {
  const cols = ["#9a5a32", "#8c4f2a", "#a6643a", "#93552f"];
  for (let i = 0; i < 8; i++) {
    g.fillStyle = cols[i % 4]; g.fillRect(i * 64, 0, 64, 512);
    for (let k = 0; k < 26; k++) { g.strokeStyle = `rgba(${r() < 0.5 ? "60,30,15" : "190,120,70"},${0.18 + r() * 0.2})`; g.lineWidth = 1 + r() * 2;
      const x = i * 64 + 4 + r() * 56; g.beginPath(); g.moveTo(x, 0); g.bezierCurveTo(x + (r() - 0.5) * 14, 170, x + (r() - 0.5) * 14, 340, x + (r() - 0.5) * 8, 512); g.stroke(); }
    g.fillStyle = "rgba(35,18,10,0.85)"; g.fillRect(i * 64, 0, 3, 512);
  }
});
const wallTile = () => ctex("azulejopared", 256, 256, (g, r) => {
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = jitc(r, "#f6d77c"); g.fillRect(x * 32, y * 32, 32, 32); }
  g.strokeStyle = "rgba(150,110,40,0.55)"; g.lineWidth = 2; for (let k = 0; k <= 8; k++) { g.beginPath(); g.moveTo(k * 32, 0); g.lineTo(k * 32, 256); g.moveTo(0, k * 32); g.lineTo(256, k * 32); g.stroke(); }
});
const awningT = () => ctex("toldo", 256, 128, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#d8402f" : "#fbf6ea"; g.fillRect(i * 32, 0, 32, 128); }
  g.fillStyle = "rgba(0,0,0,0.12)"; g.fillRect(0, 110, 256, 18); });
const jitc = (r: () => number, hex: string) => { const c = new THREE.Color(hex); const k = 0.93 + r() * 0.12; return "#" + c.multiplyScalar(k).getHexString(); };
const cupT = () => ctex("vasopapel", 128, 128, (g) => { for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#d8402f" : "#fbf6ea"; g.fillRect(i * 16, 0, 16, 128); } });
const bagT = () => ctex("bolsa", 128, 128, (g, r) => { g.fillStyle = "#c99a62"; g.fillRect(0, 0, 128, 128); for (let i = 0; i < 60; i++) { g.fillStyle = "rgba(90,60,30,0.15)"; g.fillRect(r() * 128, r() * 128, 6, 2); } g.fillStyle = "#b5854f"; g.fillRect(0, 0, 128, 14); });

// ---------------- personajes ----------------
const KROC: Outfit = { jacket: "#3f4d6e", pants: "#37405a", boots: "#2c2420", hat: "fedora", cap: "#5b4a3c", buttons: "#d9dde0", tie: "#c8312a" };
const COOK: Outfit = { jacket: "#f4f2ec", pants: "#3b3f52", boots: "#2c2420", hat: "paper", buttons: "#c9ccd2" };
type Who = { o: Outfit; x: number; z: number; seed: number; expr: (f: number) => Expr; look?: (f: number) => number; mode?: FrontOpts["mode"]; phase?: (f: number) => number };
const krocExpr = (f: number): Expr => (f < 52 ? "neutral" : f < 58 ? "nervous" : f < 150 ? "shock" : "grin");
const CAST: Who[] = [
  { o: KROC, x: 1.05, z: 2.4, seed: 3, expr: krocExpr, look: (f) => (f < 52 ? 0 : -0.6) },
  { o: COOK, x: -2.6, z: -9.9, seed: 5, expr: () => "whistle", mode: "stand" },
  { o: COOK, x: -5.7, z: -12.5, seed: 2, expr: () => "grin", mode: "stand" },
  { o: { ...COOK, skin: "#f5c9a0" }, x: 2.4, z: -12.75, seed: 6, expr: () => "laugh", mode: "stand" },
];
// resolución del dibujo según distancia (como la skill)
const tier = (d: number): [number, number, number] => (d < 3.2 ? [1800, 3000, 3.0] : d < 6.5 ? [1080, 1800, 1.8] : [480, 800, 0.8]);

// ---------------- mundo ----------------
export class Mundo {
  root = new THREE.Group();
  private pool = new Pool();
  private actors: Actor[] = [];
  private fxs: Fx[] = [];
  private sun: THREE.DirectionalLight; private hemi: THREE.HemisphereLight;
  private skyMat: THREE.ShaderMaterial; private sky: THREE.Mesh;
  private fog = new THREE.Fog("#b8d0ec", 25, 300);
  private cups: { m: THREE.Object3D; x: number; k: number }[] = [];
  private sunDir = new THREE.Vector3(0.55, 0.72, 0.42).normalize();

  constructor() {
    const R = this.root;
    // cielo: mismo shader de 5 paradas que la skill
    this.skyMat = new THREE.ShaderMaterial({
      uniforms: { c0: { value: new THREE.Color() }, c1: { value: new THREE.Color() }, c2: { value: new THREE.Color() }, c3: { value: new THREE.Color() }, c4: { value: new THREE.Color() }, e: { value: new THREE.Vector4() } },
      vertexShader: "varying vec3 vP; void main(){ vP = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
      fragmentShader: `uniform vec3 c0, c1, c2, c3, c4; uniform vec4 e; varying vec3 vP;
        void main(){ float el = asin(clamp(normalize(vP).y, -1.0, 1.0));
          vec3 c = mix(c0, c1, smoothstep(0.0, e.x, el)); c = mix(c, c2, smoothstep(e.x, e.y, el));
          c = mix(c, c3, smoothstep(e.y, e.z, el)); c = mix(c, c4, smoothstep(e.z, e.w, el)); gl_FragColor = vec4(c, 1.0); }`,
      side: THREE.BackSide, depthWrite: false, fog: false,
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(1100, 48, 24), this.skyMat);
    this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.sky.layers.set(NOINK); R.add(this.sky);
    this.hemi = new THREE.HemisphereLight("#dcecff", "#b49a78", 0.55);
    this.sun = new THREE.DirectionalLight("#fff3e0", 2.8);
    this.sun.castShadow = true; this.sun.shadow.mapSize.set(4096, 4096);
    R.add(this.hemi, this.sun, this.sun.target);

    const M = {
      asphalt: lam("asfalto", () => ({ map: rep(asphalt(), 10, 8) })),
      grass: lam("pasto54", () => ({ map: rep(grassT(), 40, 40) })),
      walk: lam("vereda", () => ({ color: "#d9d2c2" })),
      tiles: lam("azulejo", () => ({ map: tiles() })),
      white: lam("blanco", () => ({ map: plaster("estuco", "#f1ece0") })),
      cream: lam("crema", () => ({ map: plaster("crema", "#efe0b8") })),
      red: lam("rojo", () => ({ color: "#c8312a" })),
      floor: lam("piso", () => ({ map: rep(floor(), 6, 3) })),
      roof: new THREE.MeshBasicMaterial({ color: "#f1e6c8" }),
      steel: twoTone(new THREE.MeshPhongMaterial({ color: "#aeb4bc", specular: "#ffffff", shininess: 70 }), 0.2),
      mint: twoTone(new THREE.MeshPhongMaterial({ color: "#86cdb4", specular: "#e8fff6", shininess: 50 }), 0.2),
      shake: lam("malteada", () => ({ color: "#f3d9c4" })),
      carBody: twoTone(new THREE.MeshPhongMaterial({ color: "#5fb3c6", specular: "#ffffff", shininess: 60 }), 0.2),
      carTop: twoTone(new THREE.MeshPhongMaterial({ color: "#f4efe2", specular: "#ffffff", shininess: 60 }), 0.2),
      tire: lam("llanta", () => ({ color: "#2a2830" })),
      chrome: twoTone(new THREE.MeshPhongMaterial({ color: "#d9dde3", specular: "#ffffff", shininess: 90 }), 0.2),
      glassCar: lam("vidrioauto", () => ({ color: "#36506e" })),
      trunk: lam("tronco", () => ({ color: "#8a6a4a" })),
      palm: lam("palma", () => ({ color: "#4f9a46" })),
      hill: lam("cerro", () => ({ color: "#b8a882" })),
      pole: lam("poste", () => ({ color: "#c8312a" })),
      wood: lam("madera54", () => ({ map: wood() })),
      wtile: lam("azulejopared", () => ({ map: rep(wallTile(), 3, 1) })),
      cupM: lam("vasopapel", () => ({ map: cupT() })),
      bag: lam("bolsa", () => ({ map: bagT() })),
      ketchup: twoTone(new THREE.MeshPhongMaterial({ color: "#d22a20", specular: "#ffffff", shininess: 80 }), 0.2),
      mustard: twoTone(new THREE.MeshPhongMaterial({ color: "#f2c21b", specular: "#ffffff", shininess: 80 }), 0.2),
      glass: twoTone(new THREE.MeshPhongMaterial({ color: "#dfe9f0", specular: "#ffffff", shininess: 100 }), 0.2),
      pink: lam("rosa", () => ({ color: "#f4a6b8" })),
      cherry: lam("cereza", () => ({ color: "#c0182a" })),
      straw: lam("pajita", () => ({ color: "#ffffff" })),
      ceil: new THREE.MeshBasicMaterial({ color: "#efe3c4" }),
      awning: lam("toldo", () => ({ map: rep(awningT(), 6, 1) })),
    };

    // ---- suelo (proyecta y recibe sombra) ----
    const g = new Batch();
    g.add(quadUp(-200, 200, -200, 200, 0), M.grass);
    g.add(quadUp(-16, 16, -7.2, 24, 0.01), M.asphalt);
    g.add(quadUp(-7.6, 7.6, -8.4, -6.9, 0.03), M.walk);
    // rayas del estacionamiento
    const L = lam("rayas", () => ({ map: lines(), transparent: true, alphaTest: 0.5 }));
    for (const x of [-7.5, -4.5, 4.5, 7.5, 10.5]) g.add(quadUp(x - 0.08, x + 0.08, 3, 8, 0.02), L);
    // cerros lejanos (San Bernardino) y palmeras
    for (const [x, z, s] of [[-80, -160, 40], [-20, -190, 55], [50, -170, 45], [110, -150, 38]] as V3[]) {
      const c = new THREE.ConeGeometry(s * 1.6, s * 0.7, 6); g.add(c, M.hill, new THREE.Matrix4().makeTranslation(x, s * 0.35 - 2, z));
    }
    for (const [x, z] of [[-11, -10], [-13, -4], [12.5, -12], [16, 2], [-18, 6]] as [number, number][]) palm(g, M.trunk, M.palm, x, z);
    // auto de 1950
    car(g, M, -3.6, 0.0);
    // letrero en poste
    g.add(boxGeo(V(8.85, 0, -5.15), V(9.15, 6.2, -4.85)), M.pole);
    g.add(boxGeo(V(7.0, 5.0, -5.12), V(11.0, 6.5, -4.88)), lam("letrero", () => ({ map: signT() })));
    g.build(R, true);

    // ---- el puesto: no proyecta sombra adentro (lógica de dibujo animado: el interior se lee) ----
    const s = new Batch();
    const X0 = -6.5, X1 = 6.5, ZF = -8, ZB = -15, H = 3.2;
    s.add(quadUp(X0, X1, ZB, ZF, 0.04), M.floor);
    // zócalo de azulejos rojo/blanco al frente y costados
    s.add(boxGeo(V(X0, 0, ZF - 0.15), V(X1, 1.0, ZF), 0.5), M.tiles);
    for (const x of [X0, X1 - 0.15]) s.add(boxGeo(V(x, 0, ZB), V(x + 0.15, 1.0, ZF), 0.5), M.tiles);
    // vidrieras: solo marcos (la cámara las atraviesa); parantes lejos del centro
    for (const x of [X0, -4.8, -1.7, 1.7, 4.8, X1 - 0.12]) s.add(boxGeo(V(x, 1.0, ZF - 0.12), V(x + 0.12, 2.7, ZF)), M.white);
    for (const x of [X0, X1 - 0.12]) for (const z of [-10.5, -13]) s.add(boxGeo(V(x, 1.0, z), V(x + 0.12, 2.7, z + 0.12)), M.white);
    s.add(boxGeo(V(X0, 2.7, ZF - 0.15), V(X1, H, ZF)), M.white);
    for (const x of [X0, X1 - 0.15]) s.add(boxGeo(V(x, 2.7, ZB), V(x + 0.15, H, ZF)), M.white);
    const aw = quad(V(X0 - 0.3, 2.62, ZF + 1.1), V(X1 + 0.3, 2.62, ZF + 1.1), V(X1 + 0.3, 3.05, ZF - 0.05), V(X0 - 0.3, 3.05, ZF - 0.05));
    s.add(aw, M.awning);
    for (let i = 0; i < 26; i++) { const x = X0 - 0.3 + (i + 0.5) * ((X1 - X0 + 0.6) / 26); s.add(new THREE.CylinderGeometry(0.25, 0.25, 0.04, 12, 1, false, 0, Math.PI).rotateZ(Math.PI / 2).rotateY(Math.PI / 2), i % 2 ? M.awning : M.red, new THREE.Matrix4().makeTranslation(x, 2.62, ZF + 1.1)); }
    // banda roja bajo el techo
    s.add(boxGeo(V(X0 - 0.4, H - 0.05, ZF + 0.25), V(X1 + 0.4, H + 0.12, ZF + 0.4)), M.red);
    // pared del fondo + menú
    s.add(boxGeo(V(X0, 0, ZB - 0.15), V(X1, 1.5, ZB)), M.wood);
    s.add(boxGeo(V(X0, 1.5, ZB - 0.15), V(X1, H, ZB)), M.wtile);
    s.add(boxGeo(V(X0, 1.48, ZB), V(X1, 1.56, ZB + 0.03)), M.red);
    for (const x of [X0, X1 - 0.15]) s.add(boxGeo(V(x, 1.0, ZB), V(x + 0.15, 2.7, -12.8)), M.wtile);
    // cielorraso con plafones (brillan -> bloom)
    s.add(quad(V(X0, H - 0.02, ZF), V(X1, H - 0.02, ZF), V(X1, H - 0.02, ZB), V(X0, H - 0.02, ZB)), M.ceil);
    for (const x of [-4, 0, 4]) for (const z of [-10, -13]) {
      const lamp = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.06, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.4, 2.2, 1.8) }));
      lamp.position.set(x, H - 0.06, z); this.root.add(lamp);
    }
    // repisa sobre las batidoras: vasos de papel apilados y bolsas
    s.add(boxGeo(V(-6.2, 2.25, -14.85), V(6.2, 2.31, -14.45)), M.wood);
    for (let i = 0; i < 9; i++) {
      const x = -5.6 + i * 1.4;
      if (i % 3 === 1) { s.add(boxGeo(V(x - 0.18, 2.31, -14.8), V(x + 0.18, 2.75, -14.55)), M.bag); s.add(boxGeo(V(x + 0.22, 2.31, -14.8), V(x + 0.55, 2.66, -14.55)), M.bag); }
      else for (let k = 0; k < 3; k++) { const c = new THREE.CylinderGeometry(0.07, 0.055, 0.42 - k * 0.04, 16); s.add(c, M.cupM, new THREE.Matrix4().makeTranslation(x + k * 0.17, 2.52 - k * 0.02, -14.65)); }
    }
    // frente del mostrador del fondo en madera
    s.add(boxGeo(V(-5.9, 0.05, -13.22), V(5.9, 0.9, -13.19)), M.wood);
    s.add(quad(V(-1.6, 2.0, ZB + 0.01), V(1.6, 2.0, ZB + 0.01), V(1.6, 2.85, ZB + 0.01), V(-1.6, 2.85, ZB + 0.01)), lam("menu", () => ({ map: menuT() })));
    // techo inclinado con alero al frente
    const roofG = new THREE.BoxGeometry(14.2, 0.28, 9.2); roofG.rotateX(-0.08);
    s.add(roofG, M.roof, new THREE.Matrix4().makeTranslation(0, H + 0.35, -11.0));
    // mostrador del frente (acero) y mostrador del fondo (blanco + borde acero)
    s.add(boxGeo(V(-5.8, 0, -9.35), V(5.8, 0.95, -9.0)), M.white);
    s.add(boxGeo(V(-5.9, 0.95, -9.45), V(5.9, 1.02, -8.9)), M.steel);
    s.add(boxGeo(V(-5.9, 0, -13.85), V(5.9, 0.92, -13.2)), M.white);
    s.add(boxGeo(V(-6.0, 0.92, -13.9), V(6.0, 0.98, -13.1)), M.steel);
    for (const x of [-4.6, -1.2, 2.4, 5.0]) {
      s.add(new THREE.CylinderGeometry(0.045, 0.05, 0.22, 14), M.ketchup, new THREE.Matrix4().makeTranslation(x, 1.13, -9.15));
      s.add(new THREE.CylinderGeometry(0.045, 0.05, 0.22, 14), M.mustard, new THREE.Matrix4().makeTranslation(x + 0.14, 1.13, -9.15));
      s.add(boxGeo(V(x + 0.3, 1.02, -9.25), V(x + 0.52, 1.2, -9.08)), M.steel);
    }
    // bandeja con malteadas en primer plano (queda desenfocada, como el botón rojo de la referencia)
    s.add(new THREE.CylinderGeometry(0.42, 0.42, 0.05, 32), M.chrome, new THREE.Matrix4().makeTranslation(-0.9, 0.98, -11.45));
    s.add(new THREE.CylinderGeometry(0.04, 0.05, 0.96, 12), M.chrome, new THREE.Matrix4().makeTranslation(-0.9, 0.48, -11.45));
    s.add(new THREE.CylinderGeometry(0.25, 0.28, 0.04, 24), M.chrome, new THREE.Matrix4().makeTranslation(-0.9, 0.02, -11.45));
    for (const [dx, dz] of [[-1.3, -11.5], [-0.9, -11.35], [-0.5, -11.55]]) this.shakeGlass(s, M, dx, dz);
    // las 8 batidoras de 5 vasos (Multimixer)
    for (let i = 0; i < 8; i++) this.mixer(s, M, -4.2 + i * 1.2, -13.5);
    s.build(R, false);
    // vasos que vibran (objetos aparte: se animan por cuadro)
    for (const c of this.cups) R.add(c.m);
  }

  private mixer(b: Batch, M: Record<string, THREE.Material>, x: number, z: number) {
    const T = (px: number, py: number, pz: number) => new THREE.Matrix4().makeTranslation(px, py, pz);
    const Y = 0.98, S = 1.5;
    b.add(new THREE.CylinderGeometry(0.2 * S, 0.22 * S, 0.08 * S, 24), M.mint, T(x, Y + 0.04 * S, z - 0.1));
    b.add(new THREE.CylinderGeometry(0.05 * S, 0.06 * S, 0.5 * S, 16), M.mint, T(x, Y + 0.33 * S, z - 0.18));
    const head = new THREE.CylinderGeometry(0.27 * S, 0.27 * S, 0.16 * S, 28, 1, false, -Math.PI / 2, Math.PI);
    b.add(head, M.mint, T(x, Y + 0.62 * S, z - 0.12));
    b.add(new THREE.CylinderGeometry(0.06 * S, 0.06 * S, 0.06 * S, 12), M.chrome, T(x, Y + 0.73 * S, z - 0.12));
    for (let k = 0; k < 5; k++) {
      const a = -Math.PI / 2 + (k + 0.5) * (Math.PI / 5), cx = x + Math.sin(a) * 0.2 * S, cz = z - 0.12 + Math.cos(a) * 0.2 * S;
      b.add(new THREE.CylinderGeometry(0.008 * S, 0.008 * S, 0.22 * S, 6), M.chrome, T(cx, Y + 0.44 * S, cz));
      const cup = new THREE.Group();
      const cm = new THREE.Mesh(new THREE.CylinderGeometry(0.055 * S, 0.042 * S, 0.2 * S, 18, 1, true), M.steel);
      const top = new THREE.Mesh(new THREE.CircleGeometry(0.053 * S, 18).rotateX(-Math.PI / 2).translate(0, 0.08 * S, 0), M.shake);
      cup.add(cm, top);
      cup.position.set(cx, Y + 0.3 * S, cz);
      this.cups.push({ m: cup, x: cx, k: k + x * 3 });
    }
  }

  private shakeGlass(b: Batch, M: Record<string, THREE.Material>, x: number, z: number) {
    const T = (px: number, py: number, pz: number) => new THREE.Matrix4().makeTranslation(px, py, pz);
    b.add(new THREE.CylinderGeometry(0.075, 0.04, 0.28, 18), M.glass, T(x, 1.14, z));
    b.add(new THREE.CylinderGeometry(0.07, 0.045, 0.24, 18), M.pink, T(x, 1.13, z));
    b.add(new THREE.SphereGeometry(0.075, 16, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.straw, T(x, 1.27, z));
    b.add(new THREE.SphereGeometry(0.025, 10, 8), M.cherry, T(x, 1.35, z));
    const st = new THREE.CylinderGeometry(0.008, 0.008, 0.32, 6); st.rotateZ(0.25);
    b.add(st, M.cherry, T(x + 0.03, 1.42, z));
  }

  private actor(i: number) { while (this.actors.length <= i) this.actors.push(new Actor(this.root)); return this.actors[i]; }
  private fx(i: number) { while (this.fxs.length <= i) this.fxs.push(new Fx(this.root)); return this.fxs[i]; }

  update(f: number, cam: THREE.PerspectiveCamera, scene: THREE.Scene) {
    const L = LIGHTS.day, K = LOOK.day;
    const c = camAt(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look);
    cam.fov = c.fov; cam.near = 0.1; cam.far = 1500; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    cam.layers.enable(NOINK);
    const focus = V(...c.look);
    // sol fijo en el mundo, detrás-derecha de la cámara (frentes iluminados)
    this.hemi.color.set(L.sky); this.hemi.groundColor.set(L.ground); this.hemi.intensity = L.hemiI;
    this.sun.color.set(L.sunCol); this.sun.intensity = L.sunI;
    const Rr = 30;
    this.sun.position.copy(focus).addScaledVector(this.sunDir, 220); this.sun.target.position.copy(focus);
    const sc = this.sun.shadow.camera; sc.left = -Rr; sc.right = Rr; sc.top = Rr; sc.bottom = -Rr; sc.near = 20; sc.far = 480; sc.updateProjectionMatrix();
    this.sun.shadow.bias = L.bias; this.sun.shadow.normalBias = L.normalBias * (Rr / 12);
    TONE.uLitCol.value.set(...L.lit); TONE.uShadeCol.value.set(...L.shade); TONE.uShadeLift.value.set(...L.lift);
    TONE.uLambert.value = L.lambert; TONE.uSideK.value = L.sideK; TONE.uTerm.value = L.term; TONE.uBounce.value.set(...K.bounce); TONE.uSat.value = K.sat;
    CHAR.uCharTint.value.set(...L.charTint); CHAR.uCharShade.value = L.charShade; CHAR.uGrad.value = L.charGrad;
    CHAR.uBodyGrad.value = L.bodyGrad; CHAR.uSideTint.value.set(...L.sideTint);
    const su = this.skyMat.uniforms;
    K.sky.c.forEach((h, i) => untone(h, su["c" + i].value));
    const e = K.sky.e.map((deg) => THREE.MathUtils.degToRad(deg)); su.e.value.set(e[1], e[2], e[3], e[4]);
    this.sky.position.copy(cam.position);
    untone(L.fog, this.fog.color); this.fog.near = L.fogNear; this.fog.far = L.fogFar; scene.fog = this.fog; scene.background = null;

    // vasos: zumban (vibración chica, objetos, no texto)
    for (const cu of this.cups) { const j = 0.004 * Math.sin(f * 2.3 + cu.k * 1.7); cu.m.position.x = cu.x + j; cu.m.rotation.z = j * 2; }

    // personajes: tarjetas mirando a la cámara (solo giro en Y), con sombra de contacto
    const right = V(0, 0, 0).setFromMatrixColumn(cam.matrixWorld, 0);
    const sx = this.sunDir.dot(right), light = Math.round(Math.atan2(-this.sunDir.y, sx) / (Math.PI / 4)) * (Math.PI / 4);
    let ai = 0, fi = 0;
    const used: Actor[] = [], fused: Fx[] = [];
    for (const w of CAST) {
      const d = cam.position.distanceTo(V(w.x, 1.2, w.z));
      const [cw, ch, k] = tier(d);
      const blink = (f % 97) < 4 ? 1 : 0;
      const fo: FrontOpts = { expr: w.expr(f), mode: w.mode ?? "stand", look: w.look ? w.look(f) : 0, blink, light, seed: w.seed, phase: 0 };
      const a = this.actor(ai++);
      a.r = this.pool.req(`F|${w.seed}|${JSON.stringify(fo)}|${w.o.jacket}`, cw, ch, k, (p: Pen) => bodyFront(p, w.o, fo));
      a.mesh.visible = true; a.mesh.position.set(w.x, 0.03, w.z);
      a.mesh.rotation.set(0, Math.atan2(cam.position.x - w.x, cam.position.z - w.z), 0); a.mesh.scale.set(1, 1, 1);
      a.mesh.castShadow = false; used.push(a);
      const ef = this.fx(fi++);
      ef.r = this.pool.req("blob|contact|#33354f", 128, 128, 1, (p: Pen) => fxContact(p, "#33354f"));
      ef.use(false); ef.mesh.visible = true; ef.mesh.position.set(w.x, 0.05, w.z); ef.mesh.rotation.set(-Math.PI / 2, 0, 0); ef.mesh.scale.set(0.6, 0.42, 1);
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

// ---------------- piezas ----------------
function quadUp(x0: number, x1: number, z0: number, z1: number, y: number) {
  return quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / 20, (z1 - z0) / 20);
}
function palm(b: Batch, trunk: THREE.Material, leaf: THREE.Material, x: number, z: number) {
  const h = 7 + ((x * 7 + z) % 3);
  b.add(new THREE.CylinderGeometry(0.16, 0.26, h, 10), trunk, new THREE.Matrix4().makeTranslation(x, h / 2, z));
  for (let k = 0; k < 7; k++) {
    const fr = new THREE.ConeGeometry(0.35, 3.2, 5); fr.scale(1, 1, 0.25); fr.translate(0, 1.6, 0); fr.rotateZ(-1.15); fr.rotateY((k / 7) * Math.PI * 2);
    b.add(fr, leaf, new THREE.Matrix4().makeTranslation(x, h, z));
  }
}
function car(b: Batch, M: Record<string, THREE.Material>, x: number, z: number) {
  b.add(boxGeo(V(x - 2.5, 0.38, z - 0.95), V(x + 2.5, 1.0, z + 0.95)), M.carBody);
  b.add(boxGeo(V(x - 1.1, 1.0, z - 0.85), V(x + 1.2, 1.55, z + 0.85)), M.carTop);
  b.add(boxGeo(V(x - 1.0, 1.05, z + 0.86), V(x + 1.1, 1.48, z + 0.87)), M.glassCar);
  b.add(boxGeo(V(x - 2.6, 0.35, z - 0.98), V(x - 2.45, 0.55, z + 0.98)), M.chrome);
  b.add(boxGeo(V(x + 2.45, 0.35, z - 0.98), V(x + 2.6, 0.55, z + 0.98)), M.chrome);
  for (const dx of [-1.6, 1.6]) for (const dz of [-0.9, 0.9]) {
    const w = new THREE.CylinderGeometry(0.36, 0.36, 0.25, 20); w.rotateX(Math.PI / 2);
    b.add(w, M.tire, new THREE.Matrix4().makeTranslation(x + dx, 0.36, z + dz));
  }
}
