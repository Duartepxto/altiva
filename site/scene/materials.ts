import { Box3, Color, Mesh, MeshPhysicalMaterial, MeshStandardMaterial, Vector3, type Object3D, type Texture } from "three";
import type { Paint } from "@/lib/cars";

/** What the exported car looked like, so the original paint and dark lamps can always come back. */
interface Saved {
  color: Color;
  map: Texture | null;
  normalMap: Texture | null;
  metalness: number;
  roughness: number;
  ior: number;
  specular: Color;
}

interface Lamp {
  material: MeshStandardMaterial;
  off: number;
  offColor: Color;
  on: number;
  onColor: Color;
}

export interface CarModel {
  scene: Object3D;
  centre: Vector3;
  size: Vector3;
  setPaint: (paint: Paint) => void;
  setLamps: (level: number) => void;
  /** Frees the memory on the graphics card. */
  dispose: () => void;
}

const ready = new WeakMap<Object3D, CarModel>();
const WHITE = new Color(1, 0.96, 0.9);
const RED = new Color(1, 0.02, 0.012);

function lampOf(name: string, material: MeshStandardMaterial): Lamp {
  const red = /tail|brake|rear|rain/.test(name);
  const strength = /projector|beam/.test(name) ? 60 : /plate/.test(name) ? 2 : red ? 7 : 14;
  return {
    material,
    off: material.emissiveIntensity,
    offColor: material.emissive.clone(),
    on: /brake|third/.test(name) ? 0.3 : strength,
    onColor: red ? RED : WHITE,
  };
}

/** Real refraction needs an extra render of the whole garage for every car. Dark see-through glass looks the same here. */
function plainGlass(m: MeshPhysicalMaterial, lens: boolean): void {
  m.transmission = 0;
  m.transparent = true;
  m.opacity = lens ? 0.12 : 0.34;
  m.color.multiplyScalar(lens ? 0.3 : 0.12);
  m.roughness = 0.02;
  m.depthWrite = false;
}

/** Prepares a loaded car once. */
export function prepare(scene: Object3D): CarModel {
  const known = ready.get(scene);
  if (known) return known;
  const paintwork: { material: MeshPhysicalMaterial; saved: Saved }[] = [];
  const lamps: Lamp[] = [];
  const seen = new Set<string>();
  scene.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    o.raycast = () => undefined;
    const m: unknown = o.material;
    if (!(m instanceof MeshStandardMaterial) || seen.has(m.uuid)) return;
    seen.add(m.uuid);
    const name = o.name.split("__")[1] ?? m.name;
    if (m instanceof MeshPhysicalMaterial && m.transmission > 0) plainGlass(m, !/^(glass|window|windscreen)/.test(name));
    if (name.startsWith("lit_")) lamps.push(lampOf(name, m));
    if (/^paint(?!_dark)/.test(name) && m instanceof MeshPhysicalMaterial)
      paintwork.push({
        material: m,
        saved: { color: m.color.clone(), map: m.map, normalMap: m.normalMap, metalness: m.metalness, roughness: m.roughness, ior: m.ior, specular: m.specularColor.clone() },
      });
  });
  const box = new Box3().setFromObject(scene);
  const model: CarModel = {
    scene,
    centre: box.getCenter(new Vector3()),
    size: box.getSize(new Vector3()),
    setPaint(paint) {
      for (const { material: m, saved } of paintwork) {
        if (paint.hex) {
          m.color.set(paint.hex);
          m.map = null;
          m.metalness = paint.metal ?? 0;
          m.roughness = 0.38;
          m.ior = 1.5;
          m.specularColor.setRGB(1, 1, 1);
        } else {
          m.color.copy(saved.color);
          m.map = saved.map;
          m.metalness = saved.metalness;
          m.roughness = saved.roughness;
          m.ior = saved.ior;
          m.specularColor.copy(saved.specular);
        }
        m.needsUpdate = true;
      }
    },
    dispose() {
      scene.traverse((o) => {
        if (!(o instanceof Mesh)) return;
        o.geometry.dispose();
        const m: unknown = o.material;
        if (!(m instanceof MeshStandardMaterial)) return;
        for (const t of [m.map, m.normalMap, m.roughnessMap, m.metalnessMap, m.emissiveMap]) t?.dispose();
        m.dispose();
      });
      ready.delete(scene);
    },
    setLamps(level) {
      for (const l of lamps) {
        l.material.emissive.lerpColors(l.offColor, l.onColor, level);
        l.material.emissiveIntensity = l.off + (l.on - l.off) * level;
      }
    },
  };
  ready.set(scene, model);
  return model;
}
