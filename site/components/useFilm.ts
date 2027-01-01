"use client";

import { useCallback, useEffect, useRef, type RefObject } from "react";
import { filmOrder, nearestOf } from "@/lib/turn";
import { narrow } from "./useTurn";

const AT_ONCE = 6;

/**
 * Plays pictures on a canvas like a film that can stop anywhere. They load when the canvas comes near the window, first a
 * few spread over the whole film and then the ones between. Returns the function that shows one moment, from 0 to 1.
 */
export function useFilm(canvas: RefObject<HTMLCanvasElement | null>, url: (i: number) => string, steps: number, now = false): (at: number) => void {
  const images = useRef<(HTMLImageElement | undefined)[]>([]);
  const wanted = useRef(0);
  const drawn = useRef<HTMLImageElement | null>(null);

  const show = useCallback(
    (at: number) => {
      wanted.current = at;
      const k = nearestOf(images.current, at * (steps - 1));
      const image = k === null ? undefined : images.current[k];
      const g = canvas.current?.getContext("2d");
      if (!g || !image || k === null || image === drawn.current) return;
      if (g.canvas.width !== image.naturalWidth || g.canvas.height !== image.naturalHeight) {
        g.canvas.width = image.naturalWidth;
        g.canvas.height = image.naturalHeight;
      } else g.clearRect(0, 0, g.canvas.width, g.canvas.height);
      g.drawImage(image, 0, 0);
      drawn.current = image;
      // Unpacks the next ones while there is time, so they are ready when their turn comes
      for (const j of [1, 2, 3, -1]) images.current[k + j]?.decode().catch(() => undefined);
    },
    [canvas, steps],
  );

  useEffect(() => {
    let gone = false;
    let next = 0;
    images.current = [];
    drawn.current = null;
    const order = filmOrder(steps).filter((i) => !narrow() || i % 2 === 0);
    const load = (): void => {
      const i = order[next++];
      if (i === undefined || gone) return;
      const image = new Image();
      image.onload = () => {
        if (gone) return;
        images.current[i] = image;
        show(wanted.current);
        load();
      };
      image.onerror = load; // the closest one that loaded is shown instead
      image.src = url(i);
    };
    const near = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        near.disconnect();
        for (let k = 0; k < AT_ONCE; k++) load();
      },
      { rootMargin: now ? "0px" : "150% 0px" },
    );
    if (canvas.current) near.observe(canvas.current);
    return () => {
      gone = true;
      near.disconnect();
    };
  }, [canvas, now, show, steps, url]);

  return show;
}
