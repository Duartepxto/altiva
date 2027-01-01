"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { cars, dragging, emblem, FRAME, launchFrame, readyCars, step, type ReadyCar } from "@/lib/cars";
import { height } from "@/lib/names";
import { REACH, reel } from "@/lib/reel";
import { stacked, type Parked, type Stacked } from "@/lib/stacked";
import { Clip } from "./Clip";
import { Icon } from "./Icon";
import { Name } from "./Name";
import { calm } from "./useTurn";

/** From one car to the next, in screens: about as far as the car itself goes, so that it keeps up with the thumb. */
const WAY = 0.6;
const WINDOWS = height(cars.length) - 1;

/** A finger that has hold of a car: where it began, and how fast it goes in points per millisecond. */
interface Hold {
  x: number;
  from: number;
  last: number;
  time: number;
  speed: number;
}

/** The way from one car to the next, in points of the page. */
const length = (el: HTMLElement): number => (el.offsetHeight * WAY) / (1 + WINDOWS * WAY);
/** How far the page went along the road, in cars. */
const road = (el: HTMLElement): number => -el.getBoundingClientRect().top / length(el);
const go = (el: HTMLElement, i: number, behavior: ScrollBehavior = "smooth"): void =>
  window.scrollTo({ top: window.scrollY + el.getBoundingClientRect().top + i * length(el), behavior });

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

