"use client";

import Link from "next/link";
import { useCallback, useRef, useState } from "react";
import { emblem, ofBrand } from "@/lib/cars";
import { convoy } from "@/lib/launch";
import { Side, type Wheels } from "./Side";
import { useScroll } from "./useScroll";

/** A brand: its logo on the wall and its cars driving past, one after the other, as the page scrolls. */
export function Brand({ name }: { name: string }) {
  const cars = ofBrand(name);
  const box = useRef<HTMLElement>(null);
  const movers = useRef<(HTMLLIElement | null)[]>([]);
  const wheels = useRef<(Wheels | null)[]>([]);
  const [at, setAt] = useState(0);
  const last = cars.length - 1;

  const draw = useCallback(
    (p: number) => {
      movers.current.forEach((el, i) => {
        const car = cars[i];
        if (!el || !car) return;
        const wide = el.offsetWidth;
        const far = (window.innerWidth + wide) / 2 / wide;
        const x = convoy(p, i, last) * far;
        el.style.transform = `translate3d(${x * wide}px, 0, 0)`;
        el.style.visibility = Math.abs(x) >= far ? "hidden" : "visible";
        wheels.current[i]?.roll(x / car.rodas.frente[2], x / car.rodas.tras[2]);
      });
      setAt(Math.round(Math.max(0, p) * last));
    },
    // The cars of a brand never change while the page is open
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [last],
  );
  useScroll(box, draw, 0.13, true);

  const jump = (i: number) => {
    const el = box.current;
    if (el) window.scrollTo({ top: el.offsetTop + (i / Math.max(1, last)) * (el.offsetHeight - window.innerHeight), behavior: "smooth" });
  };

  return (
    <section className="brand" ref={box} aria-label={name} style={{ "--tint": cars[at]?.tom, height: `${100 + last * 110}vh` } as React.CSSProperties}>
      <div className="pin">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="brand-logo" src={emblem(name)} alt={name} loading="lazy" />
        <ul>
          {cars.map((c, i) => (
            <li
              key={c.slug}
              ref={(el) => {
                movers.current[i] = el;
              }}
            >
              <Link href={`/carros/${c.slug}`} aria-label={`${c.marca} ${c.nome}`} tabIndex={i === at ? 0 : -1}>
                <Side
                  car={c}
                  ref={(w: Wheels | null) => {
                    wheels.current[i] = w;
                  }}
                />
              </Link>
            </li>
          ))}
        </ul>
        <div className="brand-names">
          {cars.map((c, i) => (
            <button key={c.slug} type="button" aria-pressed={i === at} onClick={() => jump(i)}>
              {c.nome}
            </button>
          ))}
        </div>
        <div className="brand-text" key={at}>
          <p>{cars[at]?.texto}</p>
          <Link className="button dark" href={`/carros/${cars[at]?.slug}`}>
            Ver o carro
          </Link>
        </div>
      </div>
    </section>
  );
}
