import pictures from "../../data/camadas.json";
import data from "../../data/carros.json";

/** Where the site stands when it is not at the root of its address, as on GitHub Pages. */
const BASE = process.env.NEXT_PUBLIC_BASE ?? "";

export interface Picture {
  id: string;
  nome: string;
  /** Which part stays when the window is wider than the picture: 0 is its top and 100 its bottom. */
  foco?: number;
}

/** A photograph of the car. The ones that show what sets it apart say what that is. */
export interface Photo {
  imagem: string;
  nome: string;
  titulo?: string;
  texto?: string;
}

export interface Option {
  id: string;
  nome: string;
  nota?: string;
  /** Without it the option has a small picture. */
  cor?: string;
  /** In cents, on top of the base price. */
  preco: number;
}

/** A group of options where exactly one is chosen. */
export interface Category {
  id: string;
  nome: string;
  /** Part of the car it is shown with in the configurator. */
  zona: string;
  /** The close-up that shows it best. */
  imagem?: string;
  opcoes: Option[];
}

/** A point on the floor of the film of the launch, and how long a metre is there, all in parts of the size of the film. */
export type Spot = [x: number, y: number, metre: number];

export interface Car {
  slug: string;
  marca: string;
  nome: string;
  /** The short name, in large flat letters behind the car. */
  letras: string;
  versao: string;
  /** The colour of its name on the wall, close to its paint. */
  tom: string;
  /**
   * The film of the launch, different for every car. Where the driven tyres touch the floor, the one near the camera and the
   * one behind the car; the moment the car starts to move; the moment the smoke starts and how thick it is, 0 for none.
   */
  arranque: { perto: Spot; longe: Spot; parte: number; fumo: [from: number, thick: number] };
  /** How far the page goes down while the car leaves, in heights of the window. Less is a faster car. */
  percurso: number;
  /** Official sizes in millimetres; the ones we did not find are missing. The width is without mirrors. */
  medidas: {
    comprimento?: number;
    largura: number;
    altura?: number;
    eixos: number;
    /** Between the middles of the tyres, front and rear. */
    vias?: [front: number, rear: number];
    /** From the floor to the lowest part. */
    livre?: number;
    /** From the axles to the ends of the car. */
    consolas?: [front: number, rear: number];
    pneus?: [front: string, rear: string];
    /** In metres, and in litres. */
    viragem?: number;
    mala?: number;
  };
  /** Where the car is in its drawing from the side: nose, tail and middle of the front wheel, from 0 to 1. */
  desenho: { nariz: number; cauda: number; roda: number };
  /** The car stands in the wind tunnel instead of on the sheet of drawings; the air goes up to this many km/h. */
  tunel?: number;
  texto: string;
  factos: [string, string][];
  motor: string;
  /** Folder in the repository with the finished pictures of this car. */
  fonte: string;
  uso: string;
  caixa: string;
  tipoCaixa: string;
  tracao: string;
  combustivel: string;
  lugares: number;
  /** The driver sits on the right. */
  volanteDireita?: boolean;
  cor: string;
  fotos: Photo[];
  /** The full turn, one picture per step. Cars without it are not ready to open yet. */
  volta?: { passos: number; inicio: number };
  /** Named places in the turn. */
  vistas?: { nome: string; passo: number }[];
  detalhes?: Picture[];
  interior?: Picture[];
  categorias?: Category[];
  /** The parts that are laid over the pictures of the car, and the categories that change them. */
  camadas?: Partial<Record<"rodas" | "interior", string[]>>;
  /** In cents. Made up: this is a portfolio project. */
  precoBase?: number;
}
export type ReadyCar = Car & Required<Pick<Car, "volta" | "vistas" | "detalhes" | "interior" | "categorias" | "precoBase">>;

export const cars: Car[] = data.carros as unknown as Car[];

/** Has a configurator: everything is written down and its pictures are there, which pictures.py notes in camadas.json. */
export const isReady = (car: Car): car is ReadyCar => !!(car.slug in pictures && car.volta && car.vistas && car.detalhes && car.interior && car.categorias && car.precoBase);
export const readyCars: ReadyCar[] = cars.filter(isReady);
export const anyCar = (slug: string): Car | undefined => cars.find((c) => c.slug === slug);
export const readyCar = (slug: string): ReadyCar | undefined => readyCars.find((c) => c.slug === slug);

/** Brands in the order they first appear. */
export const brands: string[] = [...new Set(cars.map((c) => c.marca))];
export const ofBrand = (brand: string): Car[] => cars.filter((c) => c.marca === brand);


