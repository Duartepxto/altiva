"use client";

import Link from "next/link";
import { useCallback, useRef } from "react";
import { emblem, FRAME, isReady, LAUNCH_STEPS, launchFrame, SMOKE, smoke, type Car, type Spot } from "@/lib/cars";
import { launch, risen } from "@/lib/launch";
import { Name } from "./Name";
import { VisitButton } from "./Visit";
import { useFilm } from "./useFilm";
import { useScroll } from "./useScroll";

/** Lays the smoke over the spot where the tyre touches the floor, at the right size for its distance. */
const over = ([x, y, metre]: Spot): React.CSSProperties => ({ left: `${(x - SMOKE.from * metre) * 100}%`, bottom: `${(1 - y) * 100}%`, width: `${SMOKE.wide * metre * 100}%` });

/** The first screen of a car. Going down the page makes it leave: the wheels spin, the tyres smoke and it drives away. */
export function Opening({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const screen = useRef<HTMLDivElement>(null);
  const film = useRef<HTMLCanvasElement>(null);
  const near = useRef<HTMLCanvasElement>(null);
  const far = useRef<HTMLCanvasElement>(null);
  const frame = useCallback((i: number) => launchFrame(car.slug, i), [car.slug]);
  const drive = useFilm(film, frame, LAUNCH_STEPS, true);
  const puffNear = useFilm(near, smoke, SMOKE.steps, true);
  const puffFar = useFilm(far, smoke, SMOKE.steps, true);

  const smokes = car.arranque.fumo[1] > 0;

  const play = useCallback(
    (p: number) => {
      const now = launch(p, car);
      drive(now.film);
      puffNear(now.smoke);
      puffFar(Math.max(0, now.smoke - 0.03)); // not in step, or it would look like one cloud twice
      for (const c of [near.current, far.current]) if (c) c.style.opacity = now.thick.toFixed(3);
    },
    [car, drive, puffFar, puffNear],
  );
  useScroll(box, play, 0.14);
  // The way up follows the page exactly, so there is no jump when the page takes over
  useScroll(
    box,
    useCallback((p: number) => {
      if (screen.current) screen.current.style.transform = `translate3d(0, ${-launch(p, car).up * window.innerHeight}px, 0)`;
    }, [car]),
    1,
  );

  return (
    <section className="opening" ref={box} aria-label={`${car.marca} ${car.nome}`} style={{ height: `${(1 + car.percurso) * 100}vh`, marginBottom: `${-risen(car) * 100}vh` }}>
      <div className="pin">
        <div className="screen" ref={screen}>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="opening-logo" src={emblem(car.marca)} alt={car.marca} />
        <Name car={car} />
        <div className="film">
          {smokes && <canvas className="smoke" ref={far} style={over(car.arranque.longe)} aria-hidden />}
          <canvas
            className="car"
            ref={film}
            style={{ top: `${FRAME.top * 100}%`, height: `${(FRAME.bottom - FRAME.top) * 100}%` }}
            role="img"
            aria-label={`${car.marca} ${car.nome}, de perfil`}
          />
          {smokes && <canvas className="smoke" ref={near} style={over(car.arranque.perto)} aria-hidden />}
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
            <VisitButton dark />
          )}
        </div>
        </div>
      </div>
    </section>
  );
}
