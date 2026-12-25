"use client";

import { Environment, Lightformer, MeshReflectorMaterial } from "@react-three/drei";
import { useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { BufferAttribute, BufferGeometry, CanvasTexture, Color, CurvePath, LineCurve3, RepeatWrapping, Shape, SRGBColorSpace, TubeGeometry, type Group, Vector3, CatmullRomCurve3 } from "three";
import { bay, ENTRANCE, WALL } from "@/lib/garage";

const HEIGHT = 6.4;
const WARM = new Color(1, 0.66, 0.37);

/** Dark fluted wall with light climbing from the floor. The light is painted into the wall, so it costs nothing to draw. */
function flutedWall(length: number): BufferGeometry {
  const across = Math.round(length / 0.045);
  const up = 14;
  const pos: number[] = [];
  const col: number[] = [];
  const idx: number[] = [];
  for (let i = 0; i <= across; i++) {
    const u = (i / across) * length;
    const phase = (u / 0.27) * Math.PI;
    const bump = Math.abs(Math.sin(phase));
    const slope = Math.cos(phase) * Math.sign(Math.sin(phase) || 1);
    const facing = 0.22 + 0.78 * Math.max(0, bump * 0.75 + slope * 0.25);
    const pools = 0.55 + 0.45 * Math.cos((u / 4.1) * Math.PI * 2) ** 2;
    for (let j = 0; j <= up; j++) {
      const h = (j / up) ** 1.7;
      const glow = Math.exp(-h * 4.6) * 0.2 * pools + 0.004;
      pos.push(u - length / 2, h * HEIGHT, bump * 0.07);
      col.push(WARM.r * glow * facing, WARM.g * glow * facing, WARM.b * glow * facing);
      if (i < across && j < up) {
        const a = i * (up + 1) + j;
        idx.push(a, a + up + 1, a + 1, a + 1, a + up + 1, a + up + 2);
      }
    }
  }
  const g = new BufferGeometry();
  g.setAttribute("position", new BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute("color", new BufferAttribute(new Float32Array(col), 3));
  g.setIndex(idx);
  return g;
}

const R = 2.45;
const SPRING = 2.0;

function archLine(r: number): CurvePath<Vector3> {
  const top = Array.from({ length: 41 }, (_, i) => {
    const a = Math.PI - (i / 40) * Math.PI;
    return new Vector3(r * Math.cos(a), SPRING + r * Math.sin(a), 0);
  });
  const path = new CurvePath<Vector3>();
  path.add(new LineCurve3(new Vector3(-r, 0, 0), new Vector3(-r, SPRING, 0)));
  path.add(new CatmullRomCurve3(top));
  path.add(new LineCurve3(new Vector3(r, SPRING, 0), new Vector3(r, 0, 0)));
  return path;
}

function plasterGradient(): CanvasTexture {
  const c = document.createElement("canvas");
  c.width = 4;
  c.height = 256;
  const g = c.getContext("2d");
  if (g) {
    const l = g.createLinearGradient(0, 256, 0, 0);
    l.addColorStop(0, "#7a5535");
    l.addColorStop(0.35, "#3d2a1a");
    l.addColorStop(1, "#0f0b07");
    g.fillStyle = l;
    g.fillRect(0, 0, 4, 256);
  }
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.repeat.set(1, 1 / (SPRING + R));
  return t;
}

function Arches({ count, end }: { count: number; end: number }) {
  const made = useMemo(() => {
    const shape = new Shape();
    shape.moveTo(-R, 0);
    shape.lineTo(-R, SPRING);
    shape.absarc(0, SPRING, R, Math.PI, 0, true);
    shape.lineTo(R, 0);

    return { frame: new TubeGeometry(archLine(R), 120, 0.05, 10), light: new TubeGeometry(archLine(R + 0.1), 120, 0.026, 8), shape, wash: plasterGradient() };
  }, []);
  const places = useMemo(() => {
    const list = Array.from({ length: count }, (_, i) => {
      const b = bay(i);
      return { key: `bay-${i}`, position: [b.side * (WALL - 0.75), 0, b.position[2] - 0.4] as const, turn: (-b.side * Math.PI) / 2, scale: 1 };
    });
    return [...list, { key: "end", position: [0, 0, end + 0.6] as const, turn: 0, scale: 1.28 }];
  }, [count, end]);
  const all = useRef<Record<string, Group | null>>({});
  // Seen from behind, an arch would stand between the visitor and the car.
  useFrame(({ camera }) => {
    for (const p of places) {
      const g = all.current[p.key];
      if (g) g.visible = p.key === "end" || camera.position.x * Math.sign(p.position[0]) < WALL - 1.1;
    }
  });
  return places.map((p) => (
    <group key={p.key} ref={(g) => void (all.current[p.key] = g)} position={p.position} rotation-y={p.turn} scale={p.scale}>
      <mesh geometry={made.frame}>
        <meshStandardMaterial color="#b08a55" metalness={1} roughness={0.26} />
      </mesh>
      <mesh geometry={made.light} position-z={-0.12}>
        <meshBasicMaterial color={[5, 3.1, 1.6]} />
      </mesh>
      <mesh position-z={-0.25}>
        <shapeGeometry args={[made.shape, 40]} />
        <meshBasicMaterial map={made.wash} />
      </mesh>
    </group>
  ));
}

/** Black stone with thin champagne veins, drawn so that its edges meet. */
function stone(): { color: CanvasTexture; rough: CanvasTexture } {
  const n = 512;
  const grid = (cells: number, seed: number) => {
    const v = Array.from({ length: cells * cells }, (_, i) => {
      const s = Math.sin((i + 1) * 127.1 + seed * 311.7) * 43758.5453;
      return s - Math.floor(s);
    });
    return (x: number, y: number) => {
      const fx = (x / n) * cells;
      const fy = (y / n) * cells;
      const ix = Math.floor(fx);
      const iy = Math.floor(fy);
      const sx = (fx - ix) ** 2 * (3 - 2 * (fx - ix));
      const sy = (fy - iy) ** 2 * (3 - 2 * (fy - iy));
      const at = (a: number, b: number) => v[((b + cells) % cells) * cells + ((a + cells) % cells)] ?? 0;
      const top = at(ix, iy) + (at(ix + 1, iy) - at(ix, iy)) * sx;
      const low = at(ix, iy + 1) + (at(ix + 1, iy + 1) - at(ix, iy + 1)) * sx;
      return top + (low - top) * sy;
    };
  };
  const layers = [3, 6, 12, 24, 48].map((c, i) => grid(c, i + 1));
  const cloud = grid(5, 9);
  const make = () => {
    const c = document.createElement("canvas");
    c.width = c.height = n;
    return c;
  };
  const [a, b] = [make(), make()];
  const ga = a.getContext("2d");
  const gb = b.getContext("2d");
  if (ga && gb) {
    const ia = ga.createImageData(n, n);
    const ib = gb.createImageData(n, n);
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        let v = 0;
        let w = 0.5;
        for (const l of layers) {
          v += l(x, y) * w;
          w /= 2;
        }
        const vein = Math.max(0, 1 - Math.abs(v / 0.97 - 0.5) / 0.011) * 0.55;
        const base = 9 + cloud(x, y) * 10;
        const k = (y * n + x) * 4;
        ia.data.set([base + vein * 80, base * 0.95 + vein * 60, base * 0.9 + vein * 40, 255], k);
        const r = 105 + cloud(y, x) * 80;
        ib.data.set([r, r, r, 255], k);
      }
    ga.putImageData(ia, 0, 0);
    gb.putImageData(ib, 0, 0);
  }
  const wrap = (c: HTMLCanvasElement) => {
    const t = new CanvasTexture(c);
    t.wrapS = t.wrapT = RepeatWrapping;
    t.repeat.set(5, 12);
    t.anisotropy = 8;
    return t;
  };
  const color = wrap(a);
  color.colorSpace = SRGBColorSpace;
  return { color, rough: wrap(b) };
}

export function Hall({ count, fine }: { count: number; fine: boolean }) {
  const end = -(count / 2) * 8.2 - 2.2;
  const start = ENTRANCE + 5;
  const length = start - end;
  const middle = (start + end) / 2;
  const wall = useMemo(() => flutedWall(length), [length]);
  const back = useMemo(() => flutedWall(WALL * 2), []);
  const floor = useMemo(stone, []);
  return (
    <>
      {[-1, 1].map((side) => (
        <mesh key={side} geometry={wall} position={[side * WALL, 0, middle]} rotation-y={(-side * Math.PI) / 2}>
          <meshBasicMaterial vertexColors />
        </mesh>
      ))}
      <mesh geometry={back} position={[0, 0, end]}>
        <meshBasicMaterial vertexColors />
      </mesh>
      <mesh position={[0, HEIGHT, middle]} rotation-x={Math.PI / 2}>
        <planeGeometry args={[WALL * 2, length]} />
        <meshBasicMaterial color="#060504" />
      </mesh>
      <Arches count={count} end={end} />
      <mesh rotation-x={-Math.PI / 2} position={[0, 0, middle]}>
        <planeGeometry args={[WALL * 2, length]} />
        <MeshReflectorMaterial
          map={floor.color}
          roughnessMap={floor.rough}
          roughness={1}
          metalness={0.25}
          color="#ffffff"
          resolution={fine ? 1024 : 512}
          blur={[320, 90]}
          mixBlur={0.8}
          mixStrength={16}
          mixContrast={1}
          mirror={0.6}
          depthScale={0.55}
          minDepthThreshold={0.3}
          maxDepthThreshold={1.3}
          envMapIntensity={0.05}
        />
      </mesh>
      {/* What the paint reflects: a room like this one, drawn once */}
      <Environment frames={1} resolution={fine ? 512 : 256} environmentIntensity={0.8}>
        <color attach="background" args={["#040302"]} />
        <Lightformer form="ring" intensity={7} color="#fff0de" position={[0, 5, 0]} rotation-x={Math.PI / 2} scale={[7, 7, 1]} />
        <Lightformer form="rect" intensity={0.9} color="#ffe2bf" position={[0, 6.5, 0]} rotation-x={Math.PI / 2} scale={[2.4, 9, 1]} />
        {[-1, 1].map((s) => (
          <group key={s}>
            <Lightformer form="rect" intensity={0.32} color="#e2a46a" position={[s * 8, 1.6, 0]} rotation-y={(-s * Math.PI) / 2} scale={[5, 4.6, 1]} />
            <Lightformer form="rect" intensity={9} color="#ffd9a8" position={[s * 7.8, 2.2, 2.9]} rotation-y={(-s * Math.PI) / 2} scale={[0.16, 5, 1]} />
            <Lightformer form="rect" intensity={9} color="#ffd9a8" position={[s * 7.8, 2.2, -2.9]} rotation-y={(-s * Math.PI) / 2} scale={[0.16, 5, 1]} />
          </group>
        ))}
        <Lightformer form="rect" intensity={2.2} color="#eef3ff" position={[0, 2.4, 9]} rotation-y={Math.PI} scale={[9, 0.7, 1]} />
        <Lightformer form="rect" intensity={0.5} color="#ffcf98" position={[0, 1, -9]} scale={[14, 2, 1]} />
        <Lightformer form="rect" intensity={0.03} color="#8a7a66" position={[0, -2, 0]} rotation-x={-Math.PI / 2} scale={[30, 30, 1]} />
      </Environment>
    </>
  );
}
