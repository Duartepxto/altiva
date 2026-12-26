"use client";

import Link from "next/link";
import { useState } from "react";
import { cars, cutout, emblem } from "@/lib/cars";

/** The first screen: every car side by side, nose to the visitor. The one pointed at makes room for itself. */
export function Lineup() {
  const [at, setAt] = useState(0);
  return (
    <section className="lineup" aria-label="Os carros">
      <h1 className="unseen">Altiva, os carros</h1>
      <ul>
        {cars.map((c, i) => (
          <li key={c.slug} data-open={i === at} style={{ "--tint": c.tom, "--i": i } as React.CSSProperties} onPointerEnter={() => setAt(i)}>
            <Link href={`/carros/${c.slug}`} aria-label={`${c.marca} ${c.nome}`} onFocus={() => setAt(i)}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img className="maker" src={emblem(c.marca)} alt="" />
              <span className="upright">{c.nome}</span>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img className="nose" src={cutout(c.slug, "frente")} alt="" />
              <div>
                <h2>{c.nome}</h2>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={cutout(c.slug, "frente-lado")} alt="" />
                <p>{c.texto}</p>
              </div>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
