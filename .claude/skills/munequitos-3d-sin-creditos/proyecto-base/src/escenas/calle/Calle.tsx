// Corto «Tus excusas». Misma cadena de post que la skill: tinta -> desenfoque -> bloom -> tone map -> grade.
import React, { useEffect, useMemo } from "react";
import * as THREE from "three";
import { AbsoluteFill, getInputProps, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { EffectComposer } from "@react-three/postprocessing";
import { BlendFunction, BloomEffect, ToneMappingEffect, ToneMappingMode } from "postprocessing";
import { InkPass, noInkFallback } from "../../motor/ink";
import { LensBlur } from "../../motor/lensblur";
import { GradeEffect, GRADES, GRADE_STRENGTH, gradeFor } from "../../motor/grade";
import { Mundo, Shot } from "./mundo";

const DEF: Shot = { s: "fuera", n: 150, talk: "", who: "t", cue: [] };
export const shotOf = (): Shot => (getInputProps() as { shot?: Shot }).shot ?? DEF;
const fwd = new THREE.Vector3(), fpt = new THREE.Vector3();
const makeBloom = () => {
  const b = new BloomEffect({ blendFunction: BlendFunction.ADD, intensity: 0.5, luminanceThreshold: 1.0, luminanceSmoothing: 0.2, mipmapBlur: true, levels: 6, radius: 0.6 });
  const mip = b.mipmapBlurPass, setSize = mip.setSize.bind(mip);
  mip.setSize = (w: number, h: number) => setSize(Math.round((1920 * w) / Math.max(h, 1)), 1920);
  return b;
};

const Inner: React.FC = () => {
  const f = useCurrentFrame();
  const { camera, scene } = useThree();
  const mundo = useMemo(() => new Mundo(shotOf()), []);
  const gl = useThree((s) => s.gl); gl.localClippingEnabled = true;
  const fx = useMemo(() => ({
    ink: new InkPass(scene, camera as THREE.PerspectiveCamera),
    lens: new LensBlur({ maxCoC: 24, nearScale: 1.2 }),
    bloom: makeBloom(),
    tone: new ToneMappingEffect({ mode: ToneMappingMode.NEUTRAL }),
    grade: new GradeEffect(GRADES.day, GRADE_STRENGTH.day),
  }), [camera, scene]);
  useEffect(() => () => fx.ink.dispose(), [fx]);
  const cam = camera as THREE.PerspectiveCamera;
  const { focus, cInf } = mundo.update(f, cam, scene);
  noInkFallback(mundo.root);
  cam.getWorldDirection(fwd);
  fpt.copy(focus);
  fx.lens.focus = Math.max(0.3, fpt.sub(cam.position).dot(fwd));
  fx.lens.cInf = cInf;
  gradeFor(fx.grade, "day");
  const post = (getInputProps() as { nopost?: boolean }).nopost ? null : (
    <EffectComposer multisampling={4}>
      <primitive object={fx.ink} dispose={null} />
      <primitive object={fx.lens.pre} dispose={null} />
      <primitive object={fx.lens.main} dispose={null} />
      <primitive object={fx.bloom} dispose={null} />
      <primitive object={fx.tone} dispose={null} />
      <primitive object={fx.grade} dispose={null} />
    </EffectComposer>
  );
  return (<><primitive object={mundo.root} dispose={null} />{post}</>);
};

export const Calle: React.FC = () => (
  <AbsoluteFill style={{ background: "#cfe3f2" }}>
    <ThreeCanvas width={1080} height={1920} shadows gl={{ antialias: false, stencil: false, powerPreference: "high-performance", toneMappingExposure: 1.0 }}
      camera={{ fov: 36, near: 0.1, far: 1500 }}>
      <Inner />
    </ThreeCanvas>
  </AbsoluteFill>
);
