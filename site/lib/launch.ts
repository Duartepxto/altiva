const part = (p: number, from: number, to: number): number => Math.min(1, Math.max(0, (p - from) / (to - from)));

/** The part of its stay on the screen that the film takes. */
const FILM = 0.927;

/** What is different from car to car. */
export interface Leaving {
  /** How long the first screen stays, in heights of the window. */
  percurso: number;
  arranque: Smoking;
}
/** When the car starts to move and its smoke, in parts of the film. */
interface Smoking {
  parte: number;
  fumo: [from: number, thick: number];
}

/** When the screen starts to go up: a moment after the car starts to move. */
const riseFrom = (car: Leaving): number => (car.arranque.parte + 0.12) * FILM * car.percurso;
/** How far the screen has already gone up by itself when the page takes over. What comes next starts that much earlier. */
export const risen = (car: Leaving): number => (car.percurso - riseFrom(car)) / 2;

export interface Launch {
  /** Moment of the film, from 0 to 1. */
  film: number;
  /** How far the screen has gone up, in heights of the window. It starts slowly and ends at the speed of the page. */
  up: number;
  /** Moment of the film of the smoke, from 0 to 1, and how thick it is. */
  smoke: number;
  thick: number;
}

/** A car leaving while the page starts to go down: `p` goes from 0 to 1 while the screen stays. */
export function launch(p: number, car: Leaving): Launch {
  const s = p * car.percurso;
  const film = Math.min(1, s / (FILM * car.percurso));
  const [from, thick] = car.arranque.fumo;
  const smoke = Math.max(0, film - from);
  return {
    film,
    up: Math.max(0, s - riseFrom(car)) ** 2 / (2 * (car.percurso - riseFrom(car))),
    smoke,
    thick: thick * part(smoke, 0.02, 0.08) * (1 - 0.55 * part(film, 0.6, 1)),
  };
}
