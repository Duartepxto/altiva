"use client";

import Link from "next/link";
import { useCallback, useEffect, useImperativeHandle, useRef, useState, type Ref } from "react";
import { emblem, FRAME, launchFrame, ofBrand, PARKED, parking, type Car } from "@/lib/cars";
import { black, height, place, shown } from "@/lib/names";
import { useScroll } from "./useScroll";
import { calm } from "./useTurn";

/** From this second of its film on, a car that is leaving has made room for the next one. */
const ROOM = PARKED + 0.9;
/** A car that has to go before it even stopped drives through a little faster. */
const HURRY = 1.7;

interface Driver {
  /** Comes in from behind. False while it is still driving out of the picture: ask again. */
  arrive: () => boolean;
  /** Goes on to the front and out of the picture. */
  leave: () => void;
  /** Nobody would run into it. */
  clear: () => boolean;
  /** Back to the start, out of sight. */
  reset: () => void;
}

/** Safari plays these videos on a black background, so there the car is a still picture. */
const seeThrough = (): boolean => !/apple/i.test(navigator.vendor);

/** One car that rolls in, brakes and stops, and later pulls away. The film runs by itself, at the speed of a real car. */
function Parking({ car, ref, current }: { car: Car; ref: Ref<Driver>; current: boolean }) {
  const video = useRef<HTMLVideoElement>(null);
  const leaving = useRef(false);
  const [plain, setPlain] = useState(false);

  const run = useCallback(() => {
    const v = video.current;
    if (!v) return;
    v.style.opacity = "1";
    v.play().catch(() => undefined);
    const watch = (): void => {
      if (v.paused || v.ended) return;
      const parked = v.currentTime >= PARKED;
      v.playbackRate = leaving.current && !parked ? HURRY : 1;
      if (parked && !leaving.current) v.pause();
      else requestAnimationFrame(watch);
    };
    requestAnimationFrame(watch);
  }, []);

  useEffect(() => setPlain(calm() || !seeThrough()), []);

  useImperativeHandle(
    ref,
    () => ({
      arrive: () => {
        const v = video.current;
        if (!v) return true;
        // Asked back before it stopped: it stops after all
        if (v.currentTime < PARKED) leaving.current = false;
        if (leaving.current && !v.ended) return false;
        if (leaving.current) v.currentTime = 0;
        leaving.current = false;
        if (v.paused && v.currentTime < PARKED) run();
        return true;
      },
      leave: () => {
        const v = video.current;
        if (!v || leaving.current || (v.currentTime === 0 && v.paused)) return;
        leaving.current = true;
        if (v.paused) run();
      },
      clear: () => {
        const v = video.current;
        return !v || (v.currentTime === 0 && v.paused) || v.ended || v.currentTime >= ROOM;
      },
      reset: () => {
        const v = video.current;
        if (!v) return;
        v.pause();
        v.currentTime = 0;
        v.style.opacity = "0";
        leaving.current = false;
      },
    }),
    [run],
  );

  return plain ? (
    // eslint-disable-next-line @next/next/no-img-element
    <img src={launchFrame(car.slug, 0)} alt={`${car.marca} ${car.nome}, de perfil`} loading="lazy" style={{ opacity: current ? 1 : 0 }} />
  ) : (
    <video ref={video} src={parking(car.slug)} muted playsInline preload="auto" style={{ opacity: 0 }} onEnded={(e) => (e.currentTarget.style.opacity = "0")} aria-label={`${car.marca} ${car.nome} a chegar`} />
  );
}

/** A brand: its logo on the wall, and one of its cars parked in front. Going down the page, the next one takes its place. */
export function Brand({ name }: { name: string }) {
  const cars = ofBrand(name);
  const box = useRef<HTMLElement>(null);
  const drivers = useRef<(Driver | null)[]>([]);
  const [at, setAt] = useState(0);
  const [here, setHere] = useState(false);
  const [near, setNear] = useState(false);
  const names = useRef<(HTMLButtonElement | null)[]>([]);
  const many = cars.length;

  useScroll(
    box,
    useCallback((p: number) => setAt((now) => shown(place(p, many), now, many)), [many]),
    1,
  );
  // The black runs from one name to the next with the page, so everybody sees how far the next car is
  useScroll(
    box,
    useCallback((p: number) => {
      names.current.forEach((el, i) => {
        const [from, to] = black(place(p, many), i);
        el?.style.setProperty("--from", `${from * 100}%`);
        el?.style.setProperty("--to", `${to * 100}%`);
      });
    }, [many]),
    0.3,
  );

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    // The first car starts when most of the screen shows, and everything starts over once the brand is out of sight
    const show = new IntersectionObserver(([e]) => e?.isIntersecting && setHere(true), { rootMargin: "-45% 0px" });
    const gone = new IntersectionObserver(([e]) => {
      if (e?.isIntersecting) return setNear(true);
      setHere(false);
      drivers.current.forEach((d) => d?.reset());
    });
    show.observe(el);
    gone.observe(el);
    return () => {
      show.disconnect();
      gone.disconnect();
    };
  }, []);

  // Up or down the page it is the same: the car in the picture goes to the front, and the one asked for comes from behind
  useEffect(() => {
    if (!here) return;
    const others = drivers.current.filter((_, i) => i !== at);
    others.forEach((d) => d?.leave());
    const go = (): boolean => others.every((d) => !d || d.clear()) && (drivers.current[at]?.arrive() ?? true);
    if (go()) return;
    const timer = setInterval(() => go() && clearInterval(timer), 60);
    return () => clearInterval(timer);
  }, [at, here]);

  const jump = (i: number) => {
    const el = box.current;
    if (el) window.scrollTo({ top: el.offsetTop + i * window.innerHeight, behavior: "smooth" });
  };

  return (
    <section className="brand" ref={box} aria-label={name} style={{ height: `${height(many) * 100}vh` }}>
      <div className="pin">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="brand-logo" src={emblem(name)} alt={name} loading="lazy" />
        <Link className="film" href={`/carros/${cars[at]?.slug}`} aria-label={`Ver o ${cars[at]?.nome}`}>
          {near &&
            cars.map((c, i) => (
              <span key={c.slug} style={{ top: `${FRAME.top * 100}%`, height: `${(FRAME.bottom - FRAME.top) * 100}%` }}>
                <Parking
                  car={c}
                  current={i === at}
                  ref={(d: Driver | null) => {
                    drivers.current[i] = d;
                  }}
                />
              </span>
            ))}
        </Link>
        <div className="brand-names">
          {cars.map((c, i) => (
            <button
              key={c.slug}
              type="button"
              aria-pressed={i === at}
              onClick={() => jump(i)}
              ref={(el) => {
                names.current[i] = el;
              }}
            >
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
