"use client";

import { useEffect, useRef } from "react";
import { card, CARD_STEPS, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

/** A wide picture where the camera walks a little round the car as the page scrolls past it. */
export function ShortTurn({ car }: { car: Car }) {
  const box = useRef<HTMLDivElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    if (calm()) return;
    let frame = 0;
    let at = 0;
    let images: HTMLImageElement[] = [];
    let gone = false;
    const goal = () => {
      const r = box.current?.getBoundingClientRect();
      if (!r) return 0;
      const past = (window.innerHeight - r.top) / (window.innerHeight + r.height);
      return Math.min(1, Math.max(0, (past - 0.2) / 0.6)) * (CARD_STEPS - 1);
    };
    const tick = () => {
      const to = goal();
      at += (to - at) * 0.12;
      const image = images[Math.round(at)];
      const g = canvas.current?.getContext("2d", { alpha: false });
      if (g && image) {
        if (g.canvas.width !== image.naturalWidth) {
          g.canvas.width = image.naturalWidth;
          g.canvas.height = image.naturalHeight;
        }
        g.drawImage(image, 0, 0);
      }
      frame = Math.abs(to - at) > 0.02 ? requestAnimationFrame(tick) : 0;
    };
    const wake = () => {
      if (!frame && images.length) frame = requestAnimationFrame(tick);
    };
    const near = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        near.disconnect();
        Promise.all(
          Array.from({ length: CARD_STEPS }, async (_, i) => {
            const image = new Image();
            image.src = card(car.slug, i);
            await image.decode();
            return image;
          }),
        ).then(
          (all) => {
            if (gone) return;
            images = all;
            wake();
          },
          () => undefined, // the still picture stays
        );
      },
      { rootMargin: "600px" },
    );
    if (box.current) near.observe(box.current);
    window.addEventListener("scroll", wake, { passive: true });
    return () => {
      gone = true;
      near.disconnect();
      window.removeEventListener("scroll", wake);
      cancelAnimationFrame(frame);
    };
  }, [car.slug]);

  return (
    <div className="short-turn" ref={box}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={card(car.slug)} alt={`${car.marca} ${car.nome} no ateliê`} loading="lazy" />
      <canvas ref={canvas} aria-hidden />
    </div>
  );
}
