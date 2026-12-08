// ESCENA «COMISARÍA» (muñecos de palito en bucle): el policía, el vecino con el periódico y la floristería.
// Plano A = la florista detrás del mostrador -> barrido rápido a la derecha (plano B: el vecino en la puerta,
// asustado) -> barrido de vuelta -> plano A.
// TODO es periódico con período TOTAL: el cuadro TOTAL es idéntico al 0, así que el último empalma con el 0.
import * as THREE from "three";
import { Palito, Pose } from "./palito";

export const FPS = 30;
export const TOTAL = 90;
type V3 = [number, number, number];

// ---------------- cámara: llaves periódicas ----------------
const ss = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t * t * t * (t * (t * 6 - 15) + 10); };
const whip = (x: number) => { const t = Math.min(1, Math.max(0, x)); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
type Key = { f: number; pos: V3; look: V3; fov: number; ease?: "whip" };
const A0: Key = { f: 0, pos: [1.05, 2.1, 1.25], look: [-0.05, 1.12, -0.7], fov: 41 };
const KEYS: Key[] = [
  A0,
  { f: 32, pos: [0.95, 2.04, 1.05], look: [-0.05, 1.14, -0.7], fov: 40 },          // empuje lento (la ref nunca queda quieta)
  { f: 41, pos: [0.55, 1.62, 0.55], look: [2.75, 1.0, 0.35], fov: 42, ease: "whip" }, // barrido a la puerta
  { f: 66, pos: [0.7, 1.6, 0.52], look: [2.75, 1.02, 0.35], fov: 40 },           // empuje al vecino
  { f: 75, pos: [1.1, 2.06, 1.3], look: [-0.03, 1.1, -0.7], fov: 41.5, ease: "whip" }, // barrido de vuelta
  { ...A0, f: TOTAL },                                                              // asienta EXACTO en la pose del 0
];
const lerp3 = (a: V3, b: V3, t: number): V3 => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
export const camAt = (fr: number) => {
  const f = ((fr % TOTAL) + TOTAL) % TOTAL;
  let i = 0;
  while (i < KEYS.length - 2 && f >= KEYS[i + 1].f) i++;
  const a = KEYS[i], b = KEYS[i + 1], x = (f - a.f) / (b.f - a.f);
  const t = b.ease === "whip" ? whip(x) : ss(x);
  // la mirada barre en ángulo (no en línea recta) para que el barrido sea un paneo de verdad
  const la = lerp3(a.look, b.look, t), pos = lerp3(a.pos, b.pos, t);
  if (b.ease === "whip") {
    const ang = (p: V3, q: V3) => Math.atan2(q[0] - p[0], -(q[2] - p[2]));
    const y0 = ang(a.pos, a.look), y1 = ang(b.pos, b.look), y = y0 + (y1 - y0) * t;
    const d0 = Math.hypot(a.look[0] - a.pos[0], a.look[2] - a.pos[2]), d1 = Math.hypot(b.look[0] - b.pos[0], b.look[2] - b.pos[2]), d = d0 + (d1 - d0) * t;
    la[0] = pos[0] + Math.sin(y) * d; la[2] = pos[2] - Math.cos(y) * d;
  }
  return { pos, look: la, fov: a.fov + (b.fov - a.fov) * t };
};

// ---------------- texturas pintadas ----------------
const cache = new Map<string, THREE.CanvasTexture>();
const ctex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, r: () => number) => void, rx = 1, ry = 1) => {
  let t = cache.get(key);
  if (!t) {
    const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
    let s = key.length * 977 + 13; const r = () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
    draw(cv.getContext("2d")!, r);
    t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(rx, ry); cache.set(key, t);
  }
  return t;
};
// paleta medida (palettegen de la ref): 2b1f14 372e22 4b3e31 624d3a 745c48 877158 9e8f80 b78754 c5a882 d5bf9a ece1b8
const tablas = () => ctex("tablas", 512, 512, (g, r) => {
  const cols = ["#8a5a34", "#7d5130", "#95633a", "#835633"];
  for (let i = 0; i < 6; i++) { g.fillStyle = cols[i % 4]; g.fillRect(0, i * 86, 512, 86); g.fillStyle = "rgba(40,22,10,0.55)"; g.fillRect(0, i * 86, 512, 3);
    for (let k = 0; k < 10; k++) { g.strokeStyle = `rgba(60,30,12,${0.08 + r() * 0.1})`; g.lineWidth = 1 + r() * 2; const y = i * 86 + 8 + r() * 70; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(170, y + (r() - 0.5) * 8, 340, y + (r() - 0.5) * 8, 512, y); g.stroke(); } }
}, 4, 4);
const panel = () => ctex("panel", 512, 256, (g) => {
  g.fillStyle = "#6e4528"; g.fillRect(0, 0, 512, 256);
  for (let i = 0; i < 4; i++) { const x = 14 + i * 126; g.fillStyle = "#7d5030"; g.fillRect(x, 24, 108, 208); g.strokeStyle = "#4e2f1a"; g.lineWidth = 4; g.strokeRect(x, 24, 108, 208);
    g.strokeStyle = "rgba(255,220,170,0.18)"; g.lineWidth = 2; g.strokeRect(x + 6, 30, 96, 196); }
  g.fillStyle = "#5a361f"; g.fillRect(0, 0, 512, 12);
}, 3, 1);
const yeso = (key: string, base: string) => ctex(key, 256, 256, (g, r) => {
  g.fillStyle = base; g.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 300; i++) { g.fillStyle = `rgba(${r() < 0.5 ? "60,40,20" : "255,240,210"},0.05)`; g.fillRect(r() * 256, r() * 256, 6 + r() * 14, 3 + r() * 8); }
}, 3, 2);
const letrero = () => ctex("letrero", 512, 384, (g) => {
  g.fillStyle = "#efe4c8"; g.fillRect(0, 0, 512, 384); g.strokeStyle = "#3a2618"; g.lineWidth = 16; g.strokeRect(8, 8, 496, 368);
  g.fillStyle = "#b8412e"; g.fillRect(36, 40, 440, 84);
  g.fillStyle = "#fbf3e2"; g.font = "bold 62px Helvetica, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("CERRADO", 256, 84);
  g.fillStyle = "#2c2018"; g.font = "bold 50px Helvetica, Arial, sans-serif"; g.fillText("LOS SÁBADOS", 256, 196);
  g.font = "34px Helvetica, Arial, sans-serif"; g.fillText("— la dueña", 300, 290);
});
const pizarra = () => ctex("pizarra", 512, 320, (g) => {
  g.fillStyle = "#2f4a3c"; g.fillRect(0, 0, 512, 320); g.strokeStyle = "#6b4a2c"; g.lineWidth = 22; g.strokeRect(0, 0, 512, 320);
  g.fillStyle = "#e9e4d4"; g.font = "bold 46px Helvetica, Arial, sans-serif"; g.textAlign = "left";
  ["ROSAS", "TULIPANES", "GIRASOLES"].forEach((s, i) => g.fillText(s, 48, 92 + i * 76));
});
const puertaT = () => ctex("puerta", 256, 512, (g) => {
  g.fillStyle = "#4f6b5a"; g.fillRect(0, 0, 256, 512);
  g.fillStyle = "#a9c7d6"; g.fillRect(36, 40, 184, 200); g.strokeStyle = "#2e4034"; g.lineWidth = 10; g.strokeRect(36, 40, 184, 200);
  g.beginPath(); g.moveTo(128, 40); g.lineTo(128, 240); g.moveTo(36, 140); g.lineTo(220, 140); g.stroke();
  g.strokeRect(36, 280, 184, 190);
});

