import { describe, expect, it } from "vitest";
import { carBySlug, cars, neighbour, ORIGINAL, paints } from "./cars";
import { AISLE, bay, BAY, clampWalk, ENTRANCE, fromBlender, toGarage, viewpoint, WALL } from "./garage";

describe("cars", () => {
  it("have unique slugs that work in an address", () => {
    expect(new Set(cars.map((c) => c.slug)).size).toBe(cars.length);
    for (const c of cars) expect(c.slug).toMatch(/^[a-z0-9-]+$/);
  });
  it("have everything the page shows", () => {
    for (const c of cars) {
      expect(c.factos).toHaveLength(3);
      expect(c.texto.length).toBeGreaterThan(20);
      expect(c.olhos.de).toHaveLength(3);
    }
  });
  it("goes round the garage in both directions", () => {
    const first = cars[0]!;
    const last = cars.at(-1)!;
    expect(neighbour(last.slug, 1)).toBe(first);
    expect(neighbour(first.slug, -1)).toBe(last);
    expect(() => neighbour("nope", 1)).toThrow();
  });
  it("finds a car by its address", () => {
    expect(carBySlug("honda-nsx-r")?.nome).toBe("NSX-R");
    expect(carBySlug("nope")).toBeUndefined();
  });
  it("only the original paint has no colour", () => {
    expect(paints.filter((p) => !p.hex).map((p) => p.id)).toEqual([ORIGINAL]);
  });
});

describe("garage", () => {
  it("leaves room between cars on the same side", () => {
    cars.forEach((_, i) => {
      const a = bay(i).position;
      const b = bay(i + 2).position;
      expect(a[0]).toBe(b[0]);
      expect(Math.abs(a[2] - b[2])).toBeCloseTo(BAY);
    });
  });
  it("points every nose at the entrance and the aisle", () => {
    for (const i of [0, 1]) {
      const b = bay(i);
      const nose = toGarage(b, [-2, 0, 0]);
      expect(nose[2]).toBeGreaterThan(b.position[2]);
      expect(Math.abs(nose[0])).toBeLessThan(AISLE);
    }
  });
  it("shows the car from the aisle, inside the walls", () => {
    for (const i of [0, 1]) {
      const p = viewpoint(bay(i), 6);
      expect(Math.abs(p[0])).toBeLessThan(WALL);
      expect(Math.sign(p[0] - bay(i).position[0])).toBe(-bay(i).side);
    }
  });
  it("turns Blender coordinates the right way up", () => expect(fromBlender([1, 2, 3])).toEqual([1, 3, -2]));
  it("keeps the visitor inside", () => {
    expect(clampWalk(99, 8)).toBe(ENTRANCE);
    expect(clampWalk(-99, 8)).toBeGreaterThan(-4 * BAY);
  });
});
