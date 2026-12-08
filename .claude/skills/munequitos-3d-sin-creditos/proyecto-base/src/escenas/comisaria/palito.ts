// Muñeco de palito 3D (estilo «indie 3D stickman»), medido sobre la referencia:
//  - cabeza = esfera con piel, diámetro D; la cara es 2D dibujada en canvas y pegada como textura;
//  - pelo moldeado = casquete de esfera un poco más grande, inclinado hacia atrás, con un mechón de lado;
//  - cuerpo = cápsula (frijol) de 0,74 D de ancho y 1,07 D de alto: arriba la ropa, abajo 30 % pantalón oscuro;
//  - piernas = tubos casi negros de 0,06 D de grosor y 1,05 D de largo, con pies ovalados negros;
//  - brazos = tubos finos del color de la manga (o piel) con manos-salchicha de piel.
// Proporciones totales: cabeza 32 % · cuerpo 34 % · piernas 34 % (medido en el cuadro 18,3 s de -IiB96qZRT0).
import * as THREE from "three";

export type Cara = "neutral" | "feliz" | "picara" | "susto" | "duda";
export type Look = {
  piel: string; pelo: string; peinado?: "raya" | "melena" | "rapado";
  ropa: string; ropa2?: string; rayas?: boolean; pantalon?: string; manga?: string; delantal?: string;
  // uniforme: gorra con visera (reparto, béisbol), gorra de policía/guardia (copa plana + placa), gorro de chef
  sombrero?: "gorra" | "policia" | "chef"; sombreroColor?: string;
  placa?: boolean; // placa dorada en el pecho (policía, guardia, juez de la ref)
};
export type Pose = {
  cara: Cara; parpadeo?: number; // 0 abierto, 1 cerrado
  mira?: number;                 // pupilas -1 izq … 1 der
  cabezaY?: number; cabezaZ?: number; cuerpoZ?: number;
  brazoI?: number; brazoD?: number; // 0 = colgando, 1 = levantado al frente
  paso?: number;                     // desfase de piernas (quieto)
  camina?: number;                   // fase del ciclo de caminata en radianes (2π = un ciclo de dos pasos); undefined = quieto
};

const D = 0.5;                 // diámetro de la cabeza (m)
export const ALTO = 1.52;      // altura total aprox.
const PIERNA = 1.05 * D, CUERPO_H = 1.07 * D, CUERPO_R = 0.37 * D;
const GROSOR_PIERNA = 0.03 * D, GROSOR_BRAZO = 0.026 * D;
const TINTA = "#1d1715";

// ---------------- texturas pintadas ----------------
const cache = new Map<string, THREE.CanvasTexture>();
const tex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  let t = cache.get(key);
  if (!t) {
    const cv = document.createElement("canvas"); cv.width = w; cv.height = h;
    draw(cv.getContext("2d")!);
    t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
    cache.set(key, t);
  }
  return t;
};