const L = (p: THREE.MeshLambertMaterialParameters) => new THREE.MeshLambertMaterial(p);

// ---------------- utilería de mano (origen = el puño; +y sale hacia arriba del puño) ----------------
export const rosa = () => {
  const g = new THREE.Group();
  const tallo = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.3, 6), L({ color: "#4d6b3a" })); tallo.position.y = 0.08; g.add(tallo);
  const flor = new THREE.Mesh(new THREE.SphereGeometry(0.045, 14, 10), L({ color: "#b8412e" })); flor.scale.y = 0.85; flor.position.y = 0.24; g.add(flor);
  const hoja = new THREE.Mesh(new THREE.SphereGeometry(0.03, 10, 6), L({ color: "#5f8a4a" })); hoja.scale.set(1.6, 0.4, 0.8); hoja.position.set(0.025, 0.13, 0); hoja.rotation.z = -0.5; g.add(hoja);
  return g;
};
export const periodico = () => {
  const t = ctex("periodico", 256, 360, (g, r) => {
    g.fillStyle = "#e6dcc2"; g.fillRect(0, 0, 256, 360);
    g.fillStyle = "#2c2018"; g.font = "bold 40px Georgia, serif"; g.textAlign = "center"; g.fillText("EL DIARIO", 128, 46);
    g.fillRect(14, 58, 228, 4); g.font = "bold 30px Helvetica, Arial, sans-serif"; g.fillText("¿CERRADO", 128, 100); g.fillText("LOS SÁBADOS?", 128, 134);
    g.fillStyle = "#9e8f80"; g.fillRect(18, 150, 100, 80);
    g.fillStyle = "rgba(44,32,24,0.55)"; for (let y = 156; y < 345; y += 11) { g.fillRect(130, y, 80 + r() * 30, 4); if (y > 240) g.fillRect(18, y, 90 + r() * 15, 4); }
  });
  const g = new THREE.Group();
  const hoja = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.28, 0.006), [L({ color: "#e6dcc2" }), L({ color: "#e6dcc2" }), L({ color: "#e6dcc2" }), L({ color: "#e6dcc2" }), L({ map: t }), L({ color: "#ddd2b6" })]);
  hoja.position.set(0, 0.11, 0.02); g.add(hoja);
  return g;
};
export const caja = () => { // caja de reparto (cartón con cinta)
  const g = new THREE.Group();
  const c = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.16, 0.18), L({ map: ctex("carton", 128, 128, (gg) => { gg.fillStyle = "#b78754"; gg.fillRect(0, 0, 128, 128); gg.fillStyle = "#c5a882"; gg.fillRect(54, 0, 20, 128); }) }));
  c.position.set(0.05, 0.04, 0.06); g.add(c); return g;
};
const box = (w: number, h: number, d: number, m: THREE.Material, x: number, y: number, z: number, cast = true) => {
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = cast; b.receiveShadow = true; return b;
};

