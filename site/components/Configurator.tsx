"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { cabin, detail, step, type ReadyCar } from "@/lib/cars";
import { choose, money, restore, standard, summary, total } from "@/lib/config";
import { shortest, wrap } from "@/lib/turn";
import { Icon } from "./Icon";
import { calm, useTurn } from "./useTurn";

const TURN_WIDTH = 0.85; // how much of the window one full turn takes
const PAINT = "pintura";
const PLACES = ["Por fora", "Pormenores", "Por dentro"] as const;

/** Turning by hand: drag with some weight, arrow keys, and gliding to a place. */
function useSpin(car: ReadyCar, paint: string) {
  const { passos, inicio } = car.volta;
  const pace = passos / 144; // the speeds below were set for 144 steps
  const { canvas, loaded, show } = useTurn(car.slug, paint, passos, inicio);
  const [at, setAt] = useState(inicio); // where it last stopped
  const dial = useRef<HTMLDivElement>(null);
  const s = useRef({ at: inicio, speed: 0, goal: null as number | null, held: false, x: 0, frame: 0, tour: 0 });

  const run = useCallback(() => {
    const m = s.current;
    if (m.frame) return;
    const tick = () => {
      if (m.tour > 0) {
        const by = Math.min(m.tour, calm() ? m.tour : 0.42 * pace);
        m.tour -= by;
        m.at += by;
      } else if (m.goal !== null) {
        const left = shortest(m.at, m.goal, passos);
        m.at += Math.abs(left) < 0.3 * pace || calm() ? left : Math.sign(left) * Math.min(1.6 * pace, Math.abs(left) * 0.09 + 0.05 * pace);
        if (wrap(m.at - m.goal, passos) === 0) m.goal = null;
      } else if (!m.held) {
        m.at += m.speed;
        m.speed *= calm() ? 0 : 0.93;
      }
      show(m.at);
      dial.current?.style.setProperty("--turn", `${(-360 * m.at) / passos}deg`);
      if (m.tour > 0 || m.goal !== null || m.held || Math.abs(m.speed) > 0.03 * pace) {
        m.frame = requestAnimationFrame(tick);
      } else {
        m.frame = 0;
        m.speed = 0;
        setAt(wrap(Math.round(m.at), passos));
      }
    };
    m.frame = requestAnimationFrame(tick);
  }, [pace, passos, show]);

  useEffect(() => {
    const m = s.current;
    run();
    return () => {
      cancelAnimationFrame(m.frame);
      m.frame = 0;
    };
  }, [run]);

  const to = useCallback(
    (goal: number) => {
      s.current.goal = goal;
      s.current.speed = 0;
      s.current.tour = 0;
      run();
    },
    [run],
  );
  const nudge = useCallback(
    (by: number) => {
      const m = s.current;
      m.tour = 0;
      m.goal = wrap(Math.round((m.goal ?? m.at) + by), passos);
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
    },
    onPointerUp: () => void (s.current.held = false),
    onPointerCancel: () => void (s.current.held = false),
  };
  return { canvas, loaded, at, dial, to, nudge, round, hold };
}

const extra = (cents: number): string => (cents ? `+ ${money(cents)}` : "De série");

/** A small plan of the car with the camera on the ring around it. Pressing the ring sends the camera there. */
function Dial({ car, dial, at, to }: { car: ReadyCar; dial: React.RefObject<HTMLDivElement | null>; at: number; to: (step: number) => void }) {
  const { passos } = car.volta;
  const near = car.vistas.reduce((a, b) => (Math.abs(shortest(at, b.passo, passos)) < Math.abs(shortest(at, a.passo, passos)) ? b : a));
  const press = (e: React.PointerEvent) => {
    if (e.type === "pointermove" && !(e.buttons & 1)) return;
    e.currentTarget.setPointerCapture(e.pointerId);
    const r = e.currentTarget.getBoundingClientRect();
    // Step 0 is at the bottom, and the steps grow towards the right, where the nose is.
    const angle = Math.atan2(e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2);
    to(wrap(Math.round((angle / (2 * Math.PI)) * passos), passos));
  };
  return (
    <div className="dial" ref={dial} role="slider" tabIndex={0} aria-label="Posição da câmara" aria-valuemin={0} aria-valuemax={passos - 1} aria-valuenow={at} aria-valuetext={near.nome} onPointerDown={press} onPointerMove={press}>
      <svg viewBox="0 0 100 100" aria-hidden>
        <circle cx="50" cy="50" r="41" />
        <path d="M27 40q12-3 24-2t18 2q6 3 6 10t-6 10q-6 1-18 2t-24-2q-3-10 0-20z" />
        <path d="M57 43q5 7 0 14M36 43q-3 7 0 14" />
      </svg>
      <i />
    </div>
  );
}

