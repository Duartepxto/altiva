"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { card, CARD_STEPS, isReady, pagePicture, step, type Car, type ReadyCar } from "@/lib/cars";
import { extra, money } from "@/lib/config";
import { nearestOf } from "@/lib/turn";
import { loadAll, useScroll } from "./useScroll";

/** One sentence in large type that fills in, word by word, as it goes up the page. */
export function Statement({ text }: { text: string }) {
  const box = useRef<HTMLElement>(null);
  useScroll(box, useCallback((p: number) => box.current?.style.setProperty("--p", p.toFixed(4)), []));
  const words = text.split(" ");
  return (
    <section className="statement" ref={box}>
      <p style={{ "--n": words.length } as React.CSSProperties}>
        {words.map((w, i) => (
          <span key={i} style={{ "--i": i } as React.CSSProperties}>
            {w}{" "}
          </span>
        ))}
      </p>
    </section>
  );
}

/** What stands out, one picture per screen: the page stays put and each picture opens over the one before. */
export function Scenes({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const count = car.destaques.length;
  const [at, setAt] = useState(0);
  useScroll(
    box,
    useCallback(
      (p: number) => {
        box.current?.style.setProperty("--p", (p * (count - 1)).toFixed(4));
        setAt(Math.round(p * (count - 1)));
      },
      [count],
    ),
  );
  const jump = (i: number) => {
    const el = box.current;
    if (el) window.scrollTo({ top: el.offsetTop + (i / (count - 1)) * (el.offsetHeight - window.innerHeight), behavior: "smooth" });
  };
  return (
    <section className="scenes" ref={box} aria-label="O que o distingue" style={{ height: `${count * 90 + 10}vh` }}>
      <div className="pin">
        {car.destaques.map((h, i) => (
          <figure key={h.imagem} style={{ "--i": i } as React.CSSProperties}>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={pagePicture(car.slug, h.imagem)} alt="" loading="lazy" />
          </figure>
        ))}
        <div className="scenes-text">
          {car.destaques.map((h, i) => (
            <div key={h.imagem} data-on={i === at} aria-hidden={i !== at}>
              <h2>{h.titulo}</h2>
              <p>{h.texto}</p>
            </div>
          ))}
        </div>
        <div className="marks" role="group" aria-label="Pormenores">
          {car.destaques.map((h, i) => (
            <button key={h.imagem} type="button" aria-label={h.titulo} aria-pressed={i === at} onClick={() => jump(i)} />
          ))}
        </div>
      </div>
    </section>
  );
}

/** The camera walks round the car as the page scrolls: the whole way when the car has a full turn, a stretch when not. */
export function Walk({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const images = useRef<(HTMLImageElement | undefined)[]>([]);
  const whole = isReady(car);
  const steps = whole ? car.volta.passos : CARD_STEPS;
  const now = useRef(0);
  const draw = useCallback(
    (p: number) => {
      now.current = p;
      const k = nearestOf(images.current, p * (steps - 1));
      const g = canvas.current?.getContext("2d", { alpha: false });
      const image = k === null ? undefined : images.current[k];
      box.current?.style.setProperty("--p", p.toFixed(4));
      if (!g || !image) return;
      if (g.canvas.width !== image.naturalWidth) {
        g.canvas.width = image.naturalWidth;
        g.canvas.height = image.naturalHeight;
      }
      g.drawImage(image, 0, 0);
    },
    [steps],
  );
  useScroll(box, draw);
  useEffect(() => {
    let stop = () => undefined as void;
    images.current = [];
    const near = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        near.disconnect();
        const first = whole ? car.volta.inicio : 0;
        const paint = whole ? (car.categorias.find((c) => c.id === "pintura")?.opcoes[0]?.id ?? "") : "";
        stop = loadAll(
          Array.from({ length: steps }, (_, i) => (whole ? step(car.slug, paint, (first + i) % steps) : card(car.slug, i))),
          (image, i) => {
            images.current[i] = image;
            draw(now.current);
          },
        );
      },
      { rootMargin: "100% 0px" },
    );
    if (box.current) near.observe(box.current);
    return () => {
      near.disconnect();
      stop();
    };
  }, [car, draw, steps, whole]);
  return (
    <section className="walk" data-dark={!whole} ref={box} style={{ height: whole ? "340vh" : "210vh" }} aria-label={`Volta ao ${car.nome}`}>
      <div className="pin">
        <canvas ref={canvas} role="img" aria-label={`${car.marca} ${car.nome} visto a andar à volta`} />
        <h2>{whole ? "Dá-lhe a volta" : "Vê-o de lado"}</h2>
        <i aria-hidden />
      </div>
    </section>
  );
}

/** Pictures of the rest of the car on one long strip that moves sideways as the page scrolls. */
export function Strip({ car }: { car: Car }) {
  const box = useRef<HTMLElement>(null);
  const track = useRef<HTMLUListElement>(null);
  useScroll(
    box,
    useCallback((p: number) => {
      const t = track.current;
      if (t) t.style.transform = `translate3d(${-p * (t.scrollWidth - window.innerWidth)}px, 0, 0)`;
    }, []),
  );
  return (
    <section className="strip" ref={box} aria-labelledby="perto">
      <div className="pin">
        <h2 id="perto">Chega-te mais perto</h2>
        <ul ref={track}>
          {car.galeria.map((p) => (
            <li key={p.id}>
              <figure>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={pagePicture(car.slug, p.id)} alt="" loading="lazy" />
                <figcaption>{p.nome}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
      </div>
    </section>
  );
}

/** The car in the paint of the visitor, with its price, one click from the configurator. */
export function Paints({ car }: { car: ReadyCar }) {
  const paints = car.categorias.find((c) => c.id === "pintura")?.opcoes.filter((o) => o.pronta && o.cor) ?? [];
  const [at, setAt] = useState(0);
  const paint = paints[at];
  if (!paint) return null;
  return (
    <section className="paint" aria-labelledby="cor">
      {paints.map((o, i) => (
        // eslint-disable-next-line @next/next/no-img-element
        <img key={o.id} data-on={i === at} src={step(car.slug, o.id, car.volta.inicio)} alt={i === at ? `${car.nome} em ${o.nome.toLowerCase()}` : ""} loading="lazy" />
      ))}
      <div>
        <h2 id="cor">De que cor o queres?</h2>
        <ul>
          {paints.map((o, i) => (
            <li key={o.id}>
              <button type="button" aria-pressed={i === at} aria-label={o.nome} title={o.nome} onClick={() => setAt(i)}>
                <i style={{ backgroundColor: o.cor }} />
              </button>
            </li>
          ))}
        </ul>
        <p>
          {paint.nome} <small>{extra(paint.preco)}</small>
        </p>
        <p className="price">
          {money(car.precoBase + paint.preco)} <small>Preço fictício</small>
        </p>
        <Link className="button white" href={`/configurar/${car.slug}?cor=${paint.id}`}>
          Continuar com esta cor
        </Link>
      </div>
    </section>
  );
}
