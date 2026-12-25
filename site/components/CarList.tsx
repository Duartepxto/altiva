"use client";

import Link from "next/link";
import { useRef, useState } from "react";
import { brands, card, cars, isReady, type Car } from "@/lib/cars";
import { compare, count, FILTERS, matching, MOST_COMPARED, toggle, values, type Chosen } from "@/lib/filters";
import { ShortTurn } from "./ShortTurn";

function Item({ car, compared, full, onCompare }: { car: Car; compared: boolean; full: boolean; onCompare: () => void }) {
  const [over, setOver] = useState(false);
  return (
    <li onPointerEnter={() => setOver(true)} onPointerLeave={() => setOver(false)}>
      <Link href={`/carros/${car.slug}`} tabIndex={-1} aria-hidden>
        <ShortTurn car={car} playing={over} />
      </Link>
      <h3>{car.nome}</h3>
      <p className="note">
        {car.versao}, {car.caixa.toLowerCase().replace("pdk", "PDK")}
      </p>
      <dl className="facts">
        {car.factos.map(([value, label]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <div className="item-actions">
        <Link className="action" href={`/carros/${car.slug}`} aria-label={`Explorar o ${car.nome}`}>
          Explorar
        </Link>
        {isReady(car) && (
          <Link className="action" href={`/configurar/${car.slug}`} aria-label={`Configurar o ${car.nome}`}>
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

/** Every car, grouped by brand, with the filters on the left and a comparison of up to three. */
export function CarList({ start }: { start: Chosen }) {
  const [chosen, setChosen] = useState<Chosen>(start);
  const [compared, setCompared] = useState<readonly string[]>([]);
  const table = useRef<HTMLDialogElement>(null);
  const shown = matching(cars, chosen);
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
      <h1>Os carros</h1>
      <div className="list-body">
        <aside aria-label="Filtros">
          {FILTERS.map(({ id, nome }) => (
            <fieldset key={id}>
              <legend>{nome}</legend>
              {values(cars, id).map((v) => {
                const on = chosen[id]?.includes(v) ?? false;
                const n = count(cars, chosen, id, v);
                return (
                  <label key={v} data-empty={!on && n === 0}>
                    <input type="checkbox" checked={on} disabled={!on && n === 0} onChange={() => setChosen((now) => toggle(now, id, v))} />
                    {v} <span>{n}</span>
                  </label>
                );
              })}
            </fieldset>
          ))}
          {FILTERS.some(({ id }) => chosen[id]?.length) && (
            <button type="button" className="action" onClick={() => setChosen({})}>
              Limpar filtros
            </button>
          )}
        </aside>
        <div>
          <p className="note" role="status">
            {shown.length === 1 ? "1 carro" : `${shown.length} carros`}
          </p>
          {brands.map((b) => {
            const mine = shown.filter((c) => c.marca === b);
            return (
              mine.length > 0 && (
                <section key={b}>
                  <h2>{b}</h2>
                  <ul>
                    {mine.map((c) => (
                      <Item key={c.slug} car={c} compared={compared.includes(c.slug)} full={compared.length >= MOST_COMPARED} onCompare={() => setCompared((now) => compare(now, c.slug))} />
                    ))}
                  </ul>
                </section>
              )
            );
          })}
          {shown.length === 0 && <p className="nothing">Nenhum carro tem tudo isto. Tira um dos filtros.</p>}
        </div>
      </div>
      {side.length > 0 && (
        <div className="compare-bar">
          <p>{side.map((c) => c.nome).join(", ")}</p>
          <button type="button" onClick={() => setCompared([])}>
            Limpar
          </button>
          <button type="button" className="action" disabled={side.length < 2} onClick={() => table.current?.showModal()}>
            {side.length < 2 ? "Escolhe mais um" : "Comparar"}
          </button>
        </div>
      )}
      <dialog ref={table} className="compare" aria-label="Comparação" onClick={(e) => e.target === e.currentTarget && table.current?.close()}>
        <div>
          <button type="button" onClick={() => table.current?.close()}>
            Fechar
          </button>
          <table>
            <thead>
              <tr>
                <td />
                {side.map((c) => (
                  <th key={c.slug} scope="col">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={card(c.slug)} alt="" />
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