export function Configurator({ car, start }: { car: ReadyCar; start?: string }) {
  const [config, setConfig] = useState(() => (start ? choose(car.categorias, standard(car.categorias), PAINT, start) : standard(car.categorias)));
  const paint = config[PAINT] ?? "";
  const original = standard(car.categorias)[PAINT] ?? "";
  const { canvas, loaded, at, dial, to, nudge, round, hold } = useSpin(car, paint);
  const [still, setStill] = useState<string | null>(null);
  const [split, setSplit] = useState<number | null>(null); // before and after: how much of the original paint shows
  const [open, setOpen] = useState(0);
  const [note, setNote] = useState("");
  const stage = useRef<HTMLDivElement>(null);
  const sheet = useRef<HTMLDialogElement>(null);
  const saved = `altiva:${car.slug}`;
  const inside = (id: string) => car.interior.some((p) => p.id === id);
  const picture = (id: string, small = false) => (inside(id) ? cabin(car.slug, id, small) : detail(car.slug, paint, id, small));
  const place = still === null ? 0 : inside(still) ? 2 : 1;
  const stills = [[], car.detalhes, car.interior][place] ?? [];
  const chosen = summary(car.categorias, config);
  const sum = total(car.precoBase, car.categorias, config);
  const category = car.categorias[open]!;
  const next = car.categorias[open + 1];
  const options = category.opcoes.filter((o) => o.pronta);
  const groups = [...new Set(options.map((o) => o.grupo))];

  const lookAt = (id: string | null) => {
    if (id) setSplit(null);
    setStill(id);
  };
  const go = (i: number) => {
    const c = car.categorias[i];
    if (!c) return;
    setOpen(i);
    lookAt(c.imagem ?? null);
    if (c.passo !== undefined) to(c.passo);
  };
  const save = () => {
    try {
      localStorage.setItem(saved, JSON.stringify(config));
      setNote("Guardado neste computador.");
    } catch {
      setNote("O navegador não deixou guardar.");
    }
  };
  const load = () => {
    try {
      const text = localStorage.getItem(saved);
      if (!text) return setNote("Ainda não guardaste nenhum carro.");
      setConfig(restore(car.categorias, JSON.parse(text)));
      setNote("Aqui está o carro que guardaste.");
    } catch {
      setNote("Não foi possível abrir o carro guardado.");
    }
  };
  const summarise = () => {
    setNote("");
    sheet.current?.showModal();
  };
  const fullScreen = () => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else void stage.current?.requestFullscreen().catch(() => undefined);
  };

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.target instanceof HTMLInputElement || sheet.current?.open) return;
      if (e.key === "Escape") setStill(null);
      if (still) return;
      if (e.key === "ArrowLeft") nudge(3);
      if (e.key === "ArrowRight") nudge(-3);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [nudge, still]);

  return (
    <main className="conf">
      <div className="stage" ref={stage}>
        <canvas ref={canvas} {...hold} role="img" aria-label={`${car.marca} ${car.nome}, por fora. Arrasta ou usa as setas para andar à volta.`} />
        {split !== null && !still && paint !== original && (
          <>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img className="before" src={step(car.slug, original, at)} alt="" style={{ clipPath: `inset(0 ${100 - split}% 0 0)` }} />
            <input type="range" min={0} max={100} value={split} aria-label="Quanto se vê da cor original" style={{ "--at": `${split}%` } as React.CSSProperties} onChange={(e) => setSplit(Number(e.target.value))} />
          </>
        )}
        {/* eslint-disable-next-line @next/next/no-img-element */}
        {still && <img key={`${still}${paint}`} src={picture(still)} alt={`${car.marca} ${car.nome}: ${[...car.detalhes, ...car.interior].find((p) => p.id === still)?.nome ?? ""}`} />}
        <div className="places">
          <div className="switch dark" role="group" aria-label="O que se vê">
            {PLACES.map((name, i) => (
              <button key={name} type="button" aria-pressed={i === place} onClick={() => i !== place && lookAt([null, car.detalhes[0]?.id ?? null, car.interior[0]?.id ?? null][i] ?? null)}>
                {name}
              </button>
            ))}
          </div>
          {stills.length > 0 && (
            <div className="spots" role="group" aria-label={PLACES[place]}>
              {stills.map((p) => (
                <button key={p.id} type="button" aria-pressed={p.id === still} onClick={() => lookAt(p.id)}>
                  {p.nome}
                </button>
              ))}
            </div>
          )}
        </div>
        {!still && split === null && <Dial car={car} dial={dial} at={at} to={to} />}
        <div className="tools">
          {!still && (
            <>
              {paint !== original && (
                <button type="button" aria-pressed={split !== null} onClick={() => setSplit(split === null ? 50 : null)}>
                  <Icon name="compare" />
                  Comparar com a original
                </button>
              )}
              <button type="button" disabled={loaded < 1} onClick={() => { setSplit(null); round(); }}>
                <Icon name="orbit" />
                {loaded < 1 ? `A preparar a volta, ${Math.round(loaded * 100)}%` : "Dar a volta"}
              </button>
            </>
          )}
          <button type="button" aria-label="Ecrã inteiro" title="Ecrã inteiro" onClick={fullScreen}>
            <Icon name="full" />
          </button>
        </div>
      </div>

      <div className="dock">
        <div className="who">
          <h1>{car.nome}</h1>
          <p>{car.marca}</p>
          <Link className="link" href="/carros">
            Trocar de carro
          </Link>
        </div>
        <div className="choose">
          <div className="steps" role="group" aria-label="Categorias">
            {car.categorias.map((c, i) => (
              <button key={c.id} type="button" aria-pressed={i === open} onClick={() => go(i)}>
                {c.nome}
              </button>
            ))}
          </div>
          <div className="tray" key={category.id}>
            {groups.map((g) => (
              <div key={g ?? ""} role="group" aria-label={g ?? category.nome}>
                {options.every((o) => o.cor) && <h2>{g}</h2>}
                <ul>
                  {options.filter((o) => o.grupo === g).map((o) => (
                    <li key={o.id}>
                      <button type="button" className={o.cor ? "paint" : "option"} aria-pressed={o.id === config[category.id]} onClick={() => { setConfig((now) => choose(car.categorias, now, category.id, o.id)); lookAt(category.imagem ?? null); }}>
                        {o.cor && <i style={{ backgroundColor: o.cor }} />}
                        {/* eslint-disable-next-line @next/next/no-img-element */}
                        {o.imagem && <img src={picture(o.imagem, true)} alt="" />}
                        <span>
                          {o.nome}
                          <small>{[o.nota ?? (o.cor ? undefined : o.grupo), extra(o.preco)].filter(Boolean).join(" · ")}</small>
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>
        <div className="sum">
          <p>
            {money(sum)}
            <small>Preço fictício</small>
          </p>
          <div>
            <button type="button" className="button" onClick={summarise}>
              Resumo
            </button>
            {next && (
              <button type="button" className="button dark" aria-label={`Seguinte: ${next.nome}`} onClick={() => go(open + 1)}>
                Seguinte
                <Icon name="arrow" />
              </button>
            )}
          </div>
        </div>
      </div>

      <dialog ref={sheet} className="sheet" aria-labelledby="resumo" onClick={(e) => e.target === e.currentTarget && sheet.current?.close()}>
        <div>
          <button type="button" className="round" aria-label="Fechar" onClick={() => sheet.current?.close()}>
            <Icon name="close" />
          </button>
          <h2 id="resumo">O teu {car.nome}</h2>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={step(car.slug, paint, car.volta.inicio)} alt={`${car.marca} ${car.nome}, ${chosen.find((c) => c.category.id === PAINT)?.option.nome.toLowerCase() ?? ""}`} />
          <ul>
            {chosen.map(({ category: c, option }) => (
              <li key={c.id}>
                <p>
                  <small>{c.nome}</small>
                  {option.nome}
                </p>
                <p>{extra(option.preco)}</p>
                <button type="button" className="link" aria-label={`Alterar ${c.nome}`} onClick={() => { sheet.current?.close(); go(car.categorias.indexOf(c)); }}>
                  Alterar
                </button>
              </li>
            ))}
          </ul>
          <div className="foot">
          <dl>
            <div>
              <dt>Preço base</dt>
              <dd>{money(car.precoBase)}</dd>
            </div>
            <div>
              <dt>Escolhas</dt>
              <dd>{money(sum - car.precoBase)}</dd>
            </div>
            <div>
              <dt>Total</dt>
              <dd>{money(sum)}</dd>
            </div>
          </dl>
          <p className="fine">Os preços são fictícios. Este é um projeto de portfólio e o carro não está à venda.</p>
          <div className="row">
            <button type="button" className="button dark" onClick={save}>
              Guardar
            </button>
            <button type="button" className="button" onClick={load}>
              Abrir o que guardei
            </button>
          </div>
          <output>{note}</output>
          </div>
        </div>
      </dialog>
    </main>
  );
}
