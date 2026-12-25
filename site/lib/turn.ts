/** Puts any position back between 0 and the number of steps. */
export const wrap = (at: number, steps: number): number => ((at % steps) + steps) % steps;

/** The shortest way from one position to another, negative when it is backwards. */
export function shortest(from: number, to: number, steps: number): number {
  const d = wrap(to - from, steps);
  return d > steps / 2 ? d - steps : d;
}

/** Loading order: the first picture, then a coarse turn, then the steps in between. */
export function loadOrder(steps: number, first: number): number[] {
  const order: number[] = [];
  const seen = new Set<number>();
  for (const gap of [12, 6, 3, 1]) {
    for (let i = 0; i < steps; i += gap) {
      const k = wrap(first + i, steps);
      if (!seen.has(k)) {
        seen.add(k);
        order.push(k);
      }
    }
  }
  return order;
}

/** The loaded step closest to the wanted one, or null when there is none. */
export function nearest(at: number, steps: number, has: (i: number) => boolean): number | null {
  const centre = wrap(Math.round(at), steps);
  for (let d = 0; d <= steps / 2; d++) {
    for (const k of [wrap(centre + d, steps), wrap(centre - d, steps)]) if (has(k)) return k;
  }
  return null;
}
