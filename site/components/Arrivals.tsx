"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { cars, cutout, emblem, FRAME, launchFrame, parkingSmall, readyCars, step, type ReadyCar } from "@/lib/cars";
import { change, driver, type Driver } from "@/lib/driver";
import { height, place, shown } from "@/lib/names";
import { stacked, type Stacked } from "@/lib/stacked";
import { Clip } from "./Clip";
import { Icon } from "./Icon";
import { Name } from "./Name";
import { useScroll } from "./useScroll";
import { calm } from "./useTurn";

/** From one car to the next, in screens: a phone moves far with every flick, but a car needs time to arrive. */
const WAY = 0.8;
/** A little faster than on a computer: nobody waits long with a thumb on the page. */
const PACE = 1.2;
const WINDOWS = height(cars.length) - 1;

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

/** The cars, one after the other: going down the page, the one in the picture drives off and the next one rolls in and stops. */
function Parade() {
  const box = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const marks = useRef<HTMLDivElement>(null);
  const videos = useRef<(HTMLVideoElement | null)[]>([]);
  const drivers = useRef<(Driver | null)[]>([]);
  const inside = useRef<boolean[]>([]); // which cars are in the picture
  const wake = useRef<() => void>(() => undefined);
  const [at, setAt] = useState(0);
  const [here, setHere] = useState(true);
  const [plain, setPlain] = useState(false);
  const car = cars[at]!;

  useScroll(
    box,
    useCallback((p: number) => setAt((now) => shown(place(p, cars.length), now, cars.length)), []),
    1,
  );

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const gone = new IntersectionObserver(([e]) => {
      setHere(!!e?.isIntersecting);
      if (!e?.isIntersecting) drivers.current.forEach((d) => d?.reset());
    });
    gone.observe(el);
    return () => gone.disconnect();
  }, []);

  // The films are never seen themselves: this draws the cars that are in the picture, without what is round them
  useEffect(() => {
    const el = canvas.current;
    const painter: Stacked | null = el && !calm() ? stacked(el) : null;
    if (!painter) return setPlain(true);
    const films = [...videos.current]; // React lets go of its own list before this effect is undone
    let frame = 0;
    const tick = (): void => {
      const now = films.filter((v, i): v is HTMLVideoElement => !!v && !!inside.current[i]);
      painter.draw(now);
      frame = now.some((v) => !v.paused || v.seeking || v.readyState < 2) ? requestAnimationFrame(tick) : 0;
    };
    wake.current = () => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    drivers.current = cars.map((_, i) =>
      driver(
        () => films[i] ?? null,
        (on) => {
          inside.current[i] = on;
          wake.current();
        },
        PACE,
        () => setPlain(true), // a phone that saves its battery does not start films by itself
      ),
    );
    return () => {
      cancelAnimationFrame(frame);
      frame = 0;
      wake.current = () => undefined;
      drivers.current.forEach((d) => d?.reset());
      drivers.current = [];
      painter.free();
    };
  }, []);

  useEffect(() => {
    if (here && !plain) return change(drivers.current, at);
  }, [at, here, plain]);

  // The small car of the one in view stays in sight
  useEffect(() => {
    const [row, mark] = [marks.current, marks.current?.children[at] as HTMLElement | undefined];
    if (row && mark) row.scrollTo({ left: mark.offsetLeft - (row.clientWidth - mark.clientWidth) / 2, behavior: "smooth" });
  }, [at]);

  const jump = (i: number): void => {
    const el = box.current;
    if (el) window.scrollTo({ top: el.offsetTop + (i / WINDOWS) * (el.offsetHeight - window.innerHeight), behavior: Math.abs(i - at) > 1 ? "instant" : "smooth" });
  };

  return (
    <section className="parade" ref={box} aria-label="Os carros" style={{ "--tint": car.tom, height: `${(1 + WINDOWS * WAY) * 100}svh` } as React.CSSProperties}>
      <div className="pin">
        <h1 className="unseen">Altiva, os carros</h1>
        <div className="parade-back" key={car.slug} aria-hidden>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img className="parade-logo" src={emblem(car.marca)} alt="" />
          <Name car={car} />
        </div>
        <Link className="film" href={`/carros/${car.slug}`} tabIndex={-1} aria-hidden>
          <span style={{ top: `${FRAME.top * 100}%`, height: `${(FRAME.bottom - FRAME.top) * 100}%` }}>
            {plain ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img key={car.slug} src={launchFrame(car.slug, 0)} alt="" />
            ) : (
              <canvas ref={canvas} width={1440} height={502} />
            )}
          </span>
        </Link>
        {!plain &&
          cars.map((c, i) => (
            <video
              key={c.slug}
              className="parade-source"
              ref={(v) => {
                videos.current[i] = v;
              }}
              src={parkingSmall(c.slug)}
              muted
              playsInline
              preload={Math.abs(i - at) < 2 ? "auto" : "none"}
              onEnded={() => {
                inside.current[i] = false;
                wake.current();
              }}
              aria-hidden
            />
          ))}
        <div className="parade-text">
          <div key={car.slug} aria-live="polite">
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
          </div>
          <div className="parade-go">
            <Link className="button dark" href={`/carros/${car.slug}`} aria-label={`Ver o ${car.nome}`}>
              Ver o carro
            </Link>
            {at < cars.length - 1 && (
              <button type="button" className="parade-next" aria-label={`O carro seguinte, ${cars[at + 1]!.nome}`} onClick={() => jump(at + 1)}>
                <Icon name="down" />
              </button>
            )}
          </div>
        </div>
        <div className="parade-marks" ref={marks}>
          {cars.map((c, i) => (
            <button key={c.slug} type="button" aria-label={`${c.marca} ${c.nome}`} aria-current={i === at} onClick={() => jump(i)}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={cutout(c.slug, "lado")} alt="" loading="lazy" />
            </button>
          ))}
        </div>
      </div>
    </section>
  );
}

/** The first page on a phone: the cars arrive one by one, then the film of the first one and its colours. */
export function Arrivals() {
  const [phone, setPhone] = useState(false);
  useEffect(() => {
    const wide = window.matchMedia("(max-width: 959px)");
    const look = (): void => setPhone(wide.matches);
    look();
    wide.addEventListener("change", look);
    return () => wide.removeEventListener("change", look);
  }, []);

  return (
    <div className="hand">
      {phone && <Parade />}
      {phone && <Clip car={cars[0]!} />}
      {phone && readyCars[0] && <Paints car={readyCars[0]} />}
      <p className="all-cars">
        <Link className="button" href="/carros">
          Ver a lista dos {cars.length} carros
        </Link>
      </p>
    </div>
  );
}
