"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { emblem, swatch, type Category, type Option, type ReadyCar } from "@/lib/cars";
import { choose, extra, money, restore, standard, summary, total } from "@/lib/config";
import { layers, type Boxes, type Layer } from "@/lib/layers";
import { shortest, wrap } from "@/lib/turn";
import { Icon } from "./Icon";
import { calm, draw, picture, useTurn } from "./useTurn";

const TURN_WIDTH = 0.85; // how much of the window one full turn takes
const PAINT = "pintura";
const PLACES = ["Por fora", "Pormenores", "Por dentro"] as const;

/** Turning by hand: drag with some weight, arrow keys, and gliding to a place. */
function useSpin(car: ReadyCar, all: (step: number) => Layer[]) {
  const { passos, inicio } = car.volta;
  const pace = passos / 144; // the speeds below were set for 144 steps
  const { canvas, loaded, show } = useTurn(all, passos, inicio);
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

/** A small plan of the car with the camera on the ring around it. Pressing the ring sends the camera there; pressing the car goes back to the start. */
function Dial({ car, dial, at, to, home }: { car: ReadyCar; dial: React.RefObject<HTMLDivElement | null>; at: number; to: (step: number) => void; home: () => void }) {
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
    <div className="dial" ref={dial}>
      <div role="slider" tabIndex={0} aria-label="Posição da câmara" aria-valuemin={0} aria-valuemax={passos - 1} aria-valuenow={at} aria-valuetext={near.nome} onPointerDown={press} onPointerMove={press}>
        <svg viewBox="0 0 100 100" aria-hidden>
          <circle cx="50" cy="50" r="41" />
        </svg>
        <i />
      </div>
      <button type="button" aria-label="Voltar à vista inicial" title="Voltar à vista inicial" onClick={home}>
        <svg viewBox="20 30 60 40" aria-hidden>
          <path d="M27 40q12-3 24-2t18 2q6 3 6 10t-6 10q-6 1-18 2t-24-2q-3-10 0-20z" />
          <path d="M57 43q5 7 0 14M36 43q-3 7 0 14" />
        </svg>
      </button>
    </div>
  );
}

const MOST = 1.8; // the pictures are 1920 wide: any closer and they look soft

/** Looking closer: the wheel goes towards the pointer, the buttons towards the middle. */
function useZoom(box: React.RefObject<HTMLDivElement | null>) {
  const [zoom, setZoom] = useState({ k: 1, x: 0, y: 0 });
  const hold = useCallback(
    (z: { k: number; x: number; y: number }) => {
      const r = box.current?.getBoundingClientRect();
      const [w, h] = r ? [((z.k - 1) * r.width) / 2, ((z.k - 1) * r.height) / 2] : [0, 0];
      return { k: z.k, x: Math.min(w, Math.max(-w, z.x)), y: Math.min(h, Math.max(-h, z.y)) };
    },
    [box],
  );
  const by = useCallback(
    (factor: number, px = 0, py = 0) =>
      setZoom((z) => {
        const k = Math.min(MOST, Math.max(1, z.k * factor));
        return hold({ k, x: px - ((px - z.x) * k) / z.k, y: py - ((py - z.y) * k) / z.k });
      }),
    [hold],
  );
  const pan = useCallback((dx: number, dy: number) => setZoom((z) => hold({ k: z.k, x: z.x + dx, y: z.y + dy })), [hold]);
  const reset = useCallback(() => setZoom({ k: 1, x: 0, y: 0 }), []);
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const wheel = (e: WheelEvent) => {
      if (e.ctrlKey) return; // the browser's own zoom
      e.preventDefault();
      const r = el.getBoundingClientRect();
      by(Math.exp(-Math.max(-120, Math.min(120, e.deltaY)) * 0.0016), e.clientX - r.left - r.width / 2, e.clientY - r.top - r.height / 2);
    };
    el.addEventListener("wheel", wheel, { passive: false });
    return () => el.removeEventListener("wheel", wheel);
  }, [box, by]);
  return { zoom, by, pan, reset };
}