export const folder = (slug: string): string => `${BASE}/carros/${slug}`;
/** One step of the walk round the car, in one paint. */
export const step = (slug: string, paint: string, i: number): string => `${BASE}/carros/${slug}/${paint}/volta/${i}.webp`;
/** The small picture of an option of the configurator. */
export const swatch = (slug: string, category: string, option: string): string => `${folder(slug)}/opcoes/${category}-${option}.webp`;
/** The logo of a brand. */
export const emblem = (brand: string): string => `${BASE}/marcas/${brand.toLowerCase()}.webp`;
/** The films of a car from the side are 16:9, but only these rows have something in them. */
export const FRAME = { top: 0.3, bottom: 0.92 } as const;
/** The film of the launch: the car standing, its wheels spinning and the car leaving. */
export const LAUNCH_STEPS = 160;
export const launchFrame = (slug: string, i: number): string => `${BASE}/carros/${slug}/arranque/${i}.webp`;
/** The car coming in fast, braking and stopping where the launch starts. */
export const entrance = (slug: string): string => `${BASE}/carros/${slug}/entrada.webm`;
/** The car rolling in, stopping, and pulling away again; and the second in which it stands still. */
export const parking = (slug: string): string => `${BASE}/carros/${slug}/chegada.webm`;
/** The same way for phones, to be dragged along: the car on black above, and below it how solid every point is. */
export const dragging = (slug: string): string => `${BASE}/carros/${slug}/arrasto.mp4`;
export const PARKED = 3.2;
/** The film with the best angles of a car, and the picture shown before it starts. */
export const clip = (slug: string): string => `${BASE}/carros/${slug}/video.mp4`;
/** The same film for phones, a good deal lighter. */
export const clipSmall = (slug: string): string => `${BASE}/carros/${slug}/video-p.mp4`;
export const clipCover = (slug: string): string => `${BASE}/carros/${slug}/video.webp`;
/**
 * What the driver sees, as a part of a picture that would go all round: where that part starts and ends, from 0 to 1, across
 * from behind on the left and down from straight up. The same numbers are in views.py (SEEN), there from the bottom.
 */
export const SEEN = { left: 0.02, right: 0.98, top: 0.07, bottom: 0.84 } as const;
export const allRound = (slug: string): string => `${BASE}/carros/${slug}/dentro.webp`;
/** The car in white lines, without perspective (blueprint.py). */
export const DRAWINGS = ["lado", "frente", "tras", "cima"] as const;
export const drawing = (slug: string, side: (typeof DRAWINGS)[number]): string => `${BASE}/carros/${slug}/desenho/${side}.webp`;
/** The wind tunnel, as tunnel.py and airflow.py make it: metres, and the size and the ends of the table with the paths of the air. */
export const AIR = { wide: 8.4, floor: 0.235, nozzles: [0.045, 0.19, 0.36, 0.56, 0.79, 1.05], columns: 320, rows: 192, top: 1.6, most: 4, longest: 12 } as const;
export const tunnel = (slug: string, file: "fundo.webp" | "carro.webp" | "ar.bin"): string => `${BASE}/carros/${slug}/tunel/${file}`;
/** The smoke of a tyre, the same for every car, as long as the launch. In metres: how wide the picture is and where the tyre stands in it. */
export const SMOKE = { steps: 120, wide: 6.75, from: 5.25, shape: 2 } as const;
export const smoke = (i: number): string => `${BASE}/fumo/${i}.webp`;
/** The car alone turning from its nose, 0, to three quarters. */
export const NOSE_STEPS = 85;
export const nose = (slug: string, i: number): string => `${BASE}/carros/${slug}/giro/${i}.webp`;
/** The big side view. */
export const profile = (slug: string): string => `${BASE}/carros/${slug}/perfil.webp`;
/** The car alone on a transparent background. */
export type Side = "lado" | "frente-lado" | "frente" | "traseira";
export const cutout = (slug: string, side: Side): string => `${BASE}/carros/${slug}/recorte/${side}.webp`;
/** "p" is the small one of the strip and "m" the one for phones. */
export const photo = (slug: string, id: string, size?: "p" | "m"): string => `${BASE}/carros/${slug}/fotos/${id}${size ? `-${size}` : ""}.webp`;
/** The picture that goes with a link to the car. */
export const card = (slug: string): string => `${BASE}/carros/${slug}/catalogo/0.webp`;