/** The cars, one behind the other on the same road: going down the page, or dragging sideways, pulls the next one to its place. */
function Parade() {
  const box = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const logos = useRef<(HTMLButtonElement | null)[]>([]);
  const videos = useRef<(HTMLVideoElement | null)[]>([]);
  const hold = useRef<Hold | null>(null);
  const dragged = useRef(false); // the finger moved the car, so it did not touch a link
  const [at, setAt] = useState(0);
  const [plain, setPlain] = useState(false);
  const car = cars[at]!;

  useEffect(() => {
    const [el, paper] = [box.current, canvas.current];
    if (!el) return;
    const painter: Stacked | null = paper && !calm() ? stacked(paper) : null;
    if (!painter) setPlain(true);
    const films = painter ? videos.current.map((v) => v && reel(v, painter.take, () => setPlain(true))) : [];
    let frame = 0;
    let x = -1; // where the road is, in cars
    let coming = true; // the first one comes in by itself
    let touched = false;
    let last = 0;
    let rest = 0;
    const goal = (): number => Math.min(cars.length - 1, Math.max(0, road(el)));

    const tick = (now: number): void => {
      const to = goal();
      const dt = Math.min(50, now - (last || now - 16));
      last = now;
      if (!painter) x = to;
      if (Math.abs(to - x) > 1.5) x = to - Math.sign(to - x); // a far one does not pull all the others through the picture
      // Under the finger the car goes along; by itself it rolls to its place and slows down
      coming &&= x < -0.002 && to === 0;
      const weight = coming ? 420 : hold.current || touched ? 35 : 190;
      // The first one waits until there is a film of it
      if (!coming || (films[0]?.video.readyState ?? 4) >= 2) x += (to - x) * (1 - Math.exp(-dt / weight));
      if (Math.abs(to - x) < 0.0004) x = to;
      setAt(Math.min(cars.length - 1, Math.max(0, Math.round(x))));
      logos.current.forEach((l, i) => l?.style.setProperty("--on", `${Math.max(0, 1 - Math.abs(x - i) * 1.6)}`));
      let busy = false;
      if (painter) {
        const there: Parked[] = [];
        films.forEach((film, i) => {
          const from = (x - i) * REACH;
          if (film && !film.video.error && Math.abs(x - i) < 1.5) film.wake();
          if (!film || film.video.error || Math.abs(from) >= REACH) return;
          const shown = film.seek(from);
          busy ||= film.busy(from);
          if (shown !== null) there.push({ video: film.video, shift: from - shown });
        });
        painter.draw(there);
      }
      frame = x === to && !busy ? 0 : requestAnimationFrame(tick);
      if (!frame) last = 0;
    };
    const wake = (): void => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    // Nobody leaves a car half way: once the page stands still, the nearest one goes to its place
    const settle = (): void => {
      const p = road(el);
      if (hold.current || p <= 0 || p >= cars.length - 1 || Math.abs(p - Math.round(p)) < 0.01) return;
      go(el, Math.round(p));
    };
    const moved = (): void => {
      wake();
      clearTimeout(rest);
      rest = window.setTimeout(settle, 140);
    };
    const finger = (e: TouchEvent): void => {
      clearTimeout(rest);
      touched = e.touches.length > 0;
      if (e.type !== "touchstart" && !e.touches.length) rest = window.setTimeout(settle, 140);
    };
    wake();
    const loaded = videos.current.filter((v) => v !== null);
    loaded.forEach((v) => v.addEventListener("loadeddata", wake));
    window.addEventListener("scroll", moved, { passive: true });
    window.addEventListener("resize", wake);
    for (const kind of ["touchstart", "touchmove", "touchend", "touchcancel"] as const) window.addEventListener(kind, finger, { passive: true });
    return () => {
      cancelAnimationFrame(frame);
      clearTimeout(rest);
      loaded.forEach((v) => v.removeEventListener("loadeddata", wake));
      window.removeEventListener("scroll", moved);
      window.removeEventListener("resize", wake);
      for (const kind of ["touchstart", "touchmove", "touchend", "touchcancel"] as const) window.removeEventListener(kind, finger);
      films.forEach((f) => f?.free());
      painter?.free();
    };
  }, []);

  // Sideways the finger has the car itself; up and down it is the page
  const down = (e: React.PointerEvent): void => {
    dragged.current = false;
    if (!box.current || !e.isPrimary || e.button) return;
    const from = Math.min(cars.length - 1, road(box.current));
    hold.current = { x: e.clientX, from, last: e.clientX, time: e.timeStamp, speed: 0 };
  };
  const move = (e: React.PointerEvent): void => {
    const h = hold.current;
    const el = box.current;
    const wide = canvas.current?.clientWidth || window.innerWidth;
    if (!h || !el || !e.isPrimary) return;
    const far = e.clientX - h.x;
    if (!dragged.current) {
      if (Math.abs(far) < 8) return;
      dragged.current = true;
      e.currentTarget.setPointerCapture(e.pointerId);
    }
    const dt = e.timeStamp - h.time;
    if (dt > 0) h.speed = 0.6 * ((e.clientX - h.last) / dt) + 0.4 * h.speed;
    [h.last, h.time] = [e.clientX, e.timeStamp];
    const to = h.from + Math.min(1, Math.max(-1, far / (wide * REACH)));
    go(el, Math.min(cars.length - 1, Math.max(0, to)), "instant");
  };
  const up = (e: React.PointerEvent): void => {
    const h = hold.current;
    hold.current = null;
    const el = box.current;
    if (!h || !el || !dragged.current) return;
    const far = (h.last - h.x) / ((canvas.current?.clientWidth || window.innerWidth) * REACH);
    const speed = e.timeStamp - h.time < 90 ? h.speed : 0; // it stood still before letting go
    const on = Math.abs(speed) > 0.35 ? Math.sign(speed) === Math.sign(far) : Math.abs(far) > 0.25;
    const to = Math.round(h.from) + (on ? Math.sign(far) : 0);
    go(el, Math.min(cars.length - 1, Math.max(0, to)), "instant"); // the car still rolls there, see tick
  };

  const jump = (i: number): void => {
    if (box.current) go(box.current, i, "instant");
  };

  return (
    <section className="parade" ref={box} aria-label="Os carros" style={{ "--tint": car.tom, height: `${(1 + WINDOWS * WAY) * 100}svh` } as React.CSSProperties}>
      <div
        className="pin"
        onPointerDown={down}
        onPointerMove={move}
        onPointerUp={up}
        onPointerCancel={up}
        onClickCapture={(e) => {
          if (!dragged.current) return;
          e.preventDefault();
          e.stopPropagation();
          dragged.current = false;
        }}
      >
        <h1 className="unseen">Altiva, os carros</h1>
        <div className="parade-back" key={car.slug} aria-hidden>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img className="parade-logo" src={emblem(car.marca)} alt="" draggable={false} />
          <Name car={car} />
        </div>
        <Link className="film" href={`/carros/${car.slug}`} tabIndex={-1} aria-hidden draggable={false}>
          <span style={{ top: `${FRAME.top * 100}%`, height: `${(FRAME.bottom - FRAME.top) * 100}%` }}>
            {plain ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img key={car.slug} src={launchFrame(car.slug, 0)} alt="" draggable={false} />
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
              src={dragging(c.slug)}
              muted
              playsInline
              preload={Math.abs(i - at) < 2 ? "auto" : "none"}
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
            <Link className="button dark" href={`/carros/${car.slug}`} aria-label={`Ver o ${car.nome}`} draggable={false}>
              Ver o carro
            </Link>
            {at < cars.length - 1 && (
              <button type="button" className="parade-next" aria-label={`O carro seguinte, ${cars[at + 1]!.nome}`} onClick={() => jump(at + 1)}>
                <Icon name="down" />
              </button>
            )}
          </div>
        </div>
        <div className="parade-logos">
          {cars.map((c, i) => (
            <button
              key={c.slug}
              type="button"
              aria-label={`${c.marca} ${c.nome}`}
              aria-current={i === at}
              onClick={() => jump(i)}
              ref={(el) => {
                logos.current[i] = el;
              }}
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={emblem(c.marca)} alt="" draggable={false} />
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