// Mapa equirectangular de la esfera (SphereGeometry): u = 0.25 mira a +z (la cámara); v = 0.5 es el ecuador.
// 1° = 2.844 px en ambos ejes (canvas 1024x512), así un círculo pintado sigue siendo círculo en la cara.
const W = 1024, H = 512, CX = 256, DEG = W / 360;
const at = (lon: number, lat: number): [number, number] => [CX + lon * DEG, H / 2 - lat * DEG];
const caraTex = (piel: string, c: Cara, blink: number, mira: number) =>
  tex(`cara|${piel}|${c}|${blink.toFixed(2)}|${mira.toFixed(2)}`, W, H, (g) => {
    g.fillStyle = piel; g.fillRect(0, 0, W, H);
    // rubor muy suave en mejillas (la referencia lo tiene apenas)
    for (const s of [-1, 1]) {
      const [x, y] = at(s * 30, -12); const gr = g.createRadialGradient(x, y, 0, x, y, 40);
      gr.addColorStop(0, "rgba(200,90,70,0.16)"); gr.addColorStop(1, "rgba(200,90,70,0)"); g.fillStyle = gr; g.fillRect(x - 40, y - 40, 80, 80);
    }
    g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = TINTA; g.fillStyle = TINTA;
    const ojoR = c === "susto" ? 12.5 : 11.5, eyeLat = 4, sep = 17;
    for (const s of [-1, 1]) {
      const [x, y] = at(s * sep, eyeLat), r = ojoR * DEG;
      // ojo: blanco con contorno grueso
      g.fillStyle = "#fbf7ef"; g.beginPath(); g.ellipse(x, y, r * 0.86, r, 0, 0, Math.PI * 2); g.fill();
      g.lineWidth = 2.4 * DEG; g.stroke();
      // pupila (más chica en susto)
      const pr = (c === "susto" ? 3.4 : 5.2) * DEG, px = x + mira * r * 0.38, py = y + (c === "picara" ? r * 0.18 : 0.05 * r);
      g.fillStyle = TINTA; g.beginPath(); g.arc(px, py, pr, 0, Math.PI * 2); g.fill();
      g.fillStyle = "#ffffff"; g.beginPath(); g.arc(px - pr * 0.35, py - pr * 0.4, pr * 0.32, 0, Math.PI * 2); g.fill();
      // párpado: medio cerrado en «picara», cerrado según parpadeo
      const lid = Math.max(blink, c === "picara" ? 0.42 : c === "duda" ? 0.22 : 0);
      if (lid > 0.01) {
        g.save(); g.beginPath(); g.ellipse(x, y, r * 0.86 + 2, r + 2, 0, 0, Math.PI * 2); g.clip();
        g.fillStyle = piel; g.fillRect(x - r - 4, y - r - 4, 2 * r + 8, (2 * r + 8) * lid); g.restore();
        g.strokeStyle = TINTA; g.lineWidth = 3 * DEG; g.beginPath();
        const ly = y - r + 2 * r * lid; g.moveTo(x - r * 0.9, ly); g.lineTo(x + r * 0.9, ly); g.stroke();
      }
      // ceja gruesa (la seña de la referencia)
      g.strokeStyle = TINTA; g.lineWidth = 3.6 * DEG; g.beginPath();
      const by = y - r - (c === "susto" ? 7 : 4) * DEG, tilt = c === "picara" ? (s > 0 ? -5 : 2) : c === "duda" ? (s > 0 ? -6 : 0) : c === "susto" ? -2 : 0;
      g.moveTo(x - s * 9 * DEG, by + (s > 0 ? -tilt : tilt) * 0.0 + (c === "feliz" ? 0 : 0));
      g.quadraticCurveTo(x, by - 3.2 * DEG + tilt * DEG * 0.5, x + s * 9.5 * DEG, by + tilt * DEG);
      g.stroke();
    }
    // boca
    g.strokeStyle = TINTA; g.lineWidth = 2.6 * DEG;
    const [mx, my] = at(0, -20);
    if (c === "feliz") {
      g.fillStyle = "#5a1f1a"; g.beginPath(); g.moveTo(mx - 15 * DEG, my - 3 * DEG);
      g.quadraticCurveTo(mx, my + 17 * DEG, mx + 15 * DEG, my - 3 * DEG); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = "#fbf7ef"; g.fillRect(mx - 11 * DEG, my - 2.6 * DEG, 22 * DEG, 3.4 * DEG);
    } else if (c === "susto") {
      g.fillStyle = "#5a1f1a"; g.beginPath(); g.ellipse(mx, my + 2 * DEG, 5 * DEG, 7 * DEG, 0, 0, Math.PI * 2); g.fill(); g.stroke();
    } else if (c === "picara") {
      g.beginPath(); g.moveTo(mx - 8 * DEG, my + 1 * DEG); g.quadraticCurveTo(mx + 2 * DEG, my + 4 * DEG, mx + 10 * DEG, my - 3 * DEG); g.stroke();
    } else if (c === "duda") {
      g.beginPath(); g.moveTo(mx - 7 * DEG, my + 2 * DEG); g.lineTo(mx + 7 * DEG, my - 1 * DEG); g.stroke();
    } else {
      g.beginPath(); g.moveTo(mx - 6 * DEG, my); g.quadraticCurveTo(mx, my + 2.5 * DEG, mx + 6 * DEG, my); g.stroke();
    }
  });

