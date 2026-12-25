"use client";

import { useGLTF } from "@react-three/drei";
import { useFrame, type ThreeEvent } from "@react-three/fiber";
import { Component, Suspense, useEffect, useMemo, useRef, type ReactNode } from "react";
import { AdditiveBlending, CanvasTexture, Color, DoubleSide, MathUtils, SpotLight, type HemisphereLight, type PointLight, type Mesh, type MeshBasicMaterial, type MeshStandardMaterial } from "three";
import { paints, type Car } from "@/lib/cars";
import { bay } from "@/lib/garage";
import { paintOf, useStand } from "@/lib/store";
import { prepare, type CarModel } from "./materials";

const DRACO = "/draco/";
export const modelUrl = (slug: string, level: "hall" | "close"): string => `/models/${slug}-${level}.glb`;

const full = new Map<string, CarModel>();
/** Lets go of a full car after leaving it. Each one is over a million triangles. */
export function release(slug: string): void {
  if (useStand.getState().detail === slug) return;
  full.get(slug)?.dispose();
  full.delete(slug);
  useGLTF.clear(modelUrl(slug, "close"));
}

function Model({ car, level }: { car: Car; level: "hall" | "close" }) {
  const { scene } = useGLTF(modelUrl(car.slug, level), DRACO);
  const model = useMemo(() => prepare(scene), [scene]);
  const paint = useStand((s) => paintOf(s.paint, car.slug));
  const active = useStand((s) => s.detail === car.slug);
  const { arrived } = useStand.getState();
  const lamp = useRef(0);

  useEffect(() => {
    if (level === "close") full.set(car.slug, model);
  }, [level, car.slug, model]);
  useEffect(() => arrived(car.slug, [model.centre.x, 0, model.centre.z]), [arrived, car.slug, model]);
  useEffect(() => {
    const p = paints.find((x) => x.id === paint);
    if (p) model.setPaint(p);
  }, [model, paint]);
  useFrame((_, dt) => {
    const want = active && useStand.getState().lamps ? 1 : 0;
    if (Math.abs(lamp.current - want) < 0.002) return;
    lamp.current = MathUtils.damp(lamp.current, want, 9, dt);
    model.setLamps(lamp.current);
  });
  return <primitive object={scene} position={[-model.centre.x, 0, -model.centre.z]} />;
}

/** A car that fails to load leaves its bay dark instead of taking the garage down. */
class Safe extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
  override state = { failed: false };
  static getDerivedStateFromError = () => ({ failed: true });
  override render() {
    return this.state.failed ? this.props.fallback : this.props.children;
  }
}

let shade: CanvasTexture | null = null;
/** A soft dark patch under the car: cheaper than real shadows and just as grounded on a black floor. */
function shadow(): CanvasTexture {
  if (shade) return shade;
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 128;
  const g = c.getContext("2d");
  if (g) {
    g.fillStyle = "#000";
    g.fillRect(0, 0, 256, 128);
    g.filter = "blur(10px)";
    g.fillStyle = "#fff";
    g.beginPath();
    g.roundRect(34, 32, 188, 64, 22);
    g.fill();
  }
  shade = new CanvasTexture(c);
  return shade;
}

/** What the lamps throw on the floor: white ahead, red behind. */
function Beams() {
  const ahead = useMemo(() => {
    const s = new SpotLight(new Color(1, 0.95, 0.88), 0, 16, 0.5, 0.75, 1.4);
    s.position.set(-2.1, 0.75, 0);
    s.target.position.set(-6, -0.4, 0);
    return s;
  }, []);
  const behind = useRef<PointLight>(null);
  const cabin = useRef<HemisphereLight>(null);
  useFrame(({ scene }, dt) => {
    const { lamps, inside } = useStand.getState();
    ahead.intensity = MathUtils.damp(ahead.intensity, lamps ? 130 : 0, 8, dt);
    if (behind.current) behind.current.intensity = MathUtils.damp(behind.current.intensity, lamps ? 5 : 0, 8, dt);
    if (cabin.current) cabin.current.intensity = MathUtils.damp(cabin.current.intensity, inside ? 0.55 : 0, 5, dt);
    scene.environmentIntensity = MathUtils.damp(scene.environmentIntensity, lamps ? 0.3 : 0.8, 5, dt);
  });
  useEffect(() => () => void ahead.removeFromParent(), [ahead]);
  return (
    <>
      <primitive object={ahead} />
      <primitive object={ahead.target} />
      <pointLight ref={behind} color="#ff1a0c" intensity={0} distance={3.4} position={[2.95, 0.75, 0]} />
      {/* Light without a source, so it leaves no bright spot on the windscreen */}
      <hemisphereLight ref={cabin} args={["#ffe9cf", "#6b5a48", 0]} />
    </>
  );
}

