"use client";

import { useRef } from "react";
import { pagePicture, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

/** The best parts of the car, side by side in a row that slides. */
export function Highlights({ car }: { car: Car }) {
  const row = useRef<HTMLUListElement>(null);
  const slide = (way: number) => {
    const item = row.current?.firstElementChild;
    if (item) row.current?.scrollBy({ left: way * item.getBoundingClientRect().width, behavior: calm() ? "auto" : "smooth" });
  };
  return (
    <section className="highlights" aria-labelledby="destaques">
      <div className="section-head">
        <h2 id="destaques">Destaques</h2>
        <div>
          <button type="button" className="action" onClick={() => slide(-1)}>
            Anterior
          </button>
          <button type="button" className="action" onClick={() => slide(1)}>
            Seguinte
          </button>
        </div>
      </div>
      <ul ref={row} tabIndex={0} aria-label="Destaques do carro">
        {car.destaques.map((h) => (
          <li key={h.imagem}>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={pagePicture(car.slug, h.imagem)} alt="" width={1600} height={900} loading="lazy" />
            <h3>{h.titulo}</h3>
            <p>{h.texto}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}
