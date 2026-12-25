"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { brands, card, CARD_STEPS, isReady, ofBrand, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

/** One car. Under the mouse it turns a little, and turns back when the mouse leaves. */
function Card({ car }: { car: Car }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<Promise<HTMLImageElement[]> | null>(null);
  const state = useRef({ at: 0, to: 0, frame: 0 });

  useEffect(() => {
    const s = state.current;
    return () => cancelAnimationFrame(s.frame);
  }, []);

  const turn = (to: number) => {
    if (calm()) return;
    state.current.to = to;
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
        const s = state.current;
        const g = canvas.current?.getContext("2d", { alpha: false });
        const first = all[0];
        if (!g || !first || s.frame) return;
        if (g.canvas.width !== first.naturalWidth) {
          g.canvas.width = first.naturalWidth;
          g.canvas.height = first.naturalHeight;
        }
        const tick = () => {
          s.at += (s.to - s.at) * 0.085;
          const end = Math.abs(s.to - s.at) < 0.04;
          if (end) s.at = s.to;
          const image = all[Math.round(s.at)];
          if (image) g.drawImage(image, 0, 0);
          s.frame = end ? 0 : requestAnimationFrame(tick);
        };
        s.frame = requestAnimationFrame(tick);
      },
      () => {
        images.current = null; // tries again next time
      },
    );
  };

  const ready = isReady(car);
  const inner = (
    <>
      <div className="card-view">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={card(car.slug)} alt={`${car.marca} ${car.nome}`} width={1440} height={900} loading="lazy" />
        <canvas ref={canvas} aria-hidden />
      </div>
      <div className="card-words">
        <h3>
          <span>{car.marca}</span> {car.nome}
        </h3>
        <p>{car.versao}</p>
        <p className="card-go">{ready ? "Ver o carro" : "Página em preparação"}</p>
      </div>
    </>
  );
  const mouse = { onPointerEnter: () => turn(CARD_STEPS - 1), onPointerLeave: () => turn(0) };
  return (
    <li data-ready={ready} {...mouse}>
      {ready ? (
        <Link href={`/carro/${car.slug}`} onFocus={mouse.onPointerEnter} onBlur={mouse.onPointerLeave}>
          {inner}
        </Link>
      ) : (
        <div>{inner}</div>
      )}
    </li>
  );
}

export function Catalogue() {
  const [brand, setBrand] = useState<string | null>(null);
  return (
    <section className="catalogue" id="carros" aria-labelledby="carros-titulo">
      <div className="catalogue-head">
        <h2 id="carros-titulo">Os carros</h2>
        <div role="group" aria-label="Filtrar por marca">
          {[null, ...brands].map((b) => (
            <button key={b ?? "todos"} type="button" aria-pressed={b === brand} onClick={() => setBrand(b)}>
              {b ?? "Todos"} <span>{ofBrand(b).length}</span>
            </button>
          ))}
        </div>
      </div>
      <ul>
        {ofBrand(brand).map((c) => (
          <Card key={c.slug} car={c} />
        ))}
      </ul>
    </section>
  );
}
