import { existsSync, statSync } from "node:fs";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { AIR, allRound, anyCar, brands, card, cars, clip, clipCover, clipSmall, cutout, DRAWINGS, drawing, emblem, entrance, isReady, LAUNCH_STEPS, launchFrame, nose, NOSE_STEPS, ofBrand, parking, parkingSmall, photo, profile, readyCar, readyCars, SEEN, SMOKE, smoke, swatch, tunnel } from "./cars";
import { choose, restore, standard, summary, total } from "./config";
import { count, FILTERS, matching, toggle, values } from "./filters";
import { launch, risen } from "./launch";
import { within } from "./look";
import { boxesOf, layers } from "./layers";
import { filmOrder, loadOrder, nearest, nearestOf, shortest, wrap } from "./turn";
import { savedVisit, visitDays } from "./visit";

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
});

describe("driving", () => {
  it("loads a film whole, its ends first", () => {
    const order = filmOrder(57);
    expect(order.slice(0, 2)).toEqual([0, 56]);
    expect([...order].sort((a, b) => a - b)).toEqual(Array.from({ length: 57 }, (_, i) => i));
  });
  const steps = Array.from({ length: 101 }, (_, i) => i / 100);
  it.each(cars.map((c) => [c.slug, c] as const))("%s leaves once and never runs back", (_, car) => {
    expect(launch(0, car)).toEqual({ film: 0, up: 0, smoke: 0, thick: 0 });
    expect(launch(1, car).film).toBe(1);
    steps.slice(1).forEach((p, i) => {
      const [now, before] = [launch(p, car), launch(steps[i]!, car)];
      expect(now.film).toBeGreaterThanOrEqual(before.film);
      expect(now.up).toBeGreaterThanOrEqual(before.up);
      // The screen waits for the car, and there is no smoke before the tyres slip
      if (now.film <= car.arranque.parte) expect(now.up).toBe(0);
      if (now.film <= car.arranque.fumo[0]) expect(now.thick).toBe(0);
    });
  });
  it.each(cars.map((c) => [c.slug, c] as const))("%s hands over to the page at its speed", (_, car) => {
    expect(launch(1, car).up).toBeCloseTo(risen(car));
    expect((launch(1, car).up - launch(0.99, car).up) / (0.01 * car.percurso)).toBeCloseTo(1, 1);
  });
  it("the race car and the GT3 RS leave faster than all the others", () => {
    const [quick, others] = [cars.filter((c) => /ferrari|porsche/.test(c.slug)), cars.filter((c) => !/ferrari|porsche/.test(c.slug))];
    expect(Math.max(...quick.map((c) => c.percurso))).toBeLessThan(Math.min(...others.map((c) => c.percurso)));
  });
  it.each(cars)("the drawing of $slug agrees with its official sizes", ({ medidas, desenho }) => {
    if (medidas.comprimento) expect(Math.abs((desenho.nariz - desenho.cauda) * 5400 - medidas.comprimento)).toBeLessThan(20);
    expect(desenho.roda).toBeLessThan(desenho.nariz);
    // The parts of the length have to add up, and the wheels have to be inside the car
    if (medidas.consolas && medidas.comprimento) expect(medidas.consolas[0] + medidas.eixos + medidas.consolas[1]).toBe(medidas.comprimento);
    for (const via of medidas.vias ?? []) expect(via).toBeLessThan(medidas.largura);
    expect(desenho.roda - medidas.eixos / 5400).toBeGreaterThan(desenho.cauda);
  });
});

describe("the cabin", () => {
  it("never shows the edge of the picture", () => {
    for (const tall of [32, 64]) for (const shape of [1.2, 16 / 9, 2.4]) for (let y = -2; y <= 2; y += 0.05) {
      const open = Math.tan((tall * Math.PI) / 360);
      const at = within({ x: 9, y }, open, shape);
      for (const a of [-1, -0.5, 0, 0.5, 1]) for (const b of [-1, 0, 1]) {
        const [c, s] = [Math.cos(at.y), Math.sin(at.y)];
        const [x, up, z] = [a * open * shape, b * open * c + s, b * open * s - c];
        const [across, down] = [(Math.atan2(x, -z) + at.x) / (2 * Math.PI) + 0.5, Math.acos(up / Math.hypot(x, up, z)) / Math.PI];
        expect(across).toBeLessThanOrEqual(SEEN.right + 1e-9);
        expect(down).toBeGreaterThanOrEqual(SEEN.top - 1e-9);
        expect(down).toBeLessThanOrEqual(SEEN.bottom + 1e-9);
      }
    }
  });
});

describe("visits", () => {
  it("offers only days the stand is open, from tomorrow on", () => {
    const days = visitDays(new Date(2026, 11, 26, 20));
    expect(days).toHaveLength(10);
    expect(days[0]).toBe("2026-12-28"); // the 27th is a Sunday
    for (const d of days) expect(new Date(`${d}T12:00`).getDay()).not.toBe(0);
  });
  it("reads a saved visit and drops one that is broken or over", () => {
    const now = new Date(2026, 11, 26, 20);
    expect(savedVisit('{"dia":"2026-12-28","hora":"10:00"}', now)).toEqual({ dia: "2026-12-28", hora: "10:00" });
    for (const bad of [null, "", "{", "3", "null", '{"dia":"x","hora":"10:00"}', '{"dia":"2026-12-28","hora":"99:00"}', '{"dia":"2026-12-20","hora":"10:00"}']) expect(savedVisit(bad, now)).toBeUndefined();
  });
});