/** One picture of the car as chosen. Until all its parts are here it keeps showing what it had. */
function Shot({ parts, ...rest }: { parts: Layer[] } & React.CanvasHTMLAttributes<HTMLCanvasElement>) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [ready, setReady] = useState(false);
  const key = JSON.stringify(parts);
  useEffect(() => {
    let gone = false;
    const now = JSON.parse(key) as Layer[];
    Promise.all(now.map((l) => picture(l.src))).then(
      (images) => {
        if (gone) return;
        draw(canvas.current, now.map((l, i) => ({ ...l, image: images[i]! })));
        setReady(true);
      },
      () => undefined,
    );
    return () => void (gone = true);
  }, [key]);
  return <canvas ref={canvas} data-ready={ready} {...rest} />;
}

/** One option: its colour or its picture, its name and its price. */
function Choice({ car, category, option, on, pick }: { car: ReadyCar; category: Category; option: Option; on: boolean; pick: () => void }) {
  return (
    <li>
      <button type="button" aria-pressed={on} title={option.nota} onClick={pick}>
        {option.cor ? (
          <i style={{ backgroundColor: option.cor }} />
        ) : (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={swatch(car.slug, category.id, option.id)} alt="" />
        )}
        <span>
          {option.nome}
          <small>{extra(option.preco)}</small>
        </span>
      </button>
    </li>
  );
}

