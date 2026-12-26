"use client";

import { useEffect, type RefObject } from "react";

/**
 * Calls `draw` with how far the page has gone through a tall section, from 0 to 1, with a little weight: `pull` is how much of the way it
 * makes per picture. With `early` it starts at -1, when the section shows at the bottom of the window.
 */
export function useScroll(box: RefObject<HTMLElement | null>, draw: (p: number) => void, pull = 0.16, early = false) {
  useEffect(() => {
    let frame = 0;
    let at: number | null = null;
    const goal = () => {
      const r = box.current?.getBoundingClientRect();
      if (!r) return 0;
      if (early && r.top > 0) return -Math.min(1, r.top / window.innerHeight);
      return Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - window.innerHeight)));
    };
    const tick = () => {
      const to = goal();
      at = at === null || window.matchMedia("(prefers-reduced-motion: reduce)").matches ? to : at + (to - at) * pull;
      if (Math.abs(to - at) < 0.0005) at = to;
      draw(at);
      frame = at === to ? 0 : requestAnimationFrame(tick);
    };
    const wake = () => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    wake();
    window.addEventListener("scroll", wake, { passive: true });
    window.addEventListener("resize", wake);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", wake);
      window.removeEventListener("resize", wake);
    };
  }, [box, draw, pull, early]);
}

/** Loads a list of pictures in order; the ones that are missing stay undefined. */
export function loadAll(urls: string[], each: (image: HTMLImageElement, i: number) => void): () => void {
  let gone = false;
  let next = 0;
  const work = async (): Promise<void> => {
    while (!gone && next < urls.length) {
      const i = next++;
      const image = new Image();
      image.src = urls[i]!;
      try {
        await image.decode();
        if (!gone) each(image, i);
      } catch {
        // the closest one that loaded is shown instead
      }
    }
  };
  for (let k = 0; k < 6; k++) void work();
  return () => {
    gone = true;
  };
}
