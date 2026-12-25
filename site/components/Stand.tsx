"use client";

import dynamic from "next/dynamic";
import Image from "next/image";
import { usePathname } from "next/navigation";
import { useCallback, useEffect, useState, useSyncExternalStore } from "react";
import { carBySlug, cars, neighbour, ORIGINAL, paints, type Car } from "@/lib/cars";
import { paintOf, useStand } from "@/lib/store";

const Scene = dynamic(() => import("@/scene/Scene"), { ssr: false });

let supported: boolean | null = null;
function has3d(): boolean {
  if (supported === null) {
    try {
      supported = !!document.createElement("canvas").getContext("webgl2");
    } catch {
      supported = false;
    }
  }
  return supported;
}
const never = () => () => undefined;

const go = (slug: string | null) => window.history.pushState(null, "", slug ? `/carro/${slug}` : "/");

function Opening() {
  const count = useStand((s) => Object.keys(s.ready).length);
  const open = count > 0;
  return (
    <div className="opening" data-open={open} aria-hidden={open}>
      <p>{open ? "" : "A acender a garagem"}</p>
    </div>
  );
}

function Panel({ car }: { car: Car }) {
  const { inside, lamps, paint, ready } = useStand();
  const { setInside, toggleLamps, setPaint } = useStand.getState();
  const current = paintOf(paint, car.slug);
  return (
    <section className="panel" data-inside={inside} aria-label={`${car.marca} ${car.nome}`}>
      <div className="about">
        <p className="version">{car.versao}</p>
        <h1>
          <span>{car.marca}</span> {car.nome}
        </h1>
        <p className="text">{car.texto}</p>
        <dl>
          {car.factos.map(([value, label]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
        <p className="engine">Motor {car.motor}</p>
      </div>
      <div className="controls">
        <fieldset>
          <legend>Pintura: {paints.find((p) => p.id === current)?.nome}</legend>
          {paints.map((p) => (
            <button
              key={p.id}
              type="button"
              className="swatch"
              aria-label={p.nome}
              title={p.nome}
              aria-pressed={p.id === current}
              style={{ background: p.id === ORIGINAL ? car.original : p.hex }}
              onClick={() => setPaint(car.slug, p.id)}
            />
          ))}
        </fieldset>
        <button type="button" aria-pressed={lamps} onClick={toggleLamps}>
          {lamps ? "Apagar luzes" : "Ligar luzes"}
        </button>
        <button type="button" aria-pressed={inside} disabled={!ready[car.slug]} onClick={() => setInside(!inside)}>
          {inside ? "Sair do carro" : "Entrar no carro"}
        </button>
      </div>
    </section>
  );
}

function Plain({ car }: { car: Car | undefined }) {
  return (
    <div className="plain">
      <p>Este navegador não mostra 3D. Aqui ficam as imagens dos carros.</p>
      <ul>
        {(car ? [car] : cars).map((c) => (
          <li key={c.slug}>
            <Image src={`/carros/${c.slug}.jpg`} alt={`${c.marca} ${c.nome}`} width={1600} height={900} />
          </li>
        ))}
      </ul>
    </div>
  );
}

export function Stand({ children }: { children: React.ReactNode }) {
  const path = usePathname();
  const car = carBySlug(path.startsWith("/carro/") ? path.slice(7) : null);
  const mounted = useSyncExternalStore(never, () => true, () => false);
  const hovered = useStand((s) => s.hovered);
  const { setHovered } = useStand.getState();
  const [walked, setWalked] = useState(false);
  const select = useCallback((slug: string) => {
    setWalked(true);
    go(slug);
  }, []);

  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      if (!car) return;
      if (e.key === "Escape") {
        if (useStand.getState().inside) useStand.getState().setInside(false);
        else go(null);
      }
      if (e.key === "ArrowRight") go(neighbour(car.slug, 1).slug);
      if (e.key === "ArrowLeft") go(neighbour(car.slug, -1).slug);
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [car]);
  useEffect(() => {
    document.title = car ? `${car.marca} ${car.nome} | Altiva` : "Altiva | Garagem 3D";
  }, [car]);

  return (
    <div className="stand" data-car={!!car}>
      <div className="stage">{mounted && (has3d() ? <Scene car={car} onSelect={select} /> : <Plain car={car} />)}</div>
      {mounted && has3d() && <Opening />}
      <header>
        <button type="button" className="mark" onClick={() => go(null)} aria-label="Altiva, voltar à garagem">
          Altiva
        </button>
        {car && (
          <button type="button" className="back" onClick={() => go(null)}>
            Voltar à garagem
          </button>
        )}
      </header>
      {car ? <Panel key={car.slug} car={car} /> : <p className="hint" data-gone={walked}>Escolhe um carro ou desliza para andar</p>}
      <nav aria-label="Carros">
        <ul>
          {cars.map((c) => (
            <li key={c.slug}>
              <button
                type="button"
                aria-current={c.slug === car?.slug ? "page" : undefined}
                data-hover={c.slug === hovered}
                onClick={() => select(c.slug)}
                onPointerEnter={() => setHovered(c.slug)}
                onPointerLeave={() => setHovered(null)}
              >
                <span>{c.marca}</span>
                {c.nome}
              </button>
            </li>
          ))}
        </ul>
        <p className="notice">Projeto de portfólio, sem ligação às marcas. Os modelos foram feitos por nós.</p>
      </nav>
      <main className="for-readers">{children}</main>
    </div>
  );
}
