/** Between two cars of a brand: from here to there the black runs from one name to the next. */
const FROM = 0.08;
const TO = 0.9;
/** How long the last car stays before the page moves on. The unit is the way from one car to the next, one window. */
const STAY = 0.45;

const part = (v: number): number => Math.min(1, Math.max(0, (v - FROM) / (TO - FROM)));

/** The height of a brand with so many cars, in windows. */
export const height = (cars: number): number => (cars > 1 ? cars + STAY : 1);
/** Where the page is, in cars, when it went `p` (0 to 1) of the way through the brand. */
export const place = (p: number, cars: number): number => p * (height(cars) - 1);

/** The black part of the name of car `i`, from its top (0) to its foot (1). It empties from the top, and the next one fills from the top. */
export const black = (x: number, i: number): [from: number, to: number] => [part(x - i), i === 0 ? 1 : part(x - i + 1)];

/** Which car stands in the picture. It changes only when the name of the other one is completely black, up or down the page. */
export function shown(x: number, now: number, cars: number): number {
  let i = now;
  while (i < cars - 1 && x >= i + TO) i++;
  while (i > 0 && x <= i - 1 + FROM) i--;
  return i;
}
