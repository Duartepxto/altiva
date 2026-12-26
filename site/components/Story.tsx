"use client";

import Link from "next/link";
import { useCallback, useRef, useState } from "react";
import { step, type ReadyCar } from "@/lib/cars";
import { useFilm } from "./useFilm";
import { useScroll } from "./useScroll";

/** The camera walks the whole way round the car as the page scrolls. The dots change its paint. */
export function Walk({ car }: { car: ReadyCar }) {
  const box = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const { passos, inicio } = car.volta;
  const paints = car.categorias.find((c) => c.id === "pintura")?.opcoes.filter((o) => o.pronta && o.cor) ?? [];
  const [paint, setPaint] = useState(paints[0]);
  const id = paint?.id ?? "";
  const show = useFilm(
    canvas,
    useCallback((i: number) => step(car.slug, id, (inicio + i) % passos), [car.slug, id, inicio, passos]),
    passos,
  );
  useScroll(
    box,
    useCallback(
      (p: number) => {
        show(p);
        box.current?.style.setProperty("--p", p.toFixed(4));
      },
      [show],
    ),
  );
  return (
    <section className="walk" ref={box} style={{ height: "340vh" }} aria-label={`Volta ao ${car.nome}`}>
      <div className="pin">
        <canvas ref={canvas} role="img" aria-label={`${car.marca} ${car.nome} em ${paint?.nome.toLowerCase()}, visto a andar à volta`} />
        <h2>Exterior a 360°</h2>
        <div>
          <ul>
            {paints.map((o) => (
              <li key={o.id}>
                <button type="button" aria-pressed={o === paint} aria-label={o.nome} title={o.nome} onClick={() => setPaint(o)}>
                  <i style={{ backgroundColor: o.cor }} />
                </button>
              </li>
            ))}
          </ul>
          <Link className="button dark" href={`/configurar/${car.slug}`}>
            Configurar
          </Link>
        </div>
        <b aria-hidden />
      </div>
    </section>
  );
}
