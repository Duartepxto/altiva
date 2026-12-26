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
  /** Heading it is listed under, inside its category. */
  grupo?: string;
  /** In cents, on top of the base price. */
  preco: number;
  /** Picture of the car that shows it. */
  imagem?: string;
  /** Can be chosen: its pictures exist. */
  pronta?: boolean;
}

/** A group of options where exactly one is chosen. */
export interface Category {
  id: string;
  nome: string;
  /** Part of the car it is shown with in the configurator. */
  zona: string;
  imagem?: string;
  opcoes: Option[];
}

export type Wheel = [x: number, y: number, radius: number];

export interface Car {
  slug: string;
  marca: string;
  nome: string;
  /** The short name, in large flat letters behind the car. */
  letras: string;
  versao: string;
  /** Background that goes with its paint. */
  tom: string;
  /** Where the wheels are in the side view: across, down and radius, all in widths of that picture. */
  rodas: { frente: Wheel; tras: Wheel };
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
  /** In cents. Made up: this is a portfolio project. */
  precoBase?: number;
}
export type ReadyCar = Car & Required<Pick<Car, "volta" | "vistas" | "detalhes" | "interior" | "categorias" | "precoBase">>;

export const cars: Car[] = data.carros as unknown as Car[];

export const isReady = (car: Car): car is ReadyCar => !!(car.volta && car.vistas && car.detalhes && car.interior && car.categorias && car.precoBase);
export const readyCars: ReadyCar[] = cars.filter(isReady);
export const anyCar = (slug: string): Car | undefined => cars.find((c) => c.slug === slug);
export const readyCar = (slug: string): ReadyCar | undefined => readyCars.find((c) => c.slug === slug);

/** Brands in the order they first appear. */
export const brands: string[] = [...new Set(cars.map((c) => c.marca))];
export const ofBrand = (brand: string): Car[] => cars.filter((c) => c.marca === brand);

/** The car shown after another one, going round the list. */
export const next = (car: Car): Car => cars[(cars.indexOf(car) + 1) % cars.length]!;

/** One step of the walk round the car, in one paint. */
export const step = (slug: string, paint: string, i: number): string => `/carros/${slug}/${paint}/volta/${i}.webp`;
/** Details change with the paint; the cabin does not. */
export const detail = (slug: string, paint: string, id: string, small = false): string => `/carros/${slug}/${paint}/${id}${small ? "-p" : ""}.webp`;
export const cabin = (slug: string, id: string, small = false): string => `/carros/${slug}/interior/${id}${small ? "-p" : ""}.webp`;
/** The logo of a brand. */
export const emblem = (brand: string): string => `/marcas/${brand.toLowerCase()}.webp`;
/** The two wheels that show from the side, each in one sheet with every position of a full turn. */
export const WHEEL = { steps: 60, across: 10 } as const;
export const wheel = (slug: string, end: "frente" | "tras"): string => `/carros/${slug}/rodas/${end}.webp`;
/** The smoke of a tyre, the same for every car. It shows `wide` widths of the side view and starts at `from` of its own width. */
export const SMOKE = { steps: 60, wide: 5.4 / 5.416, from: 4.2 / 5.4, shape: 2 } as const;
export const smoke = (i: number): string => `/fumo/${i}.webp`;
/** The car alone turning from its nose, 0, to three quarters. */
export const NOSE_STEPS = 15;
export const nose = (slug: string, i: number): string => `/carros/${slug}/giro/${i}.webp`;
/** The big side view that opens the page of a car. */
export const profile = (slug: string): string => `/carros/${slug}/perfil.webp`;
/** The car alone on a transparent background. */
export type Side = "lado" | "frente-lado" | "frente" | "traseira";
export const cutout = (slug: string, side: Side): string => `/carros/${slug}/recorte/${side}.webp`;
export const pagePicture = (slug: string, id: string): string => `/carros/${slug}/pagina/${id}.webp`;
/** The catalogue pictures: 0 is the still one, the others turn the car a little. */
export const CARD_STEPS = 13;
export const card = (slug: string, i = 0): string => `/carros/${slug}/catalogo/${i}.webp`;
