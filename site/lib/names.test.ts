import { describe, expect, it } from "vitest";
import { black, height, place, shown } from "./names";

describe("names of a brand", () => {
  it("starts on the first name and ends on the last one", () => {
    for (const cars of [2, 3]) {
      expect(black(0, 0)).toEqual([0, 1]);
      expect(black(0, 1)).toEqual([0, 0]);
      const end = place(1, cars);
      expect(black(end, cars - 1)[1]).toBe(1);
      expect(black(end, cars - 2)[0]).toBe(1);
      expect(shown(end, 0, cars)).toBe(cars - 1);
    }
  });

  it("gives to one name what it takes from the other", () => {
    for (let x = 0; x <= 2; x += 0.05) for (const i of [0, 1]) expect(black(x, i)[0]).toBeCloseTo(black(x, i + 1)[1]);
  });

  it("changes the car when the other name is full, in both directions", () => {
    let at = 0;
    for (let x = 0; x <= 2.45; x += 0.01) {
      const then = shown(x, at, 3);
      if (then !== at) expect(black(x, then)).toEqual([0, 1]);
      at = then;
    }
    expect(at).toBe(2);
    for (let x = 2.45; x >= 0; x -= 0.01) {
      const then = shown(x, at, 3);
      if (then !== at) expect(black(x, then)).toEqual([0, 1]);
      at = then;
    }
    expect(at).toBe(0);
  });

  it("does not hold a brand with one car", () => expect(height(1)).toBe(1));
});
