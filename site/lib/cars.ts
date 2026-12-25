import data from "../../data/carros.json";

export interface Picture {
  id: string;
  nome: string;
}

export interface Option {
  id: string;
  nome: string;
  nota?: string;
  cor?: string;
  /** Can be chosen: its pictures exist. */
  pronta?: boolean;
}

/** A group of options where exactly one is chosen, with the place on the car it is seen from. */
export interface Category {
  id: string;
  nome: string;
  passo?: number;
  imagem?: string;
  opcoes: Option[];
}

export interface Car {
  slug: string;
  marca: string;
  nome: string;
  versao: string;
  texto: string;
  factos: [string, string][];
  motor: string;
  /** The full turn, one picture per step. Cars without it are not ready to open yet. */
  volta?: { passos: number; inicio: number };
  /** Named places in the turn. */
  vistas?: { nome: string; passo: number }[];
  detalhes?: Picture[];
  interior?: Picture[];
  categorias?: Category[];
}
export type ReadyCar = Car & Required<Pick<Car, "volta" | "vistas" | "detalhes" | "interior" | "categorias">>;

export const cars: Car[] = data.carros as unknown as Car[];

export const isReady = (car: Car): car is ReadyCar => !!(car.volta && car.vistas && car.detalhes && car.interior && car.categorias);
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
