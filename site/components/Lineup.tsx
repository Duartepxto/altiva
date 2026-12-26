"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { cars, emblem, nose, NOSE_STEPS, type Car } from "@/lib/cars";
import { nearestOf } from "@/lib/turn";
import { loadAll } from "./useScroll";
import { calm } from "./useTurn";

const TIME = 850; // as long as the opening in the styles

/** One car of the first screen. As its slice opens, the car turns from its nose to three quarters. */
function Slice({ car, i, open, onOpen }: { car: Car; i: number; open: boolean; onOpen: () => void }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<(HTMLImageElement | undefined)[]>([]);
  const at = useRef(open ? NOSE_STEPS - 1 : 0);

  const draw = useCallback(() => {
    const k = nearestOf(images.current, at.current);
    const g = canvas.current?.getContext("2d");
    const image = k === null ? undefined : images.current[k];
    if (!g || !image) return;
    g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    g.drawImage(image, 0, 0, g.canvas.width, g.canvas.height);
  }, []);

  useEffect(() => {
    images.current = [];
    const order = Array.from({ length: NOSE_STEPS }, (_, k) => k).sort((a, b) => Math.min(a, NOSE_STEPS - 1 - a) - Math.min(b, NOSE_STEPS - 1 - b));
    return loadAll(
      order.map((k) => nose(car.slug, k)),
      (image, n) => {
        images.current[order[n]!] = image;
        draw();
      },
    );
  }, [car.slug, draw]);

  useEffect(() => {
    const from = at.current;
    const to = open ? NOSE_STEPS - 1 : 0;
    if (from === to) return;
    const begin = performance.now();
    let frame = requestAnimationFrame(function tick(now) {
      const t = calm() ? 1 : Math.min(1, Math.max(0, now - begin) / TIME);
      at.current = from + (to - from) * (1 - (1 - t) ** 2.6);
      draw();
      if (t < 1) frame = requestAnimationFrame(tick);
    });
    return () => cancelAnimationFrame(frame);
  }, [open, draw]);

  return (
    <li data-open={open} style={{ "--tint": car.tom, "--i": i } as React.CSSProperties} onPointerEnter={onOpen}>
      <Link href={`/carros/${car.slug}`} aria-label={`${car.marca} ${car.nome}`} onFocus={onOpen}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="maker" src={emblem(car.marca)} alt="" />
        <span className="upright">{car.nome}</span>
        <h2>
          {[...car.nome].map((letter, k) => (
            <span key={k} style={{ "--k": k } as React.CSSProperties}>
              {letter}
            </span>
          ))}
        </h2>
        <canvas ref={canvas} width={1120} height={644} aria-hidden />
        <p>{car.texto}</p>
      </Link>
    </li>
  );
}

/** The first screen: every car side by side, nose to the visitor. The one pointed at makes room for itself. */
export function Lineup() {
  const [at, setAt] = useState(0);
  return (
    <section className="lineup" aria-label="Os carros">
      <h1 className="unseen">Altiva, os carros</h1>
      <ul>
        {cars.map((c, i) => (
          <Slice key={c.slug} car={c} i={i} open={i === at} onOpen={() => setAt(i)} />
        ))}
      </ul>
    </section>
  );
}
