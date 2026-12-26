import { SEEN } from "./cars";

/** Where the visitor looks from the driver's seat: to the right and up, in radians. */
export interface Look {
  x: number;
  y: number;
}

/** The same look, turned back as far as needed for the window to stay inside the picture. `open` is the tangent of half its height,
 *  `reach` how much of a whole turn the picture shows to each side. */
export function within(look: Look, open: number, shape: number, reach: number = SEEN.right - 0.5): Look {
  const half = Math.atan(open);
  const y = Math.min((0.5 - SEEN.top) * Math.PI - half, Math.max((0.5 - SEEN.bottom) * Math.PI + half, look.y));
  // Looking up or down, the corners reach further to the sides than the middle of the window
  const side = Math.atan2(open * shape, Math.cos(y) - open * Math.abs(Math.sin(y)));
  const x = Math.min(reach * 2 * Math.PI - side, Math.max(-reach * 2 * Math.PI + side, look.x));
  return { x, y };
}
