"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { cars, cutout, emblem, isReady, nose, NOSE_STEPS, readyCars, step, type Car, type ReadyCar } from "@/lib/cars";
import { nearestOf } from "@/lib/turn";
import { Clip } from "./Clip";
import { Name } from "./Name";
import { loadAll } from "./useScroll";
import { narrow } from "./useTurn";

/** One picture in three is enough for a car that turns under a finger. The last one, at three quarters, comes first. */
const TURN = Array.from({ length: Math.ceil(NOSE_STEPS / 3) }, (_, k) => NOSE_STEPS - 1 - 3 * k);

/** One car. `place` says how far it is from the middle of the screen, in screens: the car turns towards the visitor as it arrives. */
function Slide({ car, near, listen }: { car: Car; near: boolean; listen: (draw: (away: number) => void) => void }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<(HTMLImageElement | undefined)[]>([]);
  const away = useRef(0);

  const draw = useCallback(() => {
    const k = nearestOf(images.current, (1 - Math.min(1, Math.abs(away.current))) * (NOSE_STEPS - 1));
    const image = k === null ? undefined : images.current[k];
    const g = canvas.current?.getContext("2d");
    if (!g || !image) return;
    g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    g.drawImage(image, 0, 0, g.canvas.width, g.canvas.height);
  }, []);

  useEffect(
    () =>
      listen((at) => {
        away.current = at;
        draw();
      }),
    [draw, listen],
  );

  useEffect(() => {
    if (!narrow()) return;
    const order = (near ? TURN : TURN.slice(0, 1)).filter((k) => !images.current[k]);
    return loadAll(
      order.map((k) => nose(car.slug, k)),
      (image, n) => {
        images.current[order[n]!] = image;
        draw();
      },
    );
  }, [car.slug, draw, near]);

  return (
    <li style={{ "--tint": car.tom } as React.CSSProperties}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="reel-logo" src={emblem(car.marca)} alt="" />
      <Link href={`/carros/${car.slug}`} tabIndex={-1} aria-hidden>
        <Name car={car} />
        <canvas ref={canvas} width={1120} height={458} />
      </Link>
      <div>
        <h2>
          {car.marca} {car.nome}
        </h2>
        <dl>
          {car.factos.map(([value, label]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <Link className="button dark" href={`/carros/${car.slug}`} aria-label={`Ver o ${car.nome}`}>
          Ver o carro
        </Link>
      </div>
    </li>
  );
}

/** A car that changes paint with a touch, and the way into the configurator. */
function Paints({ car }: { car: ReadyCar }) {
  const paints = car.categorias.find((c) => c.id === "pintura")?.opcoes ?? [];
  const [paint, setPaint] = useState(paints[0]);
  return (
    <section className="try" aria-labelledby="cores">
      <h2 id="cores">Escolhe a cor</h2>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={step(car.slug, paint?.id ?? "", car.volta.inicio)} alt={`${car.marca} ${car.nome} em ${paint?.nome}`} loading="lazy" />
      <ul>
        {paints.map((o) => (
          <li key={o.id}>
            <button type="button" aria-pressed={o === paint} aria-label={o.nome} onClick={() => setPaint(o)}>
              <i style={{ backgroundColor: o.cor }} />
            </button>
          </li>
        ))}
      </ul>
      <p>
        <strong>{car.nome}</strong> {paint?.nome}
      </p>
      <Link className="button dark" href={`/configurar/${car.slug}`}>
        Configurar o {car.nome}
      </Link>
    </section>
  );
}

/** The first page on a phone: the cars pass from side to side under the finger. Below them, the film of the one in view and its colours. */
export function Reel() {
  const strip = useRef<HTMLUListElement>(null);
  const marks = useRef<HTMLDivElement>(null);
  const draws = useRef<((away: number) => void)[]>([]);
  const [at, setAt] = useState(0);
  const [phone, setPhone] = useState(false);
  const listeners = useRef(cars.map((_, i) => (draw: (away: number) => void) => void (draws.current[i] = draw)));
  const car = cars[at]!;
  const colours = isReady(car) ? car : readyCars[0];

  useEffect(() => {
    const wide = window.matchMedia("(max-width: 959px)");
    const look = (): void => setPhone(wide.matches);
    look();
    wide.addEventListener("change", look);
    return () => wide.removeEventListener("change", look);
  }, []);

  const moved = useCallback(() => {
    const el = strip.current;
    if (!el?.clientWidth) return;
    const x = el.scrollLeft / el.clientWidth;
    draws.current.forEach((draw, i) => draw(x - i));
    setAt(Math.min(cars.length - 1, Math.max(0, Math.round(x))));
  }, []);
  useEffect(moved, [moved, phone]);

  // The small car of the one in view stays in sight
  useEffect(() => {
    const [row, mark] = [marks.current, marks.current?.children[at] as HTMLElement | undefined];
    if (row && mark) row.scrollTo({ left: mark.offsetLeft - (row.clientWidth - mark.clientWidth) / 2, behavior: "smooth" });
  }, [at]);

  return (
    <div className="hand">
      <section className="reel" aria-label="Os carros">
        <h1 className="unseen">Altiva, os carros</h1>
        <ul ref={strip} onScroll={moved}>
          {cars.map((c, i) => (
            <Slide key={c.slug} car={c} near={phone && Math.abs(i - at) < 2} listen={listeners.current[i]!} />
          ))}
        </ul>
        <div className="reel-marks" ref={marks}>
          {cars.map((c, i) => (
            <button key={c.slug} type="button" aria-label={`${c.marca} ${c.nome}`} aria-current={i === at} style={{ "--tint": c.tom } as React.CSSProperties} onClick={() => strip.current?.scrollTo({ left: i * strip.current.clientWidth, behavior: Math.abs(i - at) > 1 ? "instant" : "smooth" })}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={cutout(c.slug, "lado")} alt="" loading="lazy" />
            </button>
          ))}
        </div>
      </section>
      {phone && <Clip key={car.slug} car={car} />}
      {phone && colours && <Paints key={`${colours.slug}-cores`} car={colours} />}
      <p className="all-cars">
        <Link className="button" href="/carros">
          Ver a lista dos {cars.length} carros
        </Link>
      </p>
    </div>
  );
}
