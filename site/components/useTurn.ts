"use client";

import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import { step } from "@/lib/cars";
import { loadOrder, nearest, wrap } from "@/lib/turn";

const AT_ONCE = 6;

export interface Turn {
  canvas: RefObject<HTMLCanvasElement | null>;
  /** From 0 to 1. */
  loaded: number;
  /** Draws a position, which can be between steps. */
  show: (at: number) => void;
  /** Swaps the moving picture for the sharp one of the same step. */
  sharpen: (at: number) => void;
}

/** Loads the pictures of a full turn and draws them on a canvas. `only` limits it to the steps a page needs. */
export function useTurn(slug: string, steps: number, first: number, only?: (i: number) => boolean): Turn {
  const canvas = useRef<HTMLCanvasElement>(null);
  const light = useRef(new Map<number, HTMLImageElement>());
  const wanted = useRef<number>(first);
  const drawn = useRef<string>("");
  const [loaded, setLoaded] = useState(0);
  const filter = useRef(only);

  const paint = useCallback((image: HTMLImageElement, key: string) => {
    const c = canvas.current;
    const g = c?.getContext("2d", { alpha: false });
    if (!c || !g || drawn.current === key) return;
    if (c.width !== image.naturalWidth) {
      c.width = image.naturalWidth;
      c.height = image.naturalHeight;
    }
    g.drawImage(image, 0, 0);
    drawn.current = key;
  }, []);

  const show = useCallback(
    (at: number) => {
      wanted.current = at;
      const k = nearest(at, steps, (i) => light.current.has(i));
      const image = k === null ? undefined : light.current.get(k);
      if (image && drawn.current !== `${k}g`) paint(image, `${k}`);
    },
    [paint, steps],
  );

  const sharpen = useCallback(
    (at: number) => {
      const k = wrap(Math.round(at), steps);
      wanted.current = at;
      const image = new Image();
      image.src = step(slug, k, true);
      image.decode().then(
        () => {
          if (wrap(Math.round(wanted.current), steps) === k) paint(image, `${k}g`);
        },
        () => undefined, // the light picture stays
      );
    },
    [paint, slug, steps],
  );

  useEffect(() => {
    const store = light.current;
    const order = loadOrder(steps, first).filter((i) => filter.current?.(i) ?? true);
    let next = 0;
    let done = 0;
    let gone = false;
    const load = async (): Promise<void> => {
      while (!gone && next < order.length) {
        const i = order[next++]!;
        const image = new Image();
        image.src = step(slug, i);
        try {
          await image.decode();
          if (gone) return;
          store.set(i, image);
          if (!drawn.current.endsWith("g")) show(wanted.current);
        } catch {
          // A missing step is skipped: the closest one is shown.
        }
        done++;
        if (!gone && (done % 4 === 0 || done === order.length)) setLoaded(done / order.length);
      }
    };
    void load();
    const more = window.setTimeout(() => {
      for (let k = 1; k < AT_ONCE; k++) void load();
    }, 60);
    return () => {
      gone = true;
      window.clearTimeout(more);
      store.clear();
      drawn.current = "";
    };
  }, [first, show, slug, steps]);

  return { canvas, loaded, show, sharpen };
}

export const calm = (): boolean => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
