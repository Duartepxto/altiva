"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { card, picture, step, type Category, type ReadyCar } from "@/lib/cars";
import { choose, standard, summary } from "@/lib/config";
import { shortest, wrap } from "@/lib/turn";
import { calm, useTurn } from "./useTurn";

const TURN_WIDTH = 0.85; // how much of the window one full turn takes

/** Turning by hand: drag with some weight, arrow keys, and gliding to a named view. */
function useSpin(car: ReadyCar) {
  const { passos, inicio } = car.volta;
  const { canvas, loaded, show, sharpen } = useTurn(car.slug, passos, inicio);
  const [view, setView] = useState<number | null>(inicio);
  const s = useRef({ at: inicio, speed: 0, goal: null as number | null, held: false, x: 0, frame: 0, rest: 0, tour: 0 });

  const run = useCallback(() => {
    const m = s.current;
    window.clearTimeout(m.rest);
    if (m.frame) return;
    const tick = () => {
      if (m.tour > 0) {
        const by = Math.min(m.tour, calm() ? m.tour : 0.42);
        m.tour -= by;
        m.at += by;
      } else if (m.goal !== null) {
        const left = shortest(m.at, m.goal, passos);
        m.at += Math.abs(left) < 0.3 || calm() ? left : Math.sign(left) * Math.min(1.6, Math.abs(left) * 0.09 + 0.05);
        if (wrap(m.at - m.goal, passos) === 0) m.goal = null;
      } else if (!m.held) {
        m.at += m.speed;
        m.speed *= calm() ? 0 : 0.93;
      }
      show(m.at);
      if (m.tour > 0 || m.goal !== null || m.held || Math.abs(m.speed) > 0.03) {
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
      s.current.tour = 0;
      setView(goal);
      run();
    },
    [run],
  );
  const nudge = useCallback(
    (by: number) => {
      const m = s.current;
      m.tour = 0;
      m.goal = wrap(Math.round((m.goal ?? m.at) + by), passos);
      setView(null);
      run();
    },
    [passos, run],
  );
  /** One full turn on its own, ending where it began. */
  const round = useCallback(() => {
    const m = s.current;
    m.goal = null;
    m.speed = 0;
    m.tour = passos;
    run();
  }, [passos, run]);
  const hold = {
    onPointerDown: (e: React.PointerEvent) => {
      if (e.button !== 0) return;
      e.currentTarget.setPointerCapture(e.pointerId);
      Object.assign(s.current, { held: true, x: e.clientX, speed: 0, goal: null, tour: 0 });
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
  return { canvas, loaded, view, to, nudge, round, hold };
}

function Choices({ category, chosen, onChoose }: { category: Category; chosen: string | undefined; onChoose: (option: string) => void }) {
  const waiting = category.opcoes.some((o) => !o.pronta);
  const coloured = category.opcoes.some((o) => o.cor);
  const current = category.opcoes.find((o) => o.id === chosen);
  return (
    <div className="choices">
      {coloured ? (
        <>
          <p className="choice-name">{current?.nome}</p>
          <ul className="swatches">
            {category.opcoes.map((o) => (
              <li key={o.id}>
                <button
                  type="button"
                  aria-label={o.pronta ? o.nome : `${o.nome}, em preparação`}
                  title={o.pronta ? o.nome : `${o.nome}, em preparação`}
                  aria-pressed={o.id === chosen}
                  disabled={!o.pronta}
                  style={{ backgroundColor: o.cor }}
                  onClick={() => onChoose(o.id)}
                />
              </li>
            ))}
          </ul>
        </>
      ) : (
        <ul className="options">
          {category.opcoes.map((o) => (
            <li key={o.id}>
              <button type="button" aria-pressed={o.id === chosen} disabled={!o.pronta} onClick={() => onChoose(o.id)}>
                {o.nome}
                {o.nota && <span>{o.nota}</span>}
              </button>
            </li>
          ))}
        </ul>
      )}
      {waiting && <p className="note">As outras estão em preparação.</p>}
    </div>
  );
}

export function Configurator({ car }: { car: ReadyCar }) {
  const { canvas, loaded, view, to, nudge, round, hold } = useSpin(car);
  const [still, setStill] = useState<string | null>(null);
  const [shown, setShown] = useState<string | null>(null); // the picture that has finished loading
  const [config, setConfig] = useState(() => standard(car.categorias));
  const [open, setOpen] = useState<string | null>(car.categorias[0]?.id ?? null);
  const viewer = useRef<HTMLDivElement>(null);
  const stills = [...car.detalhes, ...car.interior];
  const name = stills.find((p) => p.id === still)?.nome;

  const turnTo = (passo: number) => {
    setStill(null);
    to(passo);
  };
  const lookAt = (c: Category) => {
    if (c.imagem) setStill(c.imagem);
    else if (c.passo !== undefined) turnTo(c.passo);
  };
  const change = (c: Category) => {
    setOpen(c.id);
    lookAt(c);
    const head = document.getElementById(`cat-${c.id}`);
    head?.focus({ preventScroll: true });
    head?.scrollIntoView({ block: "center", behavior: calm() ? "auto" : "smooth" });
  };
  const fullScreen = () => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else void viewer.current?.requestFullscreen().catch(() => undefined);
  };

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
      <div className="bar">
        <div>
          <Link className="mark" href="/">
            Altiva
          </Link>
          <Link href="/carros">Mudar de carro</Link>
          <Link href={`/carros/${car.slug}`}>Sobre este carro</Link>
        </div>
        <a className="action" href="#resumo">
          Resumo
        </a>
      </div>

      <div className="studio">
        <div className="stage">
          <div className="viewer" ref={viewer}>
            <canvas ref={canvas} {...hold} role="img" aria-label={`${car.marca} ${car.nome}, por fora. Arrasta ou usa as setas para andar à volta.`} />
            {still && (
              // eslint-disable-next-line @next/next/no-img-element
              <img key={still} src={picture(car.slug, still)} alt={`${car.marca} ${car.nome}: ${name}`} data-shown={shown === still} onLoad={() => setShown(still)} />
            )}
            <div className="tools">
              {still ? (
                <button type="button" onClick={() => setStill(null)}>
                  Voltar ao exterior
                </button>
              ) : (
                <button type="button" disabled={loaded < 1} onClick={round}>
                  {loaded < 1 ? `A preparar a volta: ${Math.round(loaded * 100)}%` : "Dar a volta ao carro"}
                </button>
              )}
              <button type="button" onClick={fullScreen}>
                Ecrã inteiro
              </button>
              {!still && loaded === 1 && <span>Arrasta para andar à volta</span>}
            </div>
          </div>
          <ul className="gallery" aria-label="Vistas do carro">
            {car.vistas.map((v) => (
              <li key={v.passo}>
                <button type="button" aria-pressed={!still && view === v.passo} onClick={() => turnTo(v.passo)}>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img className="from-turn" src={step(car.slug, v.passo)} alt="" />
                  {v.nome}
                </button>
              </li>
            ))}
            {stills.map((p) => (
              <li key={p.id}>
                <button type="button" aria-pressed={p.id === still} onClick={() => setStill(p.id)}>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img src={picture(car.slug, p.id, true)} alt="" />
                  {p.nome}
                </button>
              </li>
            ))}
          </ul>
        </div>

        <div className="panel">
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
          <p className="note">Motor {car.motor}</p>
          <div className="categories">
            {car.categorias.map((c) => (
              <section key={c.id} data-open={open === c.id}>
                <h2>
                  <button
                    type="button"
                    id={`cat-${c.id}`}
                    aria-expanded={open === c.id}
                    onClick={() => {
                      if (open === c.id) setOpen(null);
                      else {
                        setOpen(c.id);
                        lookAt(c);
                      }
                    }}
                  >
                    {c.nome}
                  </button>
                </h2>
                {open === c.id && (
                  <Choices
                    category={c}
                    chosen={config[c.id]}
                    onChoose={(option) => {
                      setConfig((now) => choose(car.categorias, now, c.id, option));
                      lookAt(c);
                    }}
                  />
                )}
              </section>
            ))}
          </div>
        </div>
      </div>

      <section className="summary" id="resumo" aria-labelledby="resumo-titulo">
        <div>
          <h2 id="resumo-titulo">O teu {car.nome}</h2>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={card(car.slug)} alt={`${car.marca} ${car.nome}`} width={1440} height={900} loading="lazy" />
        </div>
        <ul>
          {summary(car.categorias, config).map(({ category, option }) => (
            <li key={category.id}>
              <p>{category.nome}</p>
              <p>
                {option.nome}
                {option.nota && <span>{option.nota}</span>}
              </p>
              <button type="button" onClick={() => change(category)} aria-label={`Alterar ${category.nome}`}>
                Alterar
              </button>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
