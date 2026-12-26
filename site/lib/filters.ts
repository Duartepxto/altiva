import type { Car } from "./cars";

/** The filters of the car list, in the order of the page. */
export const FILTERS = [
  { id: "marca", nome: "Marca" },
  { id: "uso", nome: "Uso" },
  { id: "tipoCaixa", nome: "Caixa de velocidades" },
  { id: "tracao", nome: "Tração" },
] as const;
export type FilterId = (typeof FILTERS)[number]["id"];
export type Chosen = Partial<Record<FilterId, readonly string[]>>;

/** The values that exist, in the order they first appear. */
export const values = (cars: Car[], id: FilterId): string[] => [...new Set(cars.map((c) => c[id]))];

/** Ticks or unticks one value. */
export function toggle(chosen: Chosen, id: FilterId, value: string): Chosen {
  const now = chosen[id] ?? [];
  return { ...chosen, [id]: now.includes(value) ? now.filter((v) => v !== value) : [...now, value] };
}

/** Values of the same filter add up; different filters narrow the list. */
export const matching = (cars: Car[], chosen: Chosen): Car[] => cars.filter((c) => FILTERS.every(({ id }) => !chosen[id]?.length || chosen[id].includes(c[id])));

/** How many cars a value would show, given what the other filters already ask for. */
export const count = (cars: Car[], chosen: Chosen, id: FilterId, value: string): number => matching(cars, { ...chosen, [id]: [value] }).length;

export const MOST_COMPARED = 3;
/** Adds or removes a car from the comparison, up to the limit. */
export function compare(slugs: readonly string[], slug: string): readonly string[] {
  if (slugs.includes(slug)) return slugs.filter((s) => s !== slug);
  return slugs.length < MOST_COMPARED ? [...slugs, slug] : slugs;
}
