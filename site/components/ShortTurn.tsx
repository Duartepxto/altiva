"use client";

import { useEffect, useRef } from "react";
import { card, CARD_STEPS, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

/** The catalogue picture of a car. It turns a little while `playing`, and turns back after. */
export function ShortTurn({ car, playing, first = false }: { car: Car; playing: boolean; first?: boolean }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<Promise<HTMLImageElement[]> | null>(null);
  const at = useRef(0);

  useEffect(() => {
    if (calm() || (!playing && !images.current)) return;
    const to = playing ? CARD_STEPS - 1 : 0;
    let frame = 0;
    let gone = false;
    images.current ??= Promise.all(
      Array.from({ length: CARD_STEPS }, async (_, i) => {
        const image = new Image();
        image.src = card(car.slug, i);
        await image.decode();
        return image;
      }),
    );
    images.current.then(
      (all) => {
        const g = canvas.current?.getContext("2d", { alpha: false });
        const still = all[0];
        if (gone || !g || !still) return;
        if (g.canvas.width !== still.naturalWidth) {
          g.canvas.width = still.naturalWidth;
          g.canvas.height = still.naturalHeight;
        }
        const tick = () => {
          at.current += (to - at.current) * (first ? 0.03 : 0.085);
          const end = Math.abs(to - at.current) < 0.04;
          if (end) at.current = to;
          const image = all[Math.round(at.current)];
          if (image) g.drawImage(image, 0, 0);
          if (!end) frame = requestAnimationFrame(tick);
        };
        frame = requestAnimationFrame(tick);
      },
      () => {
        images.current = null; // tries again next time
      },
    );
    return () => {
      gone = true;
      cancelAnimationFrame(frame);
    };
  }, [car.slug, first, playing]);

  return (
    <div className="short-turn">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={card(car.slug)} alt={`${car.marca} ${car.nome}`} width={1440} height={900} loading={first ? "eager" : "lazy"} />
      <canvas ref={canvas} aria-hidden />
    </div>
  );
}
