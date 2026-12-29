"use client";

import Link from "next/link";
import { useState } from "react";
import { cars, cutout, emblem, isReady, type Car } from "@/lib/cars";
import { count, FILTERS, matching, toggle, values, type Chosen } from "@/lib/filters";
import { Icon } from "./Icon";

/** Values that are shown with a symbol. */
const MARKS: Record<string, ["road" | "flag" | "rwd" | "fwd", string]> = { Estrada: ["road", "Estrada"], Corrida: ["flag", "Corrida"], Traseira: ["rwd", "RWD"], Dianteira: ["fwd", "FWD"] };

const Facts = ({ car }: { car: Car }) => (
  <dl className="facts">
    {car.factos.map(([value, label]) => (
      <div key={label}>
        <dt>{label}</dt>
        <dd>{value}</dd>
      </div>
    ))}
  </dl>
);

/** One car, lying down: picture on its own colour, then the text, then what to do. */
function Row({ car }: { car: Car }) {
  return (
    <li className="wide" style={{ "--tint": car.tom } as React.CSSProperties}>
      <Link href={`/carros/${car.slug}`} tabIndex={-1} aria-hidden>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={cutout(car.slug, "lado")} alt="" loading="lazy" />
      </Link>
      <div>
        <div className="wide-name">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={emblem(car.marca)} alt={car.marca} />
          <div>
            <h2>{car.nome}</h2>
            <p>{car.versao}</p>
          </div>
        </div>
        <Facts car={car} />
      </div>
      <div className="wide-actions">
        <Link className="button dark" href={`/carros/${car.slug}`} aria-label={`Ver o ${car.nome}`}>
          Ver o carro
        </Link>
        {isReady(car) && (
          <Link className="button" href={`/configurar/${car.slug}`} aria-label={`Configurar o ${car.nome}`}>
            Configurar
          </Link>
        )}
      </div>
    </li>
  );
}

/** Every car in wide rows, with all the filters in sight above. */
export function CarList({ start }: { start: Chosen }) {
  const [chosen, setChosen] = useState<Chosen>(start);
  const shown = matching(cars, chosen);
  const filtered = FILTERS.some(({ id }) => chosen[id]?.length);
  return (
    <main className="list">
      <div className="list-top">
        <h1>Os carros</h1>
        <p role="status">{shown.length === 1 ? "1 carro" : `${shown.length} carros`}</p>
        {filtered && (
          <button type="button" className="link" onClick={() => setChosen({})}>
            Limpar filtros
          </button>
        )}
      </div>
      <div className="filters">
        {FILTERS.map(({ id, nome }) => (
          <fieldset key={id}>
            <legend>{nome}</legend>
            {values(cars, id).map((v) => {
              const on = chosen[id]?.includes(v) ?? false;
              return (
                <button key={v} type="button" className={id === "marca" ? "logo-chip" : MARKS[v] ? "mark-chip" : "chip"} aria-label={v} title={v} aria-pressed={on} disabled={!on && count(cars, chosen, id, v) === 0} onClick={() => setChosen((now) => toggle(now, id, v))}>
                  {id === "marca" ? (
                    // eslint-disable-next-line @next/next/no-img-element
                    <img src={emblem(v)} alt="" />
                  ) : MARKS[v] ? (
                    <>
                      <Icon name={MARKS[v][0]} />
                      {MARKS[v][1]}
                    </>
                  ) : (
                    v
                  )}
                </button>
              );
            })}
          </fieldset>
        ))}
      </div>
      <ul>
        {shown.map((c) => (
          <Row key={c.slug} car={c} />
        ))}
      </ul>
      {shown.length === 0 && <p className="none">Nenhum carro corresponde a estes filtros.</p>}
    </main>
  );
}
