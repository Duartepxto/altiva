"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef } from "react";
import { emblem, isReady, letter, LETTER_REST, LETTER_STEPS, profile, type Car } from "@/lib/cars";
import { nearestOf } from "@/lib/turn";
import { loadAll } from "./useScroll";
import { calm } from "./useTurn";

/** The first screen of a car: its name in solid letters on the floor behind it, turning with the mouse and the scroll. */
export function Opening({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<(HTMLImageElement | undefined)[]>([]);

  const draw = useCallback((at: number) => {
    const k = nearestOf(images.current, at);
    const g = canvas.current?.getContext("2d");
    const image = k === null ? undefined : images.current[k];
    if (!g || !image) return;
    if (g.canvas.width !== image.naturalWidth) {
      g.canvas.width = image.naturalWidth;
      g.canvas.height = image.naturalHeight;
    }
    g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    g.drawImage(image, 0, 0);
  }, []);

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    images.current = [];
    const still = calm();
    let frame = 0;
    let look = 0;
    let to = 0;
    let turn = still ? LETTER_REST : 0; // the letters arrive turned and settle
    let last = -1;
    const tick = () => {
      const gone = Math.min(1, window.scrollY / window.innerHeight);
      look += (to - look) * 0.08;
      const goal = LETTER_REST + look * 26 + gone * 14;
      turn += (goal - turn) * 0.07;
      const step = Math.round(Math.min(LETTER_STEPS - 1, Math.max(0, turn)));
      if (step !== last) draw((last = step));
      el.style.setProperty("--look", look.toFixed(4));
      el.style.setProperty("--gone", gone.toFixed(4));
      frame = Math.abs(goal - turn) > 0.05 || Math.abs(to - look) > 0.002 ? requestAnimationFrame(tick) : 0;
    };
    const wake = () => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    // The one at rest first, so there is always a name to read; then the others, from there outwards.
    const order = Array.from({ length: LETTER_STEPS }, (_, i) => i).sort((a, b) => Math.abs(a - LETTER_REST) - Math.abs(b - LETTER_REST));
    const stop = loadAll(
      (still ? order.slice(0, 1) : order).map((i) => letter(car.slug, i)),
      (image, k) => {
        images.current[order[k]!] = image;
        draw(turn);
        wake();
      },
    );
    const move = (e: PointerEvent) => {
      to = e.clientX / window.innerWidth - 0.5;
      wake();
    };
    if (!still) {
      el.addEventListener("pointermove", move);
      window.addEventListener("scroll", wake, { passive: true });
    }
    return () => {
      stop();
      cancelAnimationFrame(frame);
      el.removeEventListener("pointermove", move);
      window.removeEventListener("scroll", wake);
    };
  }, [car.slug, draw]);

  return (
    <section className="opening" ref={box} aria-label={`${car.marca} ${car.nome}`}>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className="opening-logo" src={emblem(car.marca)} alt={car.marca} />
      <div className="set">
        <canvas ref={canvas} width={1600} height={LETTER_HEIGHT} aria-hidden />
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="side" src={profile(car.slug)} alt={`${car.marca} ${car.nome}, de perfil`} fetchPriority="high" />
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
    </section>
  );
}

const LETTER_HEIGHT = 540;
