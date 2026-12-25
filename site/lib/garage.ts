import type { Vec3 } from "./cars";

/** The garage, in metres. Visitors walk in at z = ENTRANCE and move towards negative z. */
export const BAY = 8.2;
export const AISLE = 4.7;
export const WALL = 9.6;
export const ENTRANCE = 10.5;
const TURN = 0.36;

export interface Bay {
  side: -1 | 1;
  position: Vec3;
  /** Rotation about y. The cars are modelled with the nose towards -x. */
  heading: number;
}

/** Cars alternate left and right, noses towards the entrance and turned slightly to the aisle. */
export function bay(index: number): Bay {
  const side = index % 2 === 0 ? -1 : 1;
  const row = Math.floor(index / 2);
  const heading = side < 0 ? Math.PI / 2 + TURN : Math.PI / 2 - TURN;
  return { side, position: [side * AISLE, 0, -row * BAY - (side > 0 ? BAY / 2 : 0)], heading };
}

export const depth = (count: number): number => (count / 2) * BAY + BAY;

/** Blender (z up) to the site (y up). */
export const fromBlender = ([x, y, z]: Vec3): Vec3 => [x, z, -y];

/** A point in the car's own space, seen from the garage. */
export function toGarage(b: Bay, [x, y, z]: Vec3): Vec3 {
  const c = Math.cos(b.heading);
  const s = Math.sin(b.heading);
  return [b.position[0] + x * c + z * s, b.position[1] + y, b.position[2] - x * s + z * c];
}

/** Where the camera stands to show the whole car: in the aisle, by the front corner. */
export function viewpoint(b: Bay, distance: number): Vec3 {
  return toGarage(b, [-distance * 0.72, 1.25, -b.side * distance * 0.7]);
}

export const clampWalk = (z: number, count: number): number => Math.min(ENTRANCE, Math.max(-(count / 2 - 1.2) * BAY, z));
