"use client";

import { useCallback, useEffect, useRef, useState, type RefObject } from "react";
import type { Layer } from "@/lib/layers";
import { loadOrder, nearest, wrap } from "@/lib/turn";

const AT_ONCE = 6;

/** Draws the pictures of a car one on the other. The first one gives the size. */
export function draw(canvas: HTMLCanvasElement | null, parts: { image: HTMLImageElement; x: number; y: number }[]): void {
  const g = canvas?.getContext("2d", { alpha: false });
  const base = parts[0]?.image;
  if (!canvas || !g || !base) return;
  if (canvas.width !== base.naturalWidth || canvas.height !== base.naturalHeight) {
    canvas.width = base.naturalWidth;
    canvas.height = base.naturalHeight;
  }
  for (const { image, x, y } of parts) g.drawImage(image, x, y);
}

export async function picture(src: string): Promise<HTMLImageElement> {
  const image = new Image();
  image.src = src;
  await image.decode();
  return image;
}

export interface Turn {
  canvas: RefObject<HTMLCanvasElement | null>;
  /** From 0 to 1, for the car as chosen. */
  loaded: number;
  /** Draws a position, which can be between steps. */
  show: (at: number) => void;
}

/** Loads the walk round a car as chosen and draws it on a canvas. After a change it starts from the step in view, and keeps what stays the same. */
export function useTurn(layers: (step: number) => Layer[], steps: number, first: number): Turn {
  const canvas = useRef<HTMLCanvasElement>(null);
  const store = useRef(new Map<string, HTMLImageElement>());
  const wanted = useRef(first);
  const [loaded, setLoaded] = useState(0);

  const show = useCallback(
    (at: number) => {
      wanted.current = at;
      const k = nearest(at, steps, (i) => layers(i).every((l) => store.current.has(l.src)));
      if (k === null) return; // the car as it was stays until the first picture is here
      draw(canvas.current, layers(k).flatMap((l) => {
        const image = store.current.get(l.src);
        return image ? [{ ...l, image }] : [];
      }));
    },
    [layers, steps],
  );

  useEffect(() => {
    const start = wrap(Math.round(wanted.current), steps);
    const order = loadOrder(steps, start).filter((i) => !narrow() || (i - start) % 2 === 0);
    const needed = new Set(order.flatMap((i) => layers(i).map((l) => l.src)));
    for (const src of store.current.keys()) if (!needed.has(src)) store.current.delete(src);
    let next = 0;
    let done = 0;
    let gone = false;
    const load = async (): Promise<void> => {
      while (!gone && next < order.length) {
        const missing = layers(order[next++]!).filter((l) => !store.current.has(l.src));
        try {
          const images = await Promise.all(missing.map((l) => picture(l.src)));
          if (gone) return;
          images.forEach((image, i) => store.current.set(missing[i]!.src, image));
          show(wanted.current);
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
      setLoaded(0);
    };
  }, [layers, show, steps]);

  return { canvas, loaded, show };
}

/** A phone: the same width as in the styles. It gets fewer pictures. */
export const narrow = (): boolean => window.matchMedia("(max-width: 959px)").matches;
export const calm = (): boolean => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
/** Safari plays see-through videos on a black background, so there the car is a still picture. */
export const seeThrough = (): boolean => !/apple/i.test(navigator.vendor);
