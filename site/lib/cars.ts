import data from "../../data/carros.json";

export interface Picture {
  id: string;
  nome: string;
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
  /** The full turn, one picture per step. Cars without it are not ready to open yet. */
  volta?: { passos: number; inicio: number };
  /** Named places in the turn. */
  vistas?: { nome: string; passo: number }[];
  detalhes?: Picture[];
  interior?: Picture[];
}
export type ReadyCar = Car & Required<Pick<Car, "volta" | "vistas" | "detalhes" | "interior">>;

export const cars: Car[] = data.carros as unknown as Car[];

export const isReady = (car: Car): car is ReadyCar => !!(car.volta && car.vistas && car.detalhes && car.interior);
export const readyCars: ReadyCar[] = cars.filter(isReady);
export const carBySlug = (slug: string): ReadyCar | undefined => readyCars.find((c) => c.slug === slug);

/** Brands in the order they first appear. */
export const brands: string[] = [...new Set(cars.map((c) => c.marca))];
export const ofBrand = (brand: string | null): Car[] => (brand ? cars.filter((c) => c.marca === brand) : cars);

export const step = (slug: string, i: number, sharp = false): string => `/carros/${slug}/volta/${i}${sharp ? "g" : ""}.webp`;
export const picture = (slug: string, id: string, small = false): string => `/carros/${slug}/${id}${small ? "-p" : ""}.webp`;
/** The catalogue pictures: 0 is the still one, the others turn the car a little. */
export const CARD_STEPS = 13;
export const card = (slug: string, i = 0): string => `/carros/${slug}/catalogo/${i}.webp`;