const GLOW = new Color(1, 0.78, 0.52);

export function CarBay({ car, index, onSelect }: { car: Car; index: number; onSelect: (slug: string) => void }) {
  const b = useMemo(() => bay(index), [index]);
  const lit = useStand((s) => !!s.ready[car.slug]);
  const active = useStand((s) => s.detail === car.slug);
  const { setHovered } = useStand.getState();
  const ring = useRef<MeshStandardMaterial>(null);
  const line = useRef<MeshBasicMaterial>(null);
  const floor = useRef<Mesh>(null);
  const power = useRef(0);
  const age = useRef(0);
  const spot = useMemo(() => {
    const s = new SpotLight(new Color(1, 0.95, 0.88), 0, 9, 0.82, 0.9, 1.6);
    s.position.set(0, 4.6, 0);
    return s;
  }, []);

  useFrame((_, dt) => {
    if (lit) age.current += dt;
    // The bays come on one after the other, like walking past the switches.
    const on = lit && age.current > 0.25 + index * 0.16 ? 1 : 0;
    power.current = MathUtils.damp(power.current, on, 2.6, dt);
    const p = power.current;
    const s = useStand.getState();
    const dim = s.detail && (s.lamps || s.inside) ? 0.12 : 1;
    spot.intensity = MathUtils.damp(spot.intensity, 60 * p * dim, 5, dt);
    if (ring.current) ring.current.emissiveIntensity = MathUtils.damp(ring.current.emissiveIntensity, 5 * p * dim, 5, dt);
    if (line.current) line.current.color.copy(GLOW).multiplyScalar(p * (s.hovered === car.slug || active ? 1.9 : 0.5));
  });

  const stop = (e: ThreeEvent<PointerEvent>) => e.stopPropagation();
  return (
    <group position={b.position} rotation-y={b.heading}>
      <primitive object={spot} />
      {active && <Beams />}
      <primitive object={spot.target} />
      <Safe fallback={null}>
        <Suspense fallback={null}>
          {active ? (
            <Safe fallback={<Model car={car} level="hall" />}>
              <Suspense fallback={<Model car={car} level="hall" />}>
                <Model car={car} level="close" />
              </Suspense>
            </Safe>
          ) : (
            <Model car={car} level="hall" />
          )}
        </Suspense>
      </Safe>
      <mesh ref={floor} rotation-x={-Math.PI / 2} position-y={0.012} renderOrder={1}>
        <planeGeometry args={[6.0, 3.0]} />
        <meshBasicMaterial color="black" alphaMap={shadow()} transparent opacity={0.92} depthWrite={false} />
      </mesh>
      <mesh rotation-x={-Math.PI / 2} position-y={0.02}>
        <ringGeometry args={[3.15, 3.19, 160]} />
        <meshBasicMaterial ref={line} color="black" transparent blending={AdditiveBlending} depthWrite={false} side={DoubleSide} />
      </mesh>
      <group position-y={3.7} rotation-x={Math.PI / 2} scale={[1, 0.62, 1]}>
        <mesh>
          <torusGeometry args={[2.7, 0.045, 10, 120]} />
          <meshStandardMaterial ref={ring} color="#1a1611" emissive={GLOW} emissiveIntensity={0} />
        </mesh>
        <mesh position-z={-0.05}>
          <torusGeometry args={[2.84, 0.03, 10, 120]} />
          <meshStandardMaterial color="#b08a55" metalness={1} roughness={0.28} />
        </mesh>
      </group>
      {/* What the pointer touches: one box, instead of hundreds of thousands of triangles */}
      <mesh
        visible={false}
        position-y={0.75}
        onClick={(e) => {
          e.stopPropagation();
          if (e.delta < 6 && !active) onSelect(car.slug);
        }}
        onPointerOver={(e) => {
          stop(e);
          setHovered(car.slug);
        }}
        onPointerOut={() => setHovered(null)}
      >
        <boxGeometry args={[4.9, 1.5, 2.1]} />
      </mesh>
    </group>
  );
}
