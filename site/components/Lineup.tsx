"use client";

import Link from "next/link";
import { useState } from "react";
import { cars, cutout, emblem, isReady } from "@/lib/cars";
import { wrap } from "@/lib/turn";
import { Icon } from "./Icon";

/** The first screen: one car at a time, each on its own colour, and all of them in a rail below. */
export function Lineup() {
  const [at, setAt] = useState(0);
  const [way, setWay] = useState(1);
  const car = cars[at]!;
  const go = (i: number) => {
    setWay(i > at ? 1 : -1);
    setAt(wrap(i, cars.length));
  };
  return (
    <section className="lineup" aria-label="Os carros" style={{ backgroundColor: car.tom }} onKeyDown={(e) => { if (e.key === "ArrowRight") go(at + 1); if (e.key === "ArrowLeft") go(at - 1); }}>
      <div className="lineup-car" key={car.slug} style={{ "--way": way } as React.CSSProperties}>
        <div aria-live="polite">
          <p className="maker">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={emblem(car.marca)} alt="" />
            {car.marca}
          </p>
          <h1>{car.nome}</h1>
          <p>{car.texto}</p>
          <div className="row">
            <Link className="button dark" href={`/carros/${car.slug}`}>
              Ver o carro
            </Link>
            {isReady(car) && (
              <Link className="button white" href={`/configurar/${car.slug}`}>
                Configurar
              </Link>
            )}
          </div>
        </div>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={cutout(car.slug, "frente-lado")} alt={`${car.marca} ${car.nome}`} />
      </div>
      <div className="rail">
        <button type="button" className="round" aria-label="Carro anterior" onClick={() => go(at - 1)}>
          <Icon name="left" />
        </button>
        <ul>
          {cars.map((c, i) => (
            <li key={c.slug}>
              <button type="button" aria-pressed={i === at} aria-label={`${c.marca} ${c.nome}`} onClick={() => go(i)}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={cutout(c.slug, "lado")} alt="" />
                <span>{c.nome}</span>
              </button>
            </li>
          ))}
        </ul>
        <button type="button" className="round" aria-label="Carro seguinte" onClick={() => go(at + 1)}>
          <Icon name="right" />
        </button>
      </div>
    </section>
  );
}
