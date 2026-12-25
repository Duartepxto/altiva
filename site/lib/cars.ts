import data from "../../data/carros.json";

export interface Picture {
  id: string;
  nome: string;
}

export interface Highlight {
  imagem: string;
  titulo: string;
  texto: string;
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
  /** Folder in the repository with the finished pictures of this car. */
  fonte: string;
  uso: string;
  caixa: string;
  tipoCaixa: string;
  tracao: string;
  destaques: Highlight[];
  galeria: Picture[];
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
export const anyCar = (slug: string): Car | undefined => cars.find((c) => c.slug === slug);
export const readyCar = (slug: string): ReadyCar | undefined => readyCars.find((c) => c.slug === slug);

/** Brands in the order they first appear. */
export const brands: string[] = [...new Set(cars.map((c) => c.marca))];
export const ofBrand = (brand: string): Car[] => cars.filter((c) => c.marca === brand);

/** What is shown after a car: the others of its brand first. */
export const others = (car: Car, count: number): Car[] =>
  cars
    .filter((c) => c !== car)
    .sort((a, b) => Number(b.marca === car.marca) - Number(a.marca === car.marca))
    .slice(0, count);

export const step = (slug: string, i: number, sharp = false): string => `/carros/${slug}/volta/${i}${sharp ? "g" : ""}.webp`;
export const picture = (slug: string, id: string, small = false): string => `/carros/${slug}/${id}${small ? "-p" : ""}.webp`;
export const pagePicture = (slug: string, id: string): string => `/carros/${slug}/pagina/${id}.webp`;
/** The catalogue pictures: 0 is the still one, the others turn the car a little. */
export const CARD_STEPS = 13;
export const card = (slug: string, i = 0): string => `/carros/${slug}/catalogo/${i}.webp`;