const cuerpoTex = (l: Look) => tex(`cuerpo|${l.ropa}|${l.ropa2}|${l.rayas}|${l.pantalon}|${l.delantal}`, 256, 512, (g) => {
  // v=0 abajo. Canvas: y=512 abajo. 30 % inferior = pantalón.
  g.fillStyle = l.ropa; g.fillRect(0, 0, 256, 512);
  if (l.rayas) { g.fillStyle = l.ropa2 ?? "#2a2624"; for (let y = 40; y < 360; y += 44) g.fillRect(0, y, 256, 22); }
  if (l.delantal) { g.fillStyle = l.delantal; g.fillRect(40, 150, 48, 220); g.fillRect(168, 150, 48, 220); }
  g.fillStyle = l.pantalon ?? "#262224"; g.fillRect(0, 360, 256, 152);
  g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, 352, 256, 10); // cinturón
  if (l.placa) { // u=0.25 mira a la cámara en CapsuleGeometry -> x=64; pecho izquierdo del muñeco (derecha en pantalla)
    g.fillStyle = "#d9a441"; g.strokeStyle = TINTA; g.lineWidth = 3; g.beginPath();
    const cx = 86, cy = 150; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + (k * Math.PI) / 5, r = k % 2 ? 7 : 15; g.lineTo(cx + Math.cos(a) * r * 0.75, cy + Math.sin(a) * r); }
    g.closePath(); g.fill(); g.stroke();
  }
});

// ---------------- materiales ----------------
const lambert = (p: THREE.MeshLambertMaterialParameters) => new THREE.MeshLambertMaterial(p);

