"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";
import type { ReadyCar } from "@/lib/cars";
import { calm, useTurn } from "./useTurn";

const EVERY = 2;
const SWEEP = 76; // steps the car turns while the visitor scrolls past

/** The first screen: scrolling turns the car from its nose to its wing. */
export function Hero({ car }: { car: ReadyCar }) {
  const { passos, inicio } = car.volta;
  const { canvas, show, sharpen } = useTurn(car.slug, passos, inicio, (i) => i >= inicio && i <= inicio + SWEEP && (i - inicio) % EVERY === 0);
  const box = useRef<HTMLElement>(null);

  useEffect(() => {
    let frame = 0;
    let at = inicio;
    let rest = 0;
    const goal = () => {
      const r = box.current?.getBoundingClientRect();
      if (!r || calm()) return inicio;
      const p = Math.min(1, Math.max(0, -r.top / Math.max(1, r.height - window.innerHeight)));
      return inicio + p * SWEEP;
    };
    const tick = () => {
      const to = goal();
      at += (to - at) * 0.14;
      if (Math.abs(to - at) > 0.05) {
        show(at);
        frame = requestAnimationFrame(tick);
      } else {
        at = to;
        frame = 0;
        window.clearTimeout(rest);
        rest = window.setTimeout(() => sharpen(at), 160);
      }
    };
    const wake = () => {
      if (!frame) frame = requestAnimationFrame(tick);
    };
    wake();
    window.addEventListener("scroll", wake, { passive: true });
    return () => {
      window.removeEventListener("scroll", wake);
      cancelAnimationFrame(frame);
      window.clearTimeout(rest);
    };
  }, [inicio, sharpen, show]);

  return (
    <section className="hero" ref={box}>
      <div className="hero-view">
        <canvas ref={canvas} role="img" aria-label={`${car.marca} ${car.nome} a rodar no ateliê`} />
        <div className="hero-words">
          <h1>Cada carro, visto de todos os lados</h1>
          <p>Modelados por nós, peça a peça, e mostrados no nosso ateliê.</p>
          <Link className="action" href="/carros">
            Ver os carros
          </Link>
        </div>
      </div>
    </section>
  );
}
