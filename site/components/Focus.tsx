"use client";

import { useState } from "react";
import { pagePicture, type Car } from "@/lib/cars";

/** What stands out: titles on one side, the picture of the open one on the other. */
export function Focus({ car }: { car: Car }) {
  const [at, setAt] = useState(0);
  const open = car.destaques[at]!;
  return (
    <div className="focus">
      <ul>
        {car.destaques.map((h, i) => (
          <li key={h.imagem} data-open={i === at}>
            <button type="button" aria-expanded={i === at} onClick={() => setAt(i)}>
              {h.titulo}
            </button>
            <div inert={i !== at}>
              <p>{h.texto}</p>
            </div>
          </li>
        ))}
      </ul>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img key={open.imagem} src={pagePicture(car.slug, open.imagem)} alt={open.titulo} />
    </div>
  );
}
