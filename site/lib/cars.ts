import data from "../../data/carros.json";

export type Vec3 = [number, number, number];

export interface Paint {
  id: string;
  nome: string;
  /** Missing on the original paint, which each car brings with it. */
  hex?: string;
  metal?: number;
}

export interface Car {
  slug: string;
  marca: string;
  nome: string;
  versao: string;
  /** Swatch for the original paint. */
  original: string;
  texto: string;
  factos: [string, string][];
  motor: string;
  /** Where the driver sits and looks, in the coordinates of the Blender file (metres, z up). */
  olhos: { de: Vec3; para: Vec3 };
}

export const cars = data.carros as Car[];
export const paints = data.cores as Paint[];
export const ORIGINAL = "original";

export const carBySlug = (slug: string | null | undefined): Car | undefined => cars.find((c) => c.slug === slug);

/** The car a number of places away, going round at both ends. */
export function neighbour(slug: string, step: number): Car {
  const at = cars.findIndex((c) => c.slug === slug);
  const next = cars[(((at + step) % cars.length) + cars.length) % cars.length];
  if (at < 0 || !next) throw new Error(`Unknown car: ${slug}`);
  return next;
}
