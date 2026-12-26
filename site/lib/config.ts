import type { Category, Option } from "./cars";

/** The chosen option of each category, by id. */
export type Config = Readonly<Record<string, string>>;

/** The car as it leaves the factory: the first ready option of every category. */
export function standard(categories: Category[]): Config {
  return Object.fromEntries(
    categories.map((c) => {
      const first = c.opcoes.find((o) => o.pronta);
      if (!first) throw new Error(`No ready option in ${c.id}`);
      return [c.id, first.id];
    }),
  );
}

/** Picks one option. Anything unknown or not ready leaves the configuration as it was. */
export function choose(categories: Category[], config: Config, category: string, option: string): Config {
  const found = categories.find((c) => c.id === category)?.opcoes.find((o) => o.id === option);
  return found?.pronta ? { ...config, [category]: option } : config;
}

/** What was chosen, in the order of the page. */
export function summary(categories: Category[], config: Config): { category: Category; option: Option }[] {
  return categories.flatMap((category) => {
    const option = category.opcoes.find((o) => o.id === config[category.id]);
    return option ? [{ category, option }] : [];
  });
}

/** Base price plus everything chosen, in cents. The order, when there is one, is priced again on the server. */
export const total = (base: number, categories: Category[], config: Config): number => summary(categories, config).reduce((sum, { option }) => sum + option.preco, base);

/** What an option adds to the price. */
export const extra = (cents: number): string => (cents ? `+ ${money(cents)}` : "Incluído");
export const money = (cents: number): string => (cents / 100).toLocaleString("pt-PT", { style: "currency", currency: "EUR" });

/** Keeps only what still exists and can be chosen, so an old saved car never breaks the page. */
export function restore(categories: Category[], saved: unknown): Config {
  const start = standard(categories);
  if (typeof saved !== "object" || saved === null) return start;
  return Object.entries(saved).reduce<Config>((now, [category, option]) => (typeof option === "string" ? choose(categories, now, category, option) : now), start);
}