describe("pictures", () => {
  it("has every picture of the smoke", () => {
    for (let i = 0; i < SMOKE.steps; i++) expect(exists(smoke(i)), smoke(i)).toBe(true);
  });
  it.each(cars)("has $slug in the wind tunnel", ({ slug, tunel, factos }) => {
    for (const file of ["fundo.webp", "carro.webp"] as const) expect(exists(tunnel(slug, file)), file).toBe(true);
    // Four numbers of two bytes for every place on every line of air
    expect(statSync(path.join(process.cwd(), "public", tunnel(slug, "ar.bin"))).size).toBe(AIR.columns * AIR.rows * 8);
    // The air goes up to the top speed of the car. Without a top speed we can source it stops at 250, and the page gives none
    expect(tunel).toBe(Number.parseInt(factos.find(([, name]) => name === "Velocidade máxima")?.[0] ?? "250", 10));
  });
  it.each(cars)("has the films and pictures of $slug", ({ slug, marca, fotos }) => {
    const all = [clip(slug), clipSmall(slug), clipCover(slug), entrance(slug), profile(slug), emblem(marca), card(slug), parking(slug), parkingSmall(slug), allRound(slug), ...DRAWINGS.map((d) => drawing(slug, d))];
    all.push(...Array.from({ length: NOSE_STEPS }, (_, i) => nose(slug, i)), ...Array.from({ length: LAUNCH_STEPS }, (_, i) => launchFrame(slug, i)));
    all.push(...fotos.flatMap((f) => [photo(slug, f.imagem), photo(slug, f.imagem, "p"), photo(slug, f.imagem, "m")]));
    for (const url of all) expect(exists(url), url).toBe(true);
  });
  it.each(cars.map((c) => c.slug))("%s is cut out from every side", (slug) => {
    for (const side of ["lado", "frente-lado", "frente", "traseira"] as const) expect(exists(cutout(slug, side)), side).toBe(true);
  });
  it.each(readyCars)("$slug has every picture of the configurator", (c) => {
    const start = standard(c.categorias);
    const places = [...Array.from({ length: c.volta.passos }, (_, i) => i), ...[...c.detalhes, ...c.interior].map((p) => p.id)];
    // Every option by itself, and every mix of the ones that share a layer
    const configs = [start, ...c.categorias.flatMap((k) => k.opcoes.map((o) => choose(c.categorias, start, k.id, o.id)))];
    for (const shared of Object.values(c.camadas ?? {})) {
      configs.push(...shared.reduce((all, id) => all.flatMap((now) => c.categorias.find((k) => k.id === id)!.opcoes.map((o) => ({ ...now, [id]: o.id }))), [start]));
    }
    const urls = new Set(configs.flatMap((now) => places.flatMap((p) => layers(c, boxesOf(c.slug), now, p).map((l) => l.src))));
    for (const k of c.categorias) if (k.opcoes.length > 1) for (const o of k.opcoes) if (!o.cor) urls.add(swatch(c.slug, k.id, o.id));
    expect([...urls].filter((u) => !exists(u))).toEqual([]);
    for (const v of c.vistas) expect(v.passo).toBeLessThan(c.volta.passos);
  });
  it.each(readyCars)("$slug changes in the picture that shows each option", (c) => {
    const start = standard(c.categorias);
    for (const k of c.categorias) for (const o of k.opcoes.slice(1)) {
      const place = k.imagem ?? c.volta.inicio;
      expect(layers(c, boxesOf(c.slug), choose(c.categorias, start, k.id, o.id), place), `${k.id} ${o.id}`).not.toEqual(layers(c, boxesOf(c.slug), start, place));
    }
  });
});

describe("configuration", () => {
  const { categorias, precoBase } = readyCars[0]!;
  const two = [{ id: "a", nome: "A", zona: "Z", opcoes: [{ id: "x", nome: "X", preco: 0 }, { id: "y", nome: "Y", preco: 250 }] }];
  it("starts complete", () => {
    const all = summary(categorias, standard(categorias));
    expect(all.map((s) => s.category.id)).toEqual(categorias.map((c) => c.id));
  });
  it("keeps one choice per category and refuses what does not exist", () => {
    const start = standard(two);
    expect(choose(two, start, "a", "y")).toEqual({ a: "y" });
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
    for (const bad of [null, 3, "x", {}, { a: "gone" }, { other: "x" }, { a: 1 }]) expect(restore(two, bad)).toEqual({ a: "x" });
  });
  it.each(readyCars)("$slug shows every category somewhere on the car", (c) => {
    const pictures = [...c.detalhes, ...c.interior].map((p) => p.id);
    for (const k of c.categorias) {
      if (k.id === "pintura") expect(k.imagem).toBeUndefined(); // seen from everywhere: choosing it never moves the view
      else expect(pictures).toContain(k.imagem);
      expect(new Set(k.opcoes.map((o) => o.id)).size).toBe(k.opcoes.length);
    }
    for (const id of Object.values(c.camadas ?? {}).flat()) expect(c.categorias.map((k) => k.id)).toContain(id);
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