// ---------------- mundo ----------------
export class Mundo {
  root = new THREE.Group();
  florista: Palito; vecino: Palito; ayudante: Palito; policia: Palito;
  private sconceLight: THREE.PointLight;
  constructor() {
    const R = this.root;
    // luz: interior cálido, sombras suaves (la ref: Y medio 97/255, saturación media 17.7, sombras de contacto blandas)
    R.add(new THREE.HemisphereLight("#ffd9a4", "#6a4426", 2.55));
    const key = new THREE.DirectionalLight("#ffd296", 2.5);
    key.position.set(-2.5, 5.5, 4.0); key.target.position.set(0.6, 0.5, -0.2);
    key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 6; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
    const sc = key.shadow.camera; sc.left = -5; sc.right = 5; sc.top = 5; sc.bottom = -5; sc.near = 0.5; sc.far = 20;
    R.add(key, key.target);
    this.sconceLight = new THREE.PointLight("#ffc77a", 2.2, 4.5, 1.6); this.sconceLight.position.set(-1.25, 2.15, -1.55); R.add(this.sconceLight);

    const M = {
      piso: L({ map: tablas() }), panel: L({ map: panel() }), yeso: L({ map: yeso("yeso", "#b48f62") }), yesoB: L({ map: yeso("yesoB", "#c4a57a") }),
      verde: L({ color: "#3e5b4c" }), madera: L({ color: "#7a4a2a" }), maderaO: L({ color: "#5a341c" }), tapa: L({ color: "#8f5a33" }),
      bronce: new THREE.MeshPhongMaterial({ color: "#c79a3a", specular: "#fff1c0", shininess: 70 }),
      letrero: L({ map: letrero() }), pizarra: L({ map: pizarra() }), puerta: L({ map: puertaT() }), marco: L({ color: "#3f2a1b" }),
      balde: new THREE.MeshPhongMaterial({ color: "#8e979b", specular: "#ffffff", shininess: 40 }), tallo: L({ color: "#4d6b3a" }),
      lampara: new THREE.MeshBasicMaterial({ color: new THREE.Color(2.0, 1.6, 1.0) }), papel: L({ color: "#ece1c4" }),
    };
    // piso + techo
    const piso = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), M.piso); piso.rotation.x = -Math.PI / 2; piso.receiveShadow = true; R.add(piso);
    const techo = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), L({ color: "#b89466" })); techo.rotation.x = Math.PI / 2; techo.position.y = 3.0; R.add(techo);
    // pared del fondo (z = -1.9): zócalo de paneles de madera hasta 1.05 m + yeso tostado
    R.add(box(8, 1.05, 0.1, M.panel, 0, 0.525, -1.95, false));
    R.add(box(8, 1.95, 0.1, M.yeso, 0, 2.025, -1.95, false));
    R.add(box(8, 0.07, 0.14, M.maderaO, 0, 1.07, -1.9, false));
    // pared derecha (x = 3.1) con la puerta: zócalo verde (como la cárcel de la ref) + yeso claro
    R.add(box(0.1, 1.05, 8, M.verde, 3.1, 0.525, 0, false));
    R.add(box(0.1, 1.95, 8, M.yesoB, 3.1, 2.025, 0, false));
    R.add(box(0.06, 2.2, 1.1, M.puerta, 3.02, 1.1, -0.95, false));  // puerta cerrada al fondo-derecha
    R.add(box(0.12, 2.32, 0.1, M.marco, 3.0, 1.16, -1.55, false)); R.add(box(0.12, 2.32, 0.1, M.marco, 3.0, 1.16, -0.35, false)); R.add(box(0.12, 0.1, 1.3, M.marco, 3.0, 2.3, -0.95, false));
    // vano abierto donde está el vecino (luz de calle detrás)
    R.add(box(0.12, 2.32, 0.1, M.marco, 3.0, 1.16, -0.2, false)); R.add(box(0.12, 2.32, 0.1, M.marco, 3.0, 1.16, 0.95, false)); R.add(box(0.12, 0.1, 1.25, M.marco, 3.0, 2.3, 0.37, false));
    const calle = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 2.25), new THREE.MeshBasicMaterial({ color: "#e9d9b4" })); calle.rotation.y = -Math.PI / 2; calle.position.set(3.4, 1.12, 0.37); R.add(calle);
    // plano B con utilería (la ref llena cada plano): repisa con macetas y cartel junto al vano
    R.add(box(0.3, 0.04, 0.9, M.maderaO, 2.93, 1.55, 1.55, false));
    [1.25, 1.55, 1.85].forEach((z, i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.06, 0.14, 14), L({ color: ["#b8573c", "#c9b48a", "#8e5a3a"][i] })); m.position.set(2.92, 1.64, z); R.add(m);
      const p = new THREE.Mesh(new THREE.SphereGeometry(0.09, 14, 10), L({ color: ["#5f8a4a", "#c2584a", "#d9a441"][i] })); p.position.set(2.92, 1.77, z); R.add(p); });
    R.add(box(0.03, 0.6, 0.45, L({ map: ctex("cartel", 256, 340, (g) => { g.fillStyle = "#e8dcc0"; g.fillRect(0, 0, 256, 340); g.strokeStyle = "#3a2618"; g.lineWidth = 12; g.strokeRect(6, 6, 244, 328);
      g.fillStyle = "#4f7a5c"; g.beginPath(); g.arc(128, 130, 70, 0, Math.PI * 2); g.fill(); g.fillStyle = "#c2584a"; g.beginPath(); g.arc(128, 120, 34, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#2c2018"; g.font = "bold 38px Helvetica, Arial, sans-serif"; g.textAlign = "center"; g.fillText("FLORES", 128, 268); }) }), 3.03, 2.1, 1.55, false));
    // utilería dentro del plano B (el encuadre B es angosto: va del lado de la tienda)
    [[2.35, 0.95], [2.4, -0.3]].forEach(([x, z], k) => { const b = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.4, 20), M.balde); b.position.set(x, 0.2, z); b.castShadow = true; b.receiveShadow = true; R.add(b);
      for (let i = 0; i < 6; i++) { const a = i * 2.1 + k; const fl = new THREE.Mesh(new THREE.SphereGeometry(0.07, 14, 10), L({ color: ["#c2584a", "#d9a441", "#b06f8a"][(i + k) % 3] }));
        fl.position.set(x + Math.cos(a) * 0.09, 0.62 + (i % 3) * 0.06, z + Math.sin(a) * 0.09); fl.castShadow = true; R.add(fl);
        const t = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.3, 6), M.tallo); t.position.set(fl.position.x, 0.45, fl.position.z); R.add(t); } });
    const colg = box(0.02, 0.22, 0.42, L({ map: ctex("abierto", 256, 128, (g) => { g.fillStyle = "#b8412e"; g.fillRect(0, 0, 256, 128); g.fillStyle = "#fbf3e2"; g.font = "bold 54px Helvetica, Arial, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("ABIERTO", 128, 66); }) }), 2.93, 2.05, 0.37, false);
    colg.rotation.y = Math.PI; R.add(colg);
    // pared izquierda
    R.add(box(0.1, 3, 8, M.yeso, -3.1, 1.5, 0, false));
    // letrero «CERRADO LOS SÁBADOS» y pizarra en la pared del fondo
    R.add(box(0.95, 0.72, 0.03, M.letrero, 0.35, 1.95, -1.88, false));
    R.add(box(0.85, 0.53, 0.03, M.pizarra, -1.05, 1.72, -1.88, false));
    // aplique de pared (lámpara práctica, como la de la ref)
    R.add(box(0.06, 0.25, 0.06, M.bronce, -1.25, 2.35, -1.86, false));
    const pant = new THREE.Mesh(new THREE.ConeGeometry(0.16, 0.18, 20, 1, true), L({ color: "#3d5a48", side: THREE.DoubleSide })); pant.position.set(-1.25, 2.25, -1.75); R.add(pant);
    const foco = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), M.lampara); foco.position.set(-1.25, 2.17, -1.75); R.add(foco);
    // mostrador de madera con baranda de bronce (encuadre de estrado de la ref)
    R.add(box(2.3, 0.92, 0.55, M.madera, -0.1, 0.46, -0.1));
    R.add(box(2.4, 0.06, 0.65, M.tapa, -0.1, 0.95, -0.1));
    for (let i = 0; i < 4; i++) R.add(box(0.48, 0.66, 0.02, M.maderaO, -0.95 + i * 0.57, 0.46, 0.18, false));
    const rail = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, 2.3, 16), M.bronce); rail.rotation.z = Math.PI / 2; rail.position.set(-0.1, 1.2, 0.17); rail.castShadow = true; R.add(rail);
    for (const x of [-1.1, -0.1, 0.9]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.25, 10), M.bronce); p.position.set(x, 1.08, 0.17); R.add(p); }
    // papel sobre el mostrador (lista de teléfonos de la historia)
    const hoja = box(0.3, 0.005, 0.22, M.papel, 0.55, 0.985, -0.05); hoja.rotation.y = 0.25; R.add(hoja);
    // baldes con flores (colores apagados, como la ref)
    const flor = [["#c2584a", "#d9a441", "#b06f8a"], ["#d9a441", "#e1c9a0", "#c2584a"]];
    [[-1.6, -1.45], [-2.1, -1.2], [1.7, -1.5]].forEach(([x, z], k) => {
      const b = new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.16, 0.4, 20), M.balde); b.position.set(x, 0.2, z); b.castShadow = true; b.receiveShadow = true; R.add(b);
      for (let i = 0; i < 7; i++) {
        const a = i * 2.4 + k, rr = 0.06 + (i % 3) * 0.04, h = 0.62 + ((i * 37) % 10) * 0.025;
        const t = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, h - 0.3, 6), M.tallo); t.position.set(x + Math.cos(a) * rr, 0.25 + (h - 0.3) / 2, z + Math.sin(a) * rr); R.add(t);
        const fl = new THREE.Mesh(new THREE.SphereGeometry(0.065, 14, 10), L({ color: flor[k % 2][i % 3] })); fl.position.set(t.position.x, 0.25 + h - 0.3 + 0.04, t.position.z); fl.castShadow = true; R.add(fl);
      }
    });
    // primer plano desenfocable cerca del lente en el plano B: maceta
    const mac = new THREE.Mesh(new THREE.CylinderGeometry(0.13, 0.1, 0.24, 18), L({ color: "#b8573c" })); mac.position.set(1.55, 1.1, 0.95); R.add(mac);
    const cact = new THREE.Mesh(new THREE.SphereGeometry(0.11, 16, 12), L({ color: "#5f8a4a" })); cact.scale.y = 1.3; cact.position.set(1.55, 1.3, 0.95); R.add(cact);
    R.add(box(0.7, 0.04, 0.4, M.maderaO, 1.6, 0.97, 1.0)); R.add(box(0.05, 0.95, 0.05, M.maderaO, 1.35, 0.475, 1.0)); R.add(box(0.05, 0.95, 0.05, M.maderaO, 1.85, 0.475, 1.0));

    // personajes
    this.florista = new Palito({ piel: "#e2b48a", pelo: "#3a2418", peinado: "melena", ropa: "#d9cdb4", delantal: "#4f7a5c", pantalon: "#262224", manga: "#d9cdb4" });
    this.florista.root.position.set(-0.05, 0, -0.62); R.add(this.florista.root);
    this.vecino = new Palito({ piel: "#9a6744", pelo: "#1e1a19", peinado: "raya", ropa: "#e8e2d2", ropa2: "#2b2826", rayas: true, pantalon: "#262224", manga: "#9a6744" });
    this.ayudante = new Palito({ piel: "#a8714a", pelo: "#1e1a19", peinado: "rapado", ropa: "#c0583f", pantalon: "#262224", manga: "#a8714a", sombrero: "gorra", sombreroColor: "#2f4a3c" });
    this.ayudante.root.position.set(0.15, 0, -1.62); this.ayudante.root.rotation.y = 0.5; R.add(this.ayudante.root);
    this.ayudante.sostener(0, caja());
    this.vecino.root.position.set(2.7, 0, 0.36); this.vecino.root.rotation.y = -Math.PI / 2 + 0.35; R.add(this.vecino.root);
    this.vecino.sostener(0, periodico());
    this.florista.sostener(1, rosa());
    // policía que cruza la calle detrás del vecino (se ve por el vano abierto durante el plano B)
    this.policia = new Palito({ piel: "#c58f63", pelo: "#1e1a19", peinado: "rapado", ropa: "#4a5f8f", pantalon: "#232a3a", manga: "#4a5f8f", sombrero: "policia", sombreroColor: "#4a5f8f", placa: true });
    R.add(this.policia.root);
  }

  update(fr: number, cam: THREE.PerspectiveCamera) {
    const f = ((fr % TOTAL) + TOTAL) % TOTAL, ph = (2 * Math.PI * f) / TOTAL;
    const c = camAt(f);
    cam.position.set(...c.pos); cam.up.set(0, 1, 0); cam.lookAt(...c.look); cam.fov = c.fov; cam.near = 0.05; cam.far = 60; cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    // florista: mirada pícara, respira (periódico), parpadea en 18-21
    const blink = f >= 18 && f <= 21 ? [0.5, 1, 1, 0.5][f - 18] : 0;
    const pf: Pose = { cara: f < 44 || f > 80 ? "picara" : "feliz", parpadeo: blink, mira: 0.15, cabezaZ: 0.06 * Math.sin(ph), cabezaY: 0.18 + 0.05 * Math.sin(ph),
      brazoI: 0.05 + 0.04 * Math.sin(ph), brazoD: 0.55 + 0.1 * Math.sin(ph) };
    this.florista.pose(pf);
    this.florista.root.position.y = 0.006 * Math.sin(2 * ph);
    // vecino: se asusta al llegar el barrido (la reacción cae 2 cuadros antes de que asiente)
    const susto = f >= 39 && f <= 74;
    this.vecino.pose({ cara: susto ? "susto" : "duda", mira: -0.6, cabezaY: -0.25, cabezaZ: susto ? -0.08 : 0, brazoI: susto ? 0.55 : 0.05, brazoD: susto ? 0.5 : 0.05 });
    this.ayudante.pose({ cara: "neutral", mira: 0.3, parpadeo: f >= 60 && f <= 62 ? 1 : 0, cabezaY: 0.3, brazoI: 0.05, brazoD: 0.05 });
    // policía: cruza por DENTRO de la tienda, detrás del vecino (x 2.92, pegado a la pared verde), de z -0.35 a 1.05
    // entre los cuadros 40 y 74 (plano B). Fuera de ese tramo no está en escena, así el 89 sigue empalmando con el 0.
    const t = (f - 40) / 34, enEscena = t >= 0 && t <= 1;
    this.policia.root.visible = enEscena;
    this.policia.root.position.set(2.92, 0, -0.35 + 1.4 * Math.min(1, Math.max(0, t)));
    this.policia.root.rotation.y = 0; // de frente a +z: cruza el cuadro de izquierda a derecha
    this.policia.pose({ cara: "duda", mira: -0.8, cabezaY: -0.7, camina: (f - 40) * (2 * Math.PI / 20), brazoI: 0, brazoD: 0 });
    this.sconceLight.intensity = 2.2;
    return { yaw: Math.atan2(c.look[0] - c.pos[0], -(c.look[2] - c.pos[2])) };
  }
}
