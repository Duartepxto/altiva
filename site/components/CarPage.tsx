"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { picture, type Picture, type ReadyCar } from "@/lib/cars";
import { shortest, wrap } from "@/lib/turn";
import { calm, useTurn } from "./useTurn";

const TURN_WIDTH = 0.85; // how much of the window one full turn takes

/** Turning by hand: drag with some weight, arrow keys, and gliding to a named view. */
function useSpin(car: ReadyCar) {
  const { passos, inicio } = car.volta;
  const { canvas, loaded, show, sharpen } = useTurn(car.slug, passos, inicio);
  const [view, setView] = useState<number | null>(inicio);
  const s = useRef({ at: inicio, speed: 0, goal: null as number | null, held: false, x: 0, frame: 0, rest: 0 });

  const run = useCallback(() => {
    const m = s.current;
    window.clearTimeout(m.rest);
    if (m.frame) return;
    const tick = () => {
      if (m.goal !== null) {
        const left = shortest(m.at, m.goal, passos);
        m.at += Math.abs(left) < 0.3 || calm() ? left : Math.sign(left) * Math.min(1.6, Math.abs(left) * 0.09 + 0.05);
        if (wrap(m.at - m.goal, passos) === 0) m.goal = null;
      } else if (!m.held) {
        m.at += m.speed;
        m.speed *= calm() ? 0 : 0.93;
      }
      show(m.at);
      if (m.goal !== null || m.held || Math.abs(m.speed) > 0.03) {
        m.frame = requestAnimationFrame(tick);
      } else {
        m.frame = 0;
        m.speed = 0;
        m.rest = window.setTimeout(() => sharpen(m.at), 120);
      }
    };
    m.frame = requestAnimationFrame(tick);
  }, [passos, sharpen, show]);

  useEffect(() => {
    const m = s.current;
    run();
    return () => {
      cancelAnimationFrame(m.frame);
      m.frame = 0;
      window.clearTimeout(m.rest);
    };
  }, [run]);

  const to = useCallback(
    (goal: number) => {
      s.current.goal = goal;
      s.current.speed = 0;
      setView(goal);
      run();
    },
    [run],
  );
  const nudge = useCallback(
    (by: number) => {
      const m = s.current;
      m.goal = wrap(Math.round((m.goal ?? m.at) + by), passos);
      setView(null);
      run();
    },
    [passos, run],
  );
  const hold = {
    onPointerDown: (e: React.PointerEvent) => {
      if (e.button !== 0) return;
      e.currentTarget.setPointerCapture(e.pointerId);
      Object.assign(s.current, { held: true, x: e.clientX, speed: 0, goal: null });
      run();
    },
    onPointerMove: (e: React.PointerEvent) => {
      const m = s.current;
      if (!m.held) return;
      const by = (-(e.clientX - m.x) / (window.innerWidth * TURN_WIDTH)) * passos;
      m.x = e.clientX;
      m.at += by;
      m.speed = m.speed * 0.6 + by * 0.4;
      if (by) setView(null);
    },
    onPointerUp: () => void (s.current.held = false),
    onPointerCancel: () => void (s.current.held = false),
  };
  return { canvas, loaded, view, to, nudge, hold };
}

function Thumbs({ car, title, items, current, onPick }: { car: ReadyCar; title: string; items: Picture[]; current: string | null; onPick: (id: string) => void }) {
  return (
    <section>
      <h2>{title}</h2>
      <ul className="thumbs">
        {items.map((p) => (
          <li key={p.id}>
            <button type="button" aria-pressed={p.id === current} onClick={() => onPick(p.id)}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={picture(car.slug, p.id, true)} alt="" width={400} height={225} />
              {p.nome}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function CarPage({ car }: { car: ReadyCar }) {
  const { canvas, loaded, view, to, nudge, hold } = useSpin(car);
  const [still, setStill] = useState<string | null>(null);
  const [shown, setShown] = useState<string | null>(null); // the picture that has finished loading
  const stills = [...car.detalhes, ...car.interior];
  const name = stills.find((p) => p.id === still)?.nome;

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      if (e.key === "Escape") setStill(null);
      if (still) return;
      if (e.key === "ArrowLeft") nudge(6);
      if (e.key === "ArrowRight") nudge(-6);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [nudge, still]);

  return (
    <main className="car">
      <div className="viewer" data-still={!!still && shown === still}>
        <canvas ref={canvas} {...hold} role="img" aria-label={`${car.marca} ${car.nome}, por fora. Arrasta ou usa as setas para rodar.`} />
        {still && (
          // eslint-disable-next-line @next/next/no-img-element
          <img key={still} src={picture(car.slug, still)} alt={`${car.marca} ${car.nome}: ${name}`} data-shown={shown === still} onLoad={() => setShown(still)} />
        )}
        <div className="viewer-foot">
          {still ? (
            <button type="button" className="action" onClick={() => setStill(null)}>
              Voltar ao exterior
            </button>
          ) : (
            <p>{loaded < 1 ? `A preparar a volta completa: ${Math.round(loaded * 100)}%` : "Arrasta para rodar"}</p>
          )}
        </div>
      </div>

      <aside className="panel">
        <Link className="back" href="/#carros">
          Todos os carros
        </Link>
        <header>
          <p className="version">{car.versao}</p>
          <h1>
            <span>{car.marca}</span> {car.nome}
          </h1>
          <p>{car.texto}</p>
        </header>
        <dl>
          {car.factos.map(([value, label]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <p className="engine">Motor {car.motor}</p>
        <section>
          <h2>Exterior</h2>
          <ul className="views">
            {car.vistas.map((v) => (
              <li key={v.passo}>
                <button
                  type="button"
                  aria-pressed={!still && view === v.passo}
                  onClick={() => {
                    setStill(null);
                    to(v.passo);
                  }}
                >
                  {v.nome}
                </button>
              </li>
            ))}
          </ul>
        </section>
        <section>
          <h2>Pintura</h2>
          <p className="paint">
            <span style={{ background: car.original }} /> Original
          </p>
          <p className="note">As outras cores entram a seguir.</p>
        </section>
        <Thumbs car={car} title="Detalhes" items={car.detalhes} current={still} onPick={setStill} />
        <Thumbs car={car} title="Interior" items={car.interior} current={still} onPick={setStill} />
      </aside>
    </main>
  );
}
