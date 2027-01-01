/** The film of a car that is dragged along: its pictures are all the same step apart on the road (`stacked()` in pictures.py). */
const PICTURES = 121;
const RATE = 30;
/** How far from its place the car is at both ends of the film, in picture widths. Also the distance from one car to the next. */
export const REACH = 0.8;

export interface Reel {
  video: HTMLVideoElement;
  /** An iPhone loads nothing and draws nothing of a film that never played, so it starts and stops at once. */
  wake: () => void;
  /** Asks for the picture of the car this far from its place, and gives back how far it is in the picture there is now. Null without any. */
  seek: (from: number) => number | null;
  /** Whether a better picture for this is still on its way. */
  busy: (from: number) => boolean;
  free: () => void;
}

const picture = (from: number): number => Math.min(PICTURES - 1, Math.max(0, Math.round(((from / REACH + 1) / 2) * (PICTURES - 1))));
const where = (k: number): number => ((2 * k) / (PICTURES - 1) - 1) * REACH;

/**
 * One search at a time: a phone that is asked for a picture before it has found the last one shows none. `take` keeps the picture that was
 * found, because a film has nothing to show while it searches. `blocked` is told when the browser does not let films start by themselves.
 */
export function reel(video: HTMLVideoElement, take: (video: HTMLVideoElement) => void, blocked: () => void): Reel {
  let now: number | null = null; // the last one found
  let kept: number | null = null; // the last one taken
  let asked: number | null = null;
  let fresh = 0; // taken twice, since some phones say they found it a moment too early
  let ready: boolean | null = null;
  const found = (): void => {
    now = asked;
    asked = null;
    fresh = 2;
  };
  video.addEventListener("seeked", found);
  return {
    video,
    busy: (from) => !video.error && (kept !== picture(from) || fresh > 0),
    wake: () => {
      if (ready !== null) return;
      ready = false;
      video
        .play()
        .then(() => video.pause())
        .catch((e: unknown) => e instanceof DOMException && e.name === "NotAllowedError" && blocked())
        .finally(() => (ready = true));
    },
    seek: (from) => {
      if (asked === null && fresh > 0 && video.readyState >= 2) {
        take(video);
        kept = now;
        fresh--;
      }
      const k = picture(from);
      if (ready && asked === null && k !== now && video.readyState > 0) {
        asked = k;
        video.currentTime = (k + 0.5) / RATE;
      }
      return kept === null ? null : where(kept);
    },
    free: () => video.removeEventListener("seeked", found),
  };
}
