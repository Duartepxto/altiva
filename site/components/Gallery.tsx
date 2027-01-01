"use client";

import { useEffect, useRef, useState } from "react";
import { photo, type Car } from "@/lib/cars";
import { Icon } from "./Icon";
import { narrow } from "./useTurn";

/** The photographs of the car: one that fills the page, all the others small below it, and any of them on the whole screen. */
export function Gallery({ car }: { car: Car }) {
  const [at, setAt] = useState(0);
  const [big, setBig] = useState(false);
  const [near, setNear] = useState(false);
  const all = useRef<HTMLDialogElement>(null);
  const finger = useRef<number | null>(null);
  const strip = useRef<HTMLUListElement>(null);
  const { fotos } = car;
  const now = fotos[at]!;
  // On a phone all of them are in sight: the whole car and the cabin as wide as the screen, and two details side by side after each
  const wide = fotos.map((f, i) => i < 2 || f.nome === "Posto de condução");
  const order = fotos.map((_, i) => {
    const before = wide.slice(0, i).filter((w) => w === wide[i]).length;
    return wide[i] ? before * 3 : Math.floor(before / 2) * 3 + 1 + (before % 2);
  });
  const go = (by: number): void => {
    setAt((i) => (i + by + fotos.length) % fotos.length);
    setNear(false);
  };

  // The next ones are ready before they are asked for
  useEffect(() => {
    if (at === 0 && !big) return;
    for (const by of [1, -1]) new Image().src = photo(car.slug, fotos[(at + by + fotos.length) % fotos.length]!.imagem);
  }, [at, big, car.slug, fotos]);

  const key = (e: React.KeyboardEvent): void => {
    const by = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (!by) return;
    e.preventDefault();
    go(by);
  };
  const open = (): void => {
    setBig(true);
    all.current?.showModal();
  };
  const follow = (e: React.PointerEvent<HTMLElement>): void => {
    const box = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--x", `${((e.clientX - box.left) / box.width) * 100}%`);
    e.currentTarget.style.setProperty("--y", `${((e.clientY - box.top) / box.height) * 100}%`);
  };
  /** On a phone the photographs are passed with a finger. */
  const swipe = {
    onTouchStart: (e: React.TouchEvent) => void (finger.current = e.touches.length === 1 ? e.touches[0]!.clientX : null),
    onTouchEnd: (e: React.TouchEvent) => {
      const by = finger.current === null ? 0 : e.changedTouches[0]!.clientX - finger.current;
      finger.current = null;
      if (Math.abs(by) > 45 && !near) go(by < 0 ? 1 : -1);
    },
  };
  const arrows = (
    <>
      <button type="button" className="go before" aria-label="Fotografia anterior" onClick={() => go(-1)}>
        <Icon name="left" />
      </button>
      <button type="button" className="go next" aria-label="Fotografia seguinte" onClick={() => go(1)}>
        <Icon name="right" />
      </button>
    </>
  );

  return (
    <section className="gallery" id="fotografias" aria-label={`Fotografias do ${car.nome}`} onKeyDown={key}>
      <div className="shown" {...swipe}>
        <button type="button" aria-label={`${now.nome}: ver em ecrã inteiro`} onClick={open}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img key={now.imagem} src={photo(car.slug, now.imagem)} alt={`${car.marca} ${car.nome}: ${now.nome.toLowerCase()}`} loading="lazy" />
        </button>
        {arrows}
        <div className="says" key={now.imagem} aria-live="polite">
          <h2>{now.titulo ?? now.nome}</h2>
          {now.texto && <p>{now.texto}</p>}
        </div>
      </div>
      <ul ref={strip}>
        {fotos.map((f, i) => (
          <li key={f.imagem} data-wide={wide[i]} style={{ "--order": order[i] } as React.CSSProperties}>
            <button type="button" aria-label={f.nome} aria-current={i === at} onClick={() => {
                setAt(i);
                if (narrow()) open();
              }}>
              <picture>
                <source media="(max-width: 959px)" srcSet={photo(car.slug, f.imagem, "m")} />
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={photo(car.slug, f.imagem, "p")} alt="" loading="lazy" />
              </picture>
              <span>{f.nome}</span>
            </button>
          </li>
        ))}
      </ul>
      <dialog
        ref={all}
        className="whole"
        aria-label={`Fotografias do ${car.nome} em ecrã inteiro`}
        {...swipe}
        onClose={() => {
          setBig(false);
          setNear(false);
        }}
      >
        {big && (
          <>
            <button type="button" className="look" data-near={near} aria-label={near ? "Ver a fotografia inteira" : "Aproximar"} onPointerMove={follow} onClick={(e) => { follow(e as unknown as React.PointerEvent<HTMLElement>); setNear(!near); }}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={photo(car.slug, now.imagem)} alt={now.nome} />
            </button>
            {arrows}
            <p>
              {now.nome} <span>{at + 1} de {fotos.length}</span>
              {now.texto && <small>{now.texto}</small>}
            </p>
            <button type="button" className="go close" aria-label="Fechar" onClick={() => all.current?.close()}>
              <Icon name="close" />
            </button>
          </>
        )}
      </dialog>
    </section>
  );
}