export function Configurator({ car, boxes, start }: { car: ReadyCar; boxes: Boxes; start?: string }) {
  const [config, setConfig] = useState(() => (start ? choose(car.categorias, standard(car.categorias), PAINT, start) : standard(car.categorias)));
  const { canvas, loaded, at, dial, to, nudge, round, hold } = useSpin(car, useCallback((i: number) => layers(car, boxes, config, i), [boxes, car, config]));
  const [still, setStill] = useState<string | null>(null);
  const [open, setOpen] = useState(0);
  const [note, setNote] = useState("");
  const stage = useRef<HTMLDivElement>(null);
  const sheet = useRef<HTMLDialogElement>(null);
  const { zoom, by, pan, reset } = useZoom(stage);
  const saved = `altiva:${car.slug}`;
  const inside = (id: string) => car.interior.some((p) => p.id === id);
  const place = still === null ? 0 : inside(still) ? 2 : 1;
  const seen = [...car.detalhes, ...car.interior].find((p) => p.id === still);
  const stills = [[], car.detalhes, car.interior][place] ?? [];
  const chosen = summary(car.categorias, config);
  const sum = total(car.precoBase, car.categorias, config);
  const choices = car.categorias.filter((c) => c.opcoes.length > 1); // the rest is standard equipment, listed in the summary
  const zones = [...new Set(choices.map((c) => c.zona))];
  const zone = zones[open] ?? "";
  const next = zones[open + 1];
  const shown = choices.filter((c) => c.zona === zone);
  const close = shown[0]?.imagem; // what this part of the car looks like from close by
  const other = still === null ? close : at; // the small window: from far while looking closely, and the other way round

  const lookAt = (id: string | null) => {
    if (id !== still) reset();
    setStill(id);
  };
  /** Opens a part of the car and shows it from close by. Paint is seen from everywhere, but not from inside. */
  const go = (i: number) => {
    setOpen(i);
    const near = choices.find((c) => c.zona === zones[i])?.imagem;
    if (near) lookAt(near);
    else if (place === 2) lookAt(null);
  };
  /** Changes one thing. The view only moves when the change could not be seen from it. */
  const pick = (c: Category, option: string) => {
    setConfig((now) => choose(car.categorias, now, c.id, option));
    if (c.imagem && (inside(c.imagem) ? place !== 2 : still !== null && still !== c.imagem)) lookAt(c.imagem);
  };
  const home = () => {
    reset();
    to(car.volta.inicio);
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
      if (!text) return setNote("Não há nenhuma configuração guardada.");
      setConfig(restore(car.categorias, JSON.parse(text)));
      setNote("Configuração guardada aberta.");
    } catch {
      setNote("Não foi possível abrir a configuração guardada.");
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
      if (e.key === "Escape") {
        setStill(null);
        reset();
      }
      if (e.key === "+") by(1.3);
      if (e.key === "-") by(1 / 1.3);
      if (still) return;
      if (e.key === "ArrowLeft") nudge(3);
      if (e.key === "ArrowRight") nudge(-3);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [by, nudge, reset, still]);

  return (
    <main className="conf">
      <div className="stage" ref={stage}>
        <div className="lens" style={{ transform: `translate(${zoom.x}px, ${zoom.y}px) scale(${zoom.k})` }}>
          <canvas ref={canvas} {...hold} role="img" aria-label={`${car.marca} ${car.nome}, por fora. Arrasta ou usa as setas para andar à volta.`} />
          {still && (
            <Shot
              key={still}
              parts={layers(car, boxes, config, still)}
              role="img"
              aria-label={`${car.marca} ${car.nome}: ${seen?.nome ?? ""}`}
              style={{ objectPosition: `50% ${seen?.foco ?? 56}%` }}
              data-near={zoom.k > 1}
              onPointerDown={(e) => e.currentTarget.setPointerCapture(e.pointerId)}
              onPointerMove={(e) => e.buttons & 1 && pan(e.movementX, e.movementY)}
            />
          )}
        </div>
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
        {!still && <Dial car={car} dial={dial} at={at} to={to} home={home} />}
        {other !== undefined && (
          <button type="button" className="inset" data-far={still !== null} onClick={() => lookAt(still === null ? (close ?? null) : null)}>
            <Shot key={typeof other} parts={layers(car, boxes, config, other)} aria-hidden />
            {still === null ? "Ver de perto" : "Ver de longe"}
          </button>
        )}
        <div className="tools">
          {!still && (
            <button type="button" disabled={loaded < 1} onClick={round}>
              <Icon name="orbit" />
              {loaded < 1 ? `A preparar a volta, ${Math.round(loaded * 100)}%` : "Dar a volta"}
            </button>
          )}
          <button type="button" aria-label="Afastar" title="Afastar" disabled={zoom.k <= 1} onClick={() => by(1 / 1.4)}>
            <Icon name="minus" />
          </button>
          <button type="button" aria-label="Aproximar" title="Aproximar" disabled={zoom.k >= MOST} onClick={() => by(1.4)}>
            <Icon name="plus" />
          </button>
          <button type="button" aria-label="Ecrã inteiro" title="Ecrã inteiro" onClick={fullScreen}>
            <Icon name="full" />
          </button>
        </div>
      </div>

      <div className="dock">
        <div className="who">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={emblem(car.marca)} alt={car.marca} />
          <h1>{car.nome}</h1>
          <Link className="link" href="/configurar">
            Trocar de carro
          </Link>
        </div>
        <div className="choose">
          <div className="steps" role="group" aria-label="Partes do carro">
            {zones.map((z, i) => (
              <button key={z} type="button" aria-pressed={i === open} onClick={() => go(i)}>
                {z}
              </button>
            ))}
          </div>
          <div className="tray" key={zone}>
            {shown.map((c) => (
              <div key={c.id} role="group" aria-label={c.nome}>
                {shown.length > 1 && <h2>{c.nome}</h2>}
                <ul>
                  {c.opcoes.map((o) => (
                    <Choice key={o.id} car={car} category={c} option={o} on={o.id === config[c.id]} pick={() => pick(c, o.id)} />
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
              <button type="button" className="button dark" aria-label={`Seguinte: ${next}`} onClick={() => go(open + 1)}>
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
          <h2 id="resumo">Resumo do {car.nome}</h2>
          <Shot parts={layers(car, boxes, config, car.volta.inicio)} role="img" aria-label={`${car.marca} ${car.nome}, como o escolheste`} />
          <ul>
            {chosen.map(({ category: c, option }) => (
              <li key={c.id}>
                <p>
                  <small>{c.nome}</small>
                  {option.nome}
                </p>
                <p>{c.opcoes.length > 1 && extra(option.preco)}</p>
                {c.opcoes.length > 1 ? (
                  <button type="button" className="link" aria-label={`Alterar ${c.nome}`} onClick={() => { sheet.current?.close(); go(zones.indexOf(c.zona)); }}>
                    Alterar
                  </button>
                ) : (
                  <span>De série</span>
                )}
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
              Abrir configuração
            </button>
          </div>
          <output>{note}</output>
          </div>
        </div>
      </dialog>
    </main>
  );
}
