// Escena «Comisaría» (bucle de 3 s). Cadena: tinta (InkPass del puente, más fina) -> tone map neutral
// -> barrido con desenfoque de movimiento (solo cuando la cámara gira rápido) -> subtítulo de UNA palabra.
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BrightnessContrastEffect, Effect, EffectAttribute, HueSaturationEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass } from "../../motor/ink";
import { Mundo, TOTAL, camAt } from "./mundo";

export const COMISARIA_FRAMES = TOTAL;

// desenfoque direccional del barrido (obturador 180°: la estela mide medio paso de cámara)
class WhipBlur extends Effect {
  constructor() {
    super("WhipBlur", /* glsl */ `
      uniform vec2 dir;
      void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) {
        if (length(dir) < 0.0005) { outputColor = inputColor; return; }
        vec4 acc = vec4(0.0);
        for (int i = 0; i < 24; i++) { float t = float(i) / 23.0 - 0.5; acc += texture2D(inputBuffer, uv + dir * t); }
        outputColor = acc / 24.0;
      }`, { blendFunction: BlendFunction.NORMAL, attributes: EffectAttribute.CONVOLUTION, uniforms: new Map([["dir", new THREE.Uniform(new THREE.Vector2())]]) });
  }
  set dir(v: THREE.Vector2) { (this.uniforms.get("dir")!.value as THREE.Vector2).copy(v); }
}
const yawAt = (f: number) => { const c = camAt(f); return Math.atan2(c.look[0] - c.pos[0], -(c.look[2] - c.pos[2])); };

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene, gl } = useThree();
  const mundo = useMemo(() => new Mundo(), []);
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera, { widthNear: 4.6, widthFar: 3.0, distNear: 2, distFar: 10, creaseScale: 0.5, angleLo: 40, angleHi: 60, concaveGain: 0.3, strength: 1.0, color: "#1d1715" }),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    // medido: ref Y 97 · SAT 17.7 (de 255); sin esto salíamos Y 67 · SAT 36
    // vuelta 6: -0.45 dejaba SAT 24; se baja hacia la meta 18
    sat: new HueSaturationEffect({ saturation: -0.58, hue: 0.14 }),
    bc: new BrightnessContrastEffect({ brightness: 0.025, contrast: 0.06 }),
    whip: new WhipBlur(),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  fx.ink.debug = (getInputProps() as { inkdbg?: number }).inkdbg ?? 0;
  gl.shadowMap.type = THREE.PCFSoftShadowMap;
  const cam = camera as THREE.PerspectiveCamera;
  mundo.update(f, cam);
  // velocidad angular -> largo de la estela en pantalla (fracción del ancho)
  const dy = yawAt(f + 0.5) - yawAt(f - 0.5);
  const hfov = 2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(cam.fov) / 2) * (1080 / 1920));
  const shift = (dy / hfov) * 0.5; // obturador 180°
  fx.whip.dir = new THREE.Vector2(Math.abs(shift) > 0.004 ? shift : 0, 0);
  const post = (getInputProps() as { nopost?: boolean }).nopost ? null : (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ink} dispose={null} />
      <primitive object={fx.tone} dispose={null} />
      <primitive object={fx.sat} dispose={null} />
      <primitive object={fx.bc} dispose={null} />
      <primitive object={fx.whip} dispose={null} />
    </EffectComposer>
  );
  return (<><primitive object={mundo.root} dispose={null} />{post}</>);
};

// subtítulos: una palabra a la vez, blanca, gruesa, con sombra oscura, al 69 % de la altura (medido en la ref)
const WORDS: [number, string][] = [[0, "una"], [7, "florista"], [19, "cerró"], [29, "los"], [35, "sábados"], [52, "y"], [57, "nadie"], [66, "entendió"], [80, "por qué"]];
const Sub: React.FC = () => {
  const f = useCurrentFrame() % TOTAL;
  let w = WORDS[0][1]; for (const [s, t] of WORDS) if (f >= s) w = t;
  if ((getInputProps() as { nosub?: boolean }).nosub) return null;
  return (
    <div style={{ position: "absolute", top: "69%", width: "100%", textAlign: "center", fontFamily: "'Helvetica Neue', Helvetica, Arial, sans-serif", fontWeight: 800,
      fontSize: 86, color: "#ffffff", letterSpacing: -1, textShadow: "0 0 3px #1a1410, 0 0 3px #1a1410, 0 4px 0 #1a1410, 0 6px 10px rgba(0,0,0,0.45)" }}>{w}</div>
  );
};

export const Comisaria: React.FC = () => (
  <AbsoluteFill style={{ background: "#2b1f14" }}>
    <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
      camera={{ fov: 40, near: 0.05, far: 60 }}>
      <Inner />
    </ThreeCanvas>
    <Sub />
  </AbsoluteFill>
);
