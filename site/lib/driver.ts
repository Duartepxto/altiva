import { PARKED } from "./cars";

/** From this second of its film on, a car that is leaving has made room for the next one. */
const ROOM = PARKED + 0.9;
/** A car that has to go before it even stopped drives through a little faster. */
const HURRY = 1.7;

/** Drives the film of a car that rolls in, brakes and stops, and later pulls away. The film runs by itself, at the speed of a real car. */
export interface Driver {
  /** Comes in from behind. False while it is still driving out of the picture: ask again. */
  arrive: () => boolean;
  /** Goes on to the front and out of the picture. */
  leave: () => void;
  /** Nobody would run into it. */
  clear: () => boolean;
  /** Back to the start, out of sight. */
  reset: () => void;
}

/** `show` is told when the car is in the picture, and `blocked` when the browser does not let films start by themselves. */
export function driver(video: () => HTMLVideoElement | null, show: (on: boolean) => void, pace = 1, blocked?: () => void): Driver {
  let leaving = false;
  let watching = 0; // only the last one started looks after the car
  const run = (): void => {
    const v = video();
    if (!v) return;
    show(true);
    v.playbackRate = pace;
    v.play().catch((e: unknown) => e instanceof DOMException && e.name === "NotAllowedError" && blocked?.());
    const mine = ++watching;
    const watch = (): void => {
      if (mine !== watching || v.paused || v.ended) return;
      const parked = v.currentTime >= PARKED;
      v.playbackRate = leaving && !parked ? HURRY : pace;
      if (parked && !leaving) v.pause();
      else requestAnimationFrame(watch);
    };
    requestAnimationFrame(watch);
  };
  return {
    arrive: () => {
      const v = video();
      if (!v) return true;
      // Asked back before it stopped: it stops after all
      if (v.currentTime < PARKED) leaving = false;
      if (leaving && !v.ended) return false;
      if (leaving) v.currentTime = 0;
      leaving = false;
      if (v.paused && v.currentTime < PARKED) run();
      return true;
    },
    leave: () => {
      const v = video();
      if (!v || leaving || (v.currentTime === 0 && v.paused)) return;
      leaving = true;
      if (v.paused) run();
    },
    clear: () => {
      const v = video();
      return !v || (v.currentTime === 0 && v.paused) || v.ended || v.currentTime >= ROOM;
    },
    reset: () => {
      const v = video();
      if (!v) return;
      watching++;
      v.pause();
      v.currentTime = 0;
      show(false);
      leaving = false;
    },
  };
}

/** The car in the picture goes to the front, and car `at` comes from behind as soon as there is room. Gives back how to stop waiting. */
export function change(drivers: (Driver | null)[], at: number): () => void {
  const others = drivers.filter((_, i) => i !== at);
  others.forEach((d) => d?.leave());
  const go = (): boolean => others.every((d) => !d || d.clear()) && (drivers[at]?.arrive() ?? true);
  if (go()) return () => undefined;
  const timer = setInterval(() => go() && clearInterval(timer), 60);
  return () => clearInterval(timer);
}
