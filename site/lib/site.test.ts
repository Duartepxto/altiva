import { existsSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { brands, card, CARD_STEPS, carBySlug, cars, ofBrand, picture, readyCars, step } from "./cars";
import { choose, standard, summary } from "./config";
import { loadOrder, nearest, shortest, wrap } from "./turn";

const exists = (url: string) => existsSync(path.join(__dirname, "../public", url));

describe("catalogue", () => {
  it("has unique slugs that work in an address", () => {
    expect(new Set(cars.map((c) => c.slug)).size).toBe(cars.length);
    for (const c of cars) expect(c.slug).toMatch(/^[a-z0-9-]+$/);
  });
  it("filters by brand without losing a car", () => {
    expect(ofBrand(null)).toHaveLength(cars.length);
    expect(brands.flatMap((b) => ofBrand(b))).toHaveLength(cars.length);
  });
  it("only opens cars that are ready", () => {
    expect(carBySlug("porsche-911-gt3-rs")?.nome).toBe("911 GT3 RS");
    expect(carBySlug("nope")).toBeUndefined();
  });
});

describe("pictures", () => {
  it.each(cars.map((c) => c.slug))("the catalogue has every picture of %s", (slug) => {
    for (let i = 0; i < CARD_STEPS; i++) expect(exists(card(slug, i)), card(slug, i)).toBe(true);
  });
  it.each(readyCars)("$slug has its turn, details and cabin", (c) => {
    for (let i = 0; i < c.volta.passos; i++) for (const sharp of [false, true]) expect(exists(step(c.slug, i, sharp)), step(c.slug, i, sharp)).toBe(true);
    for (const p of [...c.detalhes, ...c.interior]) for (const small of [false, true]) expect(exists(picture(c.slug, p.id, small)), p.id).toBe(true);
    for (const v of c.vistas) expect(v.passo).toBeLessThan(c.volta.passos);
  });
});

describe("configuration", () => {
  const { categorias, volta, detalhes, interior } = readyCars[0]!;
  it("starts complete, with only ready options", () => {
    const all = summary(categorias, standard(categorias));
    expect(all.map((s) => s.category.id)).toEqual(categorias.map((c) => c.id));
    for (const s of all) expect(s.option.pronta).toBe(true);
  });
  it("keeps one choice per category and refuses what is not ready", () => {
    const two = [{ id: "a", nome: "A", opcoes: [{ id: "x", nome: "X", pronta: true }, { id: "y", nome: "Y", pronta: true }, { id: "z", nome: "Z" }] }];
    const start = standard(two);
    expect(choose(two, start, "a", "y")).toEqual({ a: "y" });
    expect(choose(two, start, "a", "z")).toBe(start);
    expect(choose(two, start, "a", "nope")).toBe(start);
    expect(choose(two, start, "nope", "x")).toBe(start);
  });
  it("shows every category somewhere on the car", () => {
    const pictures = [...detalhes, ...interior].map((p) => p.id);
    for (const c of categorias) {
      if (c.imagem !== undefined) expect(pictures).toContain(c.imagem);
      else expect(c.passo).toBeLessThan(volta.passos);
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
});