// ---------------- el muñeco ----------------
export class Palito {
  root = new THREE.Group();
  private head = new THREE.Group();
  private headMat: THREE.MeshLambertMaterial;
  private legs: THREE.Mesh[] = [];
  private arms: THREE.Mesh[] = [];
  private hands: THREE.Mesh[] = [];
  private feet: THREE.Mesh[] = [];
  private body: THREE.Mesh;
  private limbMat: THREE.MeshLambertMaterial;
  private armMat: THREE.MeshLambertMaterial;
  private skinMat: THREE.MeshLambertMaterial;
  constructor(public look: Look) {
    const sh = (m: THREE.Mesh) => { m.castShadow = true; m.receiveShadow = true; return m; };
    this.skinMat = lambert({ color: look.piel });
    this.limbMat = lambert({ color: look.pantalon ?? "#262224" });
    this.armMat = lambert({ color: look.manga ?? look.piel });
    // cuerpo-frijol
    const cg = new THREE.CapsuleGeometry(CUERPO_R, CUERPO_H - 2 * CUERPO_R, 8, 32);
    this.body = sh(new THREE.Mesh(cg, lambert({ map: cuerpoTex(look) })));
    this.body.position.y = PIERNA + CUERPO_H / 2;
    this.root.add(this.body);
    // cabeza
    this.headMat = lambert({ map: caraTex(look.piel, "neutral", 0, 0) });
    const hm = sh(new THREE.Mesh(new THREE.SphereGeometry(D / 2, 64, 40), this.headMat));
    this.head.add(hm);
    // pelo moldeado: casquete que cubre arriba y atrás + mechón de lado
    const peloMat = lambert({ color: look.pelo });
    if (look.peinado !== "rapado") {
      const cap = sh(new THREE.Mesh(new THREE.SphereGeometry(D / 2 * 1.045, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.43), peloMat));
      cap.rotation.x = -0.42; this.head.add(cap);
      const mech = sh(new THREE.Mesh(new THREE.SphereGeometry(D * 0.19, 24, 16), peloMat));
      mech.scale.set(1.5, 0.55, 0.9); mech.position.set(-D * 0.17, D * 0.36, D * 0.17); mech.rotation.z = 0.35; this.head.add(mech);
      if (look.peinado === "melena") for (const s of [-1, 1]) {
        const side = sh(new THREE.Mesh(new THREE.CapsuleGeometry(D * 0.12, D * 0.3, 6, 16), peloMat));
        side.position.set(s * D * 0.42, -D * 0.02, -D * 0.16); this.head.add(side);
        const back = sh(new THREE.Mesh(new THREE.SphereGeometry(D * 0.46, 32, 20), peloMat));
        back.scale.set(1.05, 1.0, 0.75); back.position.set(0, -D * 0.02, -D * 0.12); this.head.add(back);
      }
    } else {
      const cap = sh(new THREE.Mesh(new THREE.SphereGeometry(D / 2 * 1.01, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.3), peloMat));
      cap.rotation.x = -0.5; this.head.add(cap);
    }
    // sombreros de uniforme (se apoyan sobre el casquete de pelo, inclinados apenas hacia atrás como el pelo)
    if (look.sombrero) {
      const col = look.sombreroColor ?? (look.sombrero === "chef" ? "#f3eee2" : look.sombrero === "policia" ? "#2a3550" : "#b8412e");
      const sm = lambert({ color: col }), hat = new THREE.Group();
      if (look.sombrero === "gorra") {
        const copa = sh(new THREE.Mesh(new THREE.SphereGeometry(D / 2 * 1.08, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.36), sm));
        const visera = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.3, D * 0.3, D * 0.025, 28, 1, false, -Math.PI / 2, Math.PI), sm));
        visera.scale.set(1, 1, 0.9); visera.position.set(0, D * 0.2, D * 0.36); visera.rotation.x = 0.12;
        const boton = sh(new THREE.Mesh(new THREE.SphereGeometry(D * 0.035, 10, 8), sm)); boton.position.y = D * 0.54;
        hat.add(copa, visera, boton);
      } else if (look.sombrero === "policia") {
        const banda = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.5, D * 0.47, D * 0.16, 36), lambert({ color: "#1d1715" })));
        banda.position.y = D * 0.36;
        const copa = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.6, D * 0.52, D * 0.13, 36), sm)); copa.position.set(0, D * 0.5, -D * 0.03);
        const visera = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.32, D * 0.32, D * 0.025, 28, 1, false, -Math.PI / 2, Math.PI), lambert({ color: "#1d1715" })));
        visera.scale.set(1, 1, 0.75); visera.position.set(0, D * 0.3, D * 0.4); visera.rotation.x = 0.28;
        const placa = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.06, D * 0.06, D * 0.02, 6), new THREE.MeshPhongMaterial({ color: "#d9a441", specular: "#fff1c0", shininess: 60 })));
        placa.rotation.x = Math.PI / 2; placa.position.set(0, D * 0.4, D * 0.5);
        hat.add(banda, copa, visera, placa);
      } else {
        const banda = sh(new THREE.Mesh(new THREE.CylinderGeometry(D * 0.46, D * 0.46, D * 0.22, 32), sm)); banda.position.y = D * 0.42;
        hat.add(banda);
        for (const [x, z, r] of [[0, 0, 0.34], [-0.2, 0.08, 0.24], [0.2, 0.08, 0.24], [0, -0.18, 0.26]] as const) {
          const puf = sh(new THREE.Mesh(new THREE.SphereGeometry(D * r, 20, 14), sm)); puf.position.set(D * x, D * 0.68, D * z); hat.add(puf);
        }
      }
      hat.rotation.x = -0.12; this.head.add(hat);
    }
    this.head.position.y = PIERNA + CUERPO_H + D / 2 - 0.05 * D;
    this.root.add(this.head);
    for (let i = 0; i < 2; i++) {
      const l = sh(new THREE.Mesh(new THREE.BufferGeometry(), this.limbMat)); this.legs.push(l); this.root.add(l);
      const a = sh(new THREE.Mesh(new THREE.BufferGeometry(), this.armMat)); this.arms.push(a); this.root.add(a);
      const h = sh(new THREE.Mesh(new THREE.CapsuleGeometry(0.036 * D, 0.05 * D, 4, 12), this.skinMat)); this.hands.push(h); this.root.add(h);
      const f = sh(new THREE.Mesh(new THREE.SphereGeometry(0.11 * D, 16, 10), lambert({ color: "#1f1b1c" })));
      f.scale.set(0.8, 0.5, 1.25); this.feet.push(f); this.root.add(f);
    }
  }

  private tubo(m: THREE.Mesh, a: THREE.Vector3, c: THREE.Vector3, b: THREE.Vector3, r: number) {
    m.geometry.dispose();
    m.geometry = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, c, b), 12, r, 8, false);
  }

  /** Pone un objeto en la mano (0 = izquierda, 1 = derecha). El objeto se modela con el origen en el puño. */
  private held: (THREE.Object3D | null)[] = [null, null];
  sostener(lado: 0 | 1, obj: THREE.Object3D | null) {
    const h = this.held[lado]; if (h) this.hands[lado].remove(h);
    this.held[lado] = obj;
    if (obj) { obj.traverse((o) => { if ((o as THREE.Mesh).isMesh) { o.castShadow = true; o.receiveShadow = true; } }); this.hands[lado].add(obj); }
  }

  pose(p: Pose) {
    this.headMat.map = caraTex(this.look.piel, p.cara, p.parpadeo ?? 0, p.mira ?? 0);
    this.head.rotation.set(0, p.cabezaY ?? 0, p.cabezaZ ?? 0);
    this.body.rotation.z = p.cuerpoZ ?? 0;
    // caminata: piernas en péndulo opuesto, el pie que avanza se levanta, el cuerpo sube 2 veces por ciclo
    // y los brazos que cuelgan se balancean al revés de la pierna de su lado (como en la ref, sin rodilla).
    const walk = p.camina !== undefined, w = p.camina ?? 0;
    const bob = walk ? 0.018 * Math.abs(Math.cos(w)) - 0.009 : 0;
    this.body.position.y = PIERNA + CUERPO_H / 2 + bob;
    this.head.position.y = PIERNA + CUERPO_H + D / 2 - 0.05 * D + bob;
    if (walk) this.body.rotation.y = 0.06 * Math.sin(w); else this.body.rotation.y = 0;
    const hipY = PIERNA + 0.04 + bob, ps = p.paso ?? 0;
    for (let i = 0; i < 2; i++) {
      const s = i ? 1 : -1;
      const sw = walk ? Math.sin(w + i * Math.PI) : s * ps;
      const lift = walk ? Math.max(0, Math.cos(w + i * Math.PI)) * 0.07 : 0; // sube solo mientras va hacia adelante
      const stride = walk ? 0.17 : 0.12;
      const hip = new THREE.Vector3(s * 0.11 * D, hipY, 0), foot = new THREE.Vector3(s * 0.15 * D, 0.06 + lift, sw * stride);
      this.tubo(this.legs[i], hip, new THREE.Vector3(s * 0.14 * D, hipY * 0.5 + lift * 0.5, sw * stride * 0.6 + lift * 0.4), foot, GROSOR_PIERNA);
      this.feet[i].position.set(foot.x, 0.03 + lift, foot.z + 0.025);
      this.feet[i].rotation.x = walk ? -sw * 0.25 - lift * 3 : 0;
      const up = i ? (p.brazoD ?? 0) : (p.brazoI ?? 0);
      const swing = walk ? -sw * 0.16 * (1 - Math.min(1, up * 2)) : 0;
      const sho = new THREE.Vector3(s * CUERPO_R * 0.92, PIERNA + CUERPO_H * 0.72 + bob, 0);
      const hand = new THREE.Vector3(s * (CUERPO_R + 0.13 * D - up * 0.1 * D), PIERNA + CUERPO_H * (0.2 + up * 0.75) + bob + Math.abs(swing) * 0.15, up * 0.42 * D + swing);
      const elbow = new THREE.Vector3(s * (CUERPO_R + 0.2 * D), (sho.y + hand.y) / 2 - 0.02, up * 0.1 * D + swing * 0.5);
      this.tubo(this.arms[i], sho, elbow, hand, GROSOR_BRAZO);
      this.hands[i].position.copy(hand); this.hands[i].rotation.z = s * 0.3;
    }
  }
}
