"use client";

import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import { step } from "@/lib/cars";
import { loadOrder, nearest, wrap } from "@/lib/turn";

const AT_ONCE = 6;

export interface Turn {
  canvas: RefObject<HTMLCanvasElement | null>;
  /** From 0 to 1, for the current paint. */
  loaded: number;
  /** Draws a position, which can be between steps. */
  show: (at: number) => void;
}

/** Loads the walk round a car in one paint and draws it on a canvas. A new paint starts from the step in view. */
export function useTurn(slug: string, paint: string, steps: number, first: number): Turn {
  const canvas = useRef<HTMLCanvasElement>(null);
  const store = useRef(new Map<number, HTMLImageElement>());
  const wanted = useRef(first);
  const [loaded, setLoaded] = useState(0);

  const show = useCallback(
    (at: number) => {
      wanted.current = at;
      const k = nearest(at, steps, (i) => store.current.has(i));
      const image = k === null ? undefined : store.current.get(k);
      const c = canvas.current;
      const g = c?.getContext("2d", { alpha: false });
      if (!image || !c || !g) return;
      if (c.width !== image.naturalWidth) {
        c.width = image.naturalWidth;
        c.height = image.naturalHeight;
      }
      g.drawImage(image, 0, 0);
    },
    [steps],
  );

  useEffect(() => {
    const mine = new Map<number, HTMLImageElement>();
    store.current = mine;
    const order = loadOrder(steps, wrap(Math.round(wanted.current), steps));
    let next = 0;
    let done = 0;
    let gone = false;
    const load = async (): Promise<void> => {
      while (!gone && next < order.length) {
        const i = order[next++]!;
        const image = new Image();
        image.src = step(slug, paint, i);
        try {
          await image.decode();
          if (gone) return;
          mine.set(i, image);
          show(wanted.current);
        } catch {
          // A missing step is skipped: the closest one is shown.
        }
        done++;
        if (!gone && (done % 4 === 0 || done === order.length)) setLoaded(done / order.length);
      }
    };
    void load().catch(() => undefined);
    const more = window.setTimeout(() => {
      for (let k = 1; k < AT_ONCE; k++) void load();
    }, 60);
    return () => {
      gone = true;
      window.clearTimeout(more);
      setLoaded(0);
    };
  }, [paint, show, slug, steps]);

  return { canvas, loaded, show };
}

export const calm = (): boolean => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
/** Safari plays see-through videos on a black background, so there the car is a still picture. */
export const seeThrough = (): boolean => !/apple/i.test(navigator.vendor);
