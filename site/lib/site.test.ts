import { existsSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { anyCar, brands, cabin, card, CARD_STEPS, cars, cutout, detail, emblem, isReady, next, nose, NOSE_STEPS, ofBrand, pagePicture, profile, readyCar, readyCars, SMOKE, smoke, step, wheel } from "./cars";
import { choose, restore, standard, summary, total } from "./config";
import { compare, count, FILTERS, matching, toggle, values } from "./filters";
import { convoy, launch } from "./launch";
import { loadOrder, nearest, nearestOf, shortest, wrap } from "./turn";

const exists = (url: string) => existsSync(path.join(__dirname, "../public", url));

describe("catalogue", () => {
  it("has unique slugs that work in an address", () => {
    expect(new Set(cars.map((c) => c.slug)).size).toBe(cars.length);
    for (const c of cars) expect(c.slug).toMatch(/^[a-z0-9-]+$/);
  });
  it("puts every car in one brand", () => {
    expect(brands.flatMap((b) => ofBrand(b))).toHaveLength(cars.length);
  });
  it("only opens cars that are ready", () => {
    expect(readyCar("porsche-911-gt3-rs")?.nome).toBe("911 GT3 RS");
    expect(readyCar("nope")).toBeUndefined();
    for (const c of cars) expect(readyCar(c.slug) !== undefined).toBe(isReady(c));
  });
  it("goes from car to car until all have been seen", () => {
    let car = cars[0]!;
    const seen = new Set<string>();
    for (let i = 0; i < cars.length; i++) seen.add((car = next(car)).slug);
    expect(seen.size).toBe(cars.length);
    expect(car).toBe(cars[0]);
  });
});

describe("filters", () => {
  it("shows everything when nothing is ticked", () => {
    expect(matching(cars, {})).toEqual(cars);
    expect(matching(cars, toggle(toggle({}, "marca", "BMW"), "marca", "BMW"))).toEqual(cars);
  });
  it("adds inside a filter and narrows between filters", () => {
    const two = toggle(toggle({}, "marca", "BMW"), "marca", "Honda");
    expect(matching(cars, two)).toHaveLength(ofBrand("BMW").length + ofBrand("Honda").length);
    expect(matching(cars, toggle(two, "tracao", "Dianteira")).map((c) => c.slug)).toEqual(["honda-accord-tourer"]);
  });
  it("counts what a value would show", () => {
    for (const { id } of FILTERS) expect(values(cars, id).reduce((n, v) => n + count(cars, {}, id, v), 0)).toBe(cars.length);
    expect(count(cars, { marca: ["Ferrari"] }, "uso", "Estrada")).toBe(0);
  });
  it("compares up to three cars", () => {
    const three = ["a", "b", "c"].reduce<readonly string[]>(compare, []);
    expect(three).toEqual(["a", "b", "c"]);
    expect(compare(three, "d")).toBe(three);
    expect(compare(three, "b")).toEqual(["a", "c"]);
  });
});

describe("driving", () => {
  const steps = Array.from({ length: 101 }, (_, i) => i / 100);
  it("a car starts still and ends out of the window, with nothing left behind", () => {
    expect(launch(0, 1.3)).toMatchObject({ away: 0, slip: 0, smoke: 0, thick: 0 });
    expect(launch(1, 1.3)).toMatchObject({ away: 1.3, thick: 0 });
  });
  it("the wheels spin and smoke before the car moves, and nothing ever goes back", () => {
    const early = launch(0.18, 1.3);
    expect(early.away).toBe(0);
    expect(early.slip).toBeGreaterThan(3);
    expect(early.thick).toBeGreaterThan(0);
    steps.slice(1).forEach((p, i) => {
      const [a, b] = [launch(steps[i]!, 1.3), launch(p, 1.3)];
      expect(b.away).toBeGreaterThanOrEqual(a.away);
      expect(b.slip).toBeGreaterThanOrEqual(a.slip);
    });
  });
  it("shows the cars of a brand one after the other, always moving forward", () => {
    for (const last of [0, 2]) {
      expect(convoy(-1, 0, last)).toBe(-1);
      for (let i = 0; i <= last; i++) {
        expect(convoy(last ? i / last : 0, i, last)).toBe(0);
        steps.slice(1).forEach((p, k) => expect(convoy(p, i, last)).toBeGreaterThanOrEqual(convoy(steps[k]!, i, last)));
      }
    }
  });
  it("knows where the wheels of every car are", () => {
    for (const { rodas } of cars) {
      expect(rodas.frente[0]).toBeGreaterThan(rodas.tras[0]);
      for (const [x, y, r] of Object.values(rodas)) expect([x > r, x < 1 - r, y > r, y + r < 952 / 2560, r > 0.04, r < 0.09]).toEqual(Array(6).fill(true));
    }
  });
});

describe("pictures", () => {
  it("has every picture of the smoke", () => {
    for (let i = 0; i < SMOKE.steps; i++) expect(exists(smoke(i)), smoke(i)).toBe(true);
  });
  it.each(cars.map((c) => [c.slug, c.marca]))("has the opening of %s: profile, wheels, turn and logo", (slug, brand) => {
    for (const url of [profile(slug), emblem(brand), wheel(slug, "frente"), wheel(slug, "tras"), ...Array.from({ length: NOSE_STEPS }, (_, i) => nose(slug, i))]) expect(exists(url), url).toBe(true);
  });
  it.each(cars.map((c) => c.slug))("the catalogue has every picture of %s", (slug) => {
    for (let i = 0; i < CARD_STEPS; i++) expect(exists(card(slug, i)), card(slug, i)).toBe(true);
  });
  it.each(cars)("the page of $slug has every picture", (c) => {
    for (const id of ["atelier-side", "atelier-rear34", ...c.destaques.map((h) => h.imagem), ...c.galeria.map((p) => p.id)]) expect(exists(pagePicture(c.slug, id)), id).toBe(true);
  });
  it.each(cars.map((c) => c.slug))("%s is cut out from every side", (slug) => {
    for (const side of ["lado", "frente-lado", "frente", "traseira"] as const) expect(exists(cutout(slug, side)), side).toBe(true);
  });
  it.each(readyCars)("$slug has its cabin and every paint from every step", (c) => {
    for (const p of c.interior) for (const small of [false, true]) expect(exists(cabin(c.slug, p.id, small)), p.id).toBe(true);
    for (const v of c.vistas) expect(v.passo).toBeLessThan(c.volta.passos);
    for (const paint of c.categorias.find((x) => x.id === "pintura")!.opcoes.filter((o) => o.pronta)) {
      for (let i = 0; i < c.volta.passos; i++) expect(exists(step(c.slug, paint.id, i)), step(c.slug, paint.id, i)).toBe(true);
      for (const p of c.detalhes) for (const small of [false, true]) expect(exists(detail(c.slug, paint.id, p.id, small)), p.id).toBe(true);
    }
  });
});

describe("configuration", () => {
  const { categorias, detalhes, interior, precoBase } = readyCars[0]!;
  const two = [{ id: "a", nome: "A", zona: "Z", opcoes: [{ id: "x", nome: "X", preco: 0, pronta: true }, { id: "y", nome: "Y", preco: 250, pronta: true }, { id: "z", nome: "Z", preco: 900 }] }];
  it("starts complete, with only ready options", () => {
    const all = summary(categorias, standard(categorias));
    expect(all.map((s) => s.category.id)).toEqual(categorias.map((c) => c.id));
    for (const s of all) expect(s.option.pronta).toBe(true);
  });
  it("keeps one choice per category and refuses what is not ready", () => {
    const start = standard(two);
    expect(choose(two, start, "a", "y")).toEqual({ a: "y" });
    expect(choose(two, start, "a", "z")).toBe(start);
    expect(choose(two, start, "a", "nope")).toBe(start);
    expect(choose(two, start, "nope", "x")).toBe(start);
  });
  it("adds the chosen options to the base price", () => {
    expect(total(1000, two, standard(two))).toBe(1000);
    expect(total(1000, two, { a: "y" })).toBe(1250);
    expect(total(precoBase, categorias, standard(categorias))).toBe(precoBase);
  });
  it("reads a saved car and drops what no longer exists", () => {
    expect(restore(two, { a: "y" })).toEqual({ a: "y" });
    for (const bad of [null, 3, "x", {}, { a: "gone" }, { a: "z" }, { other: "x" }, { a: 1 }]) expect(restore(two, bad)).toEqual({ a: "x" });
  });
  it("shows every category somewhere on the car", () => {
    const pictures = [...detalhes, ...interior].map((p) => p.id);
    for (const c of categorias) {
      if (c.id === "pintura") expect(c.imagem).toBeUndefined(); // seen from everywhere: choosing it never moves the view
      else expect(pictures).toContain(c.imagem);
      expect(c.zona).toBeTruthy();
    }
  });
});

describe("turn", () => {
  it("goes round in both directions", () => {
    expect(wrap(145, 144)).toBe(1);
    expect(wrap(-1, 144)).toBe(143);
  });
  it("takes the shortest way", () => {
    expect(shortest(140, 4, 144)).toBe(8);
    expect(shortest(4, 140, 144)).toBe(-8);
  });
  it("loads every step once, starting with the one on screen", () => {
    const order = loadOrder(144, 14);
    expect(order[0]).toBe(14);
    expect(new Set(order).size).toBe(144);
    expect(order).toHaveLength(144);
  });
  it("shows the closest step while the others load", () => {
    const loaded = new Set([0, 12, 140]);
    expect(nearest(5, 144, (i) => loaded.has(i))).toBe(0);
    expect(nearest(143, 144, (i) => loaded.has(i))).toBe(0);
    expect(nearest(135, 144, (i) => loaded.has(i))).toBe(140);
    expect(nearest(5, 144, () => false)).toBeNull();
  });

  it("finds the closest picture that loaded in a list that ends", () => {
    expect(nearestOf([undefined, 1, undefined, undefined, 1], 3)).toBe(4);
    expect(nearestOf([1, undefined, 1], 0.4)).toBe(0);
    expect(nearestOf([undefined], 0)).toBeNull();
  });
});
