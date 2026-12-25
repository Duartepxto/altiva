"use client";

import { AdaptiveDpr, PerformanceMonitor, useGLTF } from "@react-three/drei";
import { Canvas } from "@react-three/fiber";
import { Bloom, EffectComposer, SMAA, ToneMapping, Vignette } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { useEffect, useState } from "react";
import { cars, type Car } from "@/lib/cars";
import { ENTRANCE } from "@/lib/garage";
import { useStand } from "@/lib/store";
import { CarBay, modelUrl, release } from "./CarBay";
import { Hall } from "./Hall";
import { Rig } from "./Rig";

export default function Scene({ car, onSelect }: { car: Car | undefined; onSelect: (slug: string) => void }) {
  const [dpr, setDpr] = useState(1.5);
  const small = typeof window !== "undefined" && window.innerWidth < 900;
  const hovered = useStand((s) => s.hovered);
  const slug = car?.slug;

  useEffect(() => {
    const { setDetail, leave } = useStand.getState();
    leave();
    if (!slug) {
      setDetail(null);
      return;
    }
    useGLTF.preload(modelUrl(slug, "close"), "/draco/");
    // Swap to the full car once the camera has nearly stopped, so the walk stays smooth.
    const t = window.setTimeout(() => setDetail(slug), 900);
    return () => {
      window.clearTimeout(t);
      window.setTimeout(() => release(slug), 2500);
    };
  }, [slug]);

  return (
    <Canvas
      dpr={small ? 1.25 : dpr}
      gl={{ antialias: false, powerPreference: "high-performance", stencil: false }}
      camera={{ fov: 40, near: 0.12, far: 70, position: [0, 1.55, ENTRANCE] }}
      style={{ cursor: hovered && hovered !== slug ? "pointer" : car ? "grab" : "default" }}
      flat
    >
      <color attach="background" args={["#040302"]} />
      <fog attach="fog" args={["#030202", 14, 52]} />
      <PerformanceMonitor onDecline={() => setDpr(1)} onIncline={() => setDpr(1.5)} />
      <AdaptiveDpr />
      <Hall count={cars.length} fine={!small} />
      {cars.map((c, i) => (
        <CarBay key={c.slug} car={c} index={i} onSelect={onSelect} />
      ))}
      <Rig car={car} />
      <EffectComposer multisampling={0}>
        <Bloom mipmapBlur intensity={0.42} luminanceThreshold={1.1} luminanceSmoothing={0.2} />
        <Vignette offset={0.28} darkness={0.62} />
        <ToneMapping mode={ToneMappingMode.ACES_FILMIC} />
        <SMAA />
      </EffectComposer>
    </Canvas>
  );
}
