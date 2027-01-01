import all from "../../data/camadas.json";
import { folder, type ReadyCar } from "./cars";
import { standard, type Config } from "./config";

/** A picture and where its corner goes. The first one of a list fills the frame and the others lie on it. */
export interface Layer {
  src: string;
  x: number;
  y: number;
}
type Part = "rodas" | "interior" | "pintura";
/** Where the layers of each part go in every picture, by its step in the turn or its name. Written by pictures.py. */
export type Boxes = Partial<Record<Part, Record<string, [x: number, y: number]>>>;

export const boxesOf = (slug: string): Boxes => (all as unknown as Record<string, Boxes>)[slug] ?? {};

/** The name of a part of the car as chosen: "preto-vermelhas" are black wheels with red calipers. */
const chosen = (car: ReadyCar, part: "rodas" | "interior", config: Config): string => car.camadas?.[part]?.map((c) => config[c]).join("-") ?? "";

/** The pictures that together show the car as chosen, at a step of the turn (a number) or in a close-up (its name). */
export function layers(car: ReadyCar, boxes: Boxes, config: Config, place: number | string): Layer[] {
  const first = standard(car.categorias);
  const paint = config.pintura ?? "";
  const file = typeof place === "number" ? `volta/${place}` : place;
  const over = (part: Part, name: string, original: string, dir: string): Layer[] => {
    const at = boxes[part]?.[place];
    return at && name !== original ? [{ src: `${folder(car.slug)}/${dir}${name}/${file}.webp`, x: at[0], y: at[1] }] : [];
  };
  const [seats, wheels] = [chosen(car, "interior", config), chosen(car, "rodas", config)];
  if (car.interior.some((p) => p.id === place)) {
    return [{ src: `${folder(car.slug)}/interior/${seats || "serie"}/${file}.webp`, x: 0, y: 0 }, ...over("pintura", paint, first.pintura ?? "", "")];
  }
  return [
    { src: `${folder(car.slug)}/${paint}/${file}.webp`, x: 0, y: 0 },
    ...over("interior", seats, chosen(car, "interior", first), "interior/"),
    ...over("rodas", wheels, chosen(car, "rodas", first), "rodas/"),
  ];
}
