const part = (p: number, from: number, to: number): number => Math.min(1, Math.max(0, (p - from) / (to - from)));

export interface Launch {
  /** How far the car has gone, in widths of its picture. */
  away: number;
  /** How much further the driven wheels have turned than the road asks for, in radians. */
  slip: number;
  /** How far the smoke is, from 0 to 1. */
  smoke: number;
  /** How thick the smoke still is, from 0 to 1. */
  thick: number;
}

/** A car leaving, from standing still at 0 to out of sight at 1. `room` is the distance that takes it out of the window. */
export function launch(p: number, room: number): Launch {
  return {
    away: room * part(p, 0.2, 0.88) ** 2.3,
    slip: 22 * part(p, 0, 0.55) ** 1.35,
    smoke: part(p, 0.03, 0.95),
    thick: Math.min(1, part(p, 0.03, 0.1)) * (1 - part(p, 0.72, 0.97)),
  };
}

/**
 * Where car `i` of a line is when the page is at `p`, from -1 (still to come) over 0 (in front of the visitor) to 1 (gone).
 * Below 0 the page has not reached the line yet and the first car is on its way in.
 */
export function convoy(p: number, i: number, last: number): number {
  const t = p < 0 ? (i === 0 ? p : -1) : p * last - i;
  const far = part(Math.abs(t), 0.16, 0.84);
  return Math.sign(t) * far * far * (3 - 2 * far) || 0;
}
