"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef } from "react";
import { emblem, isReady, SMOKE, smoke, type Car } from "@/lib/cars";
import { launch } from "@/lib/launch";
import { nearestOf } from "@/lib/turn";
import { Name } from "./Name";
import { Side, type Wheels } from "./Side";
import { loadAll, useScroll } from "./useScroll";
import { calm } from "./useTurn";

/** The first screen of a car. Going down the page makes it leave: the wheels spin, the tyre smokes and it drives away. */
export function Opening({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const moving = useRef<HTMLDivElement>(null);
  const wheels = useRef<Wheels>(null);
  const cloud = useRef<HTMLCanvasElement>(null);
  const puffs = useRef<(HTMLImageElement | undefined)[]>([]);
  const front = car.tracao === "Dianteira";
  const [x, y, r] = car.rodas[front ? "frente" : "tras"];

  const draw = useCallback(
    (p: number) => {
      const el = moving.current;
      if (!el) return;
      const wide = el.offsetWidth;
      const room = (window.innerWidth - (window.innerWidth - wide) / 2) / wide; // what it takes to leave the window
      const now = launch(p, room);
      el.style.transform = `translate3d(${now.away * wide}px, 0, 0)`;
      const roll = (radius: number) => now.away / radius;
      const free = roll(car.rodas[front ? "tras" : "frente"][2]);
      const pulling = roll(r) + now.slip;
      wheels.current?.roll(front ? pulling : free, front ? free : pulling);
      const g = cloud.current?.getContext("2d");
      if (!g) return;
      g.clearRect(0, 0, g.canvas.width, g.canvas.height);
      const k = now.smoke > 0 ? nearestOf(puffs.current, now.smoke * (SMOKE.steps - 1)) : null;
      const puff = k === null ? undefined : puffs.current[k];
      if (!puff) return;
      g.globalAlpha = now.thick;
      g.drawImage(puff, 0, 0, g.canvas.width, g.canvas.height);
    },
    [car, front, r],
  );
  useScroll(box, draw, 0.11);

  useEffect(() => {
    if (calm()) return;
    puffs.current = [];
    return loadAll(
      Array.from({ length: SMOKE.steps }, (_, i) => smoke(i)),
      (image, i) => {
        puffs.current[i] = image;
      },
    );
  }, []);

  return (
    <section className="opening" ref={box} aria-label={`${car.marca} ${car.nome}`}>
      <div className="pin">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="opening-logo" src={emblem(car.marca)} alt={car.marca} />
        <Name car={car} />
        <div className="road">
          <div className="side" ref={moving}>
            <Side car={car} ref={wheels} first />
          </div>
          <canvas
            className="smoke"
            ref={cloud}
            width={1280}
            height={1280 / SMOKE.shape}
            style={{ width: `${SMOKE.wide * 100}%`, left: `${(x - SMOKE.from * SMOKE.wide) * 100}%`, bottom: `${(1 - (y + r) / (952 / 2560)) * 100}%` }}
            aria-hidden
          />
        </div>
        <div className="opening-text">
          <div>
            <h1>
              {car.marca} {car.nome}
            </h1>
            <p>{car.versao}</p>
          </div>
          <dl>
            {car.factos.map(([value, label]) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
          {isReady(car) ? (
            <Link className="button dark" href={`/configurar/${car.slug}`}>
              Configurar
            </Link>
          ) : (
            <a className="button dark" href="#dados">
              Dados técnicos
            </a>
          )}
        </div>
      </div>
    </section>
  );
}
