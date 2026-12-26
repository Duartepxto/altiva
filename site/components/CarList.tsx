"use client";

import Link from "next/link";
import { useRef, useState } from "react";
import { cars, cutout, emblem, isReady, type Car } from "@/lib/cars";
import { compare, count, FILTERS, matching, MOST_COMPARED, toggle, values, type Chosen } from "@/lib/filters";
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
function Row({ car, compared, full, onCompare }: { car: Car; compared: boolean; full: boolean; onCompare: () => void }) {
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
        <label>
          <input type="checkbox" checked={compared} disabled={!compared && full} onChange={onCompare} aria-label={`Comparar o ${car.nome}`} />
          Comparar
        </label>
      </div>
    </li>
  );
}

/** Every car in wide rows, with all the filters in sight above and a comparison of up to three. */
export function CarList({ start }: { start: Chosen }) {
  const [chosen, setChosen] = useState<Chosen>(start);
  const [compared, setCompared] = useState<readonly string[]>([]);
  const table = useRef<HTMLDialogElement>(null);
  const shown = matching(cars, chosen);
  const filtered = FILTERS.some(({ id }) => chosen[id]?.length);
  const side = compared.flatMap((s) => cars.find((c) => c.slug === s) ?? []);
  // Only the figures that every compared car has.
  const labels = (side[0]?.factos ?? []).map(([, label]) => label).filter((label) => side.every((c) => c.factos.some(([, l]) => l === label)));
  const rows: [string, (c: Car) => string][] = [
    ...labels.map((label): [string, (c: Car) => string] => [label, (c) => c.factos.find(([, l]) => l === label)?.[0] ?? ""]),
    ["Motor", (c) => c.motor],
    ["Caixa", (c) => c.caixa],
    ["Tração", (c) => c.tracao],
    ["Uso", (c) => c.uso],
  ];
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
          <Row key={c.slug} car={c} compared={compared.includes(c.slug)} full={compared.length >= MOST_COMPARED} onCompare={() => setCompared((now) => compare(now, c.slug))} />
        ))}
      </ul>
      {shown.length === 0 && <p className="none">Nenhum carro tem tudo isto. Tira um dos filtros.</p>}
      {side.length > 0 && (
        <div className="float">
          <p>{side.map((c) => c.nome).join(", ")}</p>
          <button type="button" onClick={() => setCompared([])}>
            Limpar
          </button>
          <button type="button" className="button white" disabled={side.length < 2} onClick={() => table.current?.showModal()}>
            {side.length < 2 ? "Escolhe mais um" : "Comparar"}
          </button>
        </div>
      )}
      <dialog ref={table} className="compare" aria-label="Comparação" onClick={(e) => e.target === e.currentTarget && table.current?.close()}>
        <div>
          <button type="button" className="round" aria-label="Fechar" onClick={() => table.current?.close()}>
            <Icon name="close" />
          </button>
          <table>
            <thead>
              <tr>
                <td />
                {side.map((c) => (
                  <th key={c.slug} scope="col">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={cutout(c.slug, "lado")} alt="" />
                    <Link href={`/carros/${c.slug}`}>
                      {c.marca} {c.nome}
                    </Link>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map(([label, value]) => (
                <tr key={label}>
                  <th scope="row">{label}</th>
                  {side.map((c) => (
                    <td key={c.slug}>{value(c)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </dialog>
    </main>
  );
}
