"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { emblem, entrance, FRAME, isReady, LAUNCH_STEPS, launchFrame, SMOKE, smoke, type Car, type Spot } from "@/lib/cars";
import { launch, risen } from "@/lib/launch";
import { Name } from "./Name";
import { VisitButton } from "./Visit";
import { useFilm } from "./useFilm";
import { useScroll } from "./useScroll";
import { calm, narrow, seeThrough } from "./useTurn";

const frameBox: React.CSSProperties = { top: `${FRAME.top * 100}%`, height: `${(FRAME.bottom - FRAME.top) * 100}%` };

/** Lays the smoke over the spot where the tyre touches the floor, at the right size for its distance. */
const over = ([x, y, metre]: Spot): React.CSSProperties => ({ left: `${(x - SMOKE.from * metre) * 100}%`, bottom: `${(1 - y) * 100}%`, width: `${SMOKE.wide * metre * 100}%` });

/** How long the car takes to catch up with a page that went down before it had stopped, in milliseconds. */
const CATCH_UP = 450;

/** The first screen of a car. It comes in fast, brakes and stops. Going down the page makes it leave: the wheels spin, the tyres smoke and it drives away. */
export function Opening({ car, enters }: { car: Car; enters: boolean }) {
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

  // "wait" until it is known whether this browser can show the entrance; "in" while it plays; "still" once the car stands
  const [stage, setStage] = useState<"wait" | "in" | "still">("wait");
  const page = useRef(0);
  const share = useRef(0);
  const settle = useCallback(() => setStage("still"), []);

  useEffect(() => setStage(!enters || calm() || !seeThrough() || window.scrollY > window.innerHeight * 0.2 ? "still" : "in"), [enters]);

  // Loading the page again before the video starts it over, and the car comes in once more. From the video on, the browser goes back to where it
  // was. It has to know while the page still scrolls: when the page is on its way out it may be too late
  useEffect(() => {
    if (history.scrollRestoration === "manual") window.scrollTo({ top: 0, behavior: "instant" });
    const mark = () => {
      const video = narrow() ? document.getElementById("fotografias") : box.current?.nextElementSibling;
      if (!video) return;
      const want = video.getBoundingClientRect().top < window.innerHeight / 2 ? "auto" : "manual";
      if (history.scrollRestoration !== want) history.scrollRestoration = want;
    };
    window.addEventListener("scroll", mark, { passive: true });
    return () => {
      window.removeEventListener("scroll", mark);
      history.scrollRestoration = "auto";
    };
  }, []);

  // A film that does not get going must not keep the car away
  useEffect(() => {
    if (stage !== "in") return;
    const timer = setTimeout(settle, 5000);
    return () => clearTimeout(timer);
  }, [settle, stage]);

  const show = useCallback(
    (p: number) => {
      const now = launch(p, car);
      drive(now.film);
      puffNear(now.smoke);
      puffFar(Math.max(0, now.smoke - 0.03)); // not in step, or it would look like one cloud twice
      for (const c of [near.current, far.current]) if (c) c.style.opacity = now.thick.toFixed(3);
    },
    [car, drive, puffFar, puffNear],
  );
  const play = useCallback(
    (p: number) => {
      page.current = p;
      show(p * share.current);
    },
    [show],
  );
  useScroll(box, play, 0.14);

  useEffect(() => {
    if (stage !== "still") return;
    const start = performance.now();
    let frame = requestAnimationFrame(function catchUp(now: number) {
      share.current = Math.min(1, Math.max(0, (now - start) / CATCH_UP));
      show(page.current * share.current);
      if (share.current < 1) frame = requestAnimationFrame(catchUp);
    });
    return () => cancelAnimationFrame(frame);
  }, [show, stage]);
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
          {stage === "in" && <video className="car" src={entrance(car.slug)} style={frameBox} autoPlay muted playsInline preload="auto" onEnded={settle} onError={settle} onPause={settle} aria-hidden />}
          <canvas
            className="car"
            ref={film}
            style={{ ...frameBox, visibility: stage === "still" ? "visible" : "hidden" }}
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
