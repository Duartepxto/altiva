"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";
import { isReady, type Car } from "@/lib/cars";
import { money } from "@/lib/config";
import { VisitButton } from "./Visit";

const price = (car: Car): string => (car.precoBase ? money(car.precoBase).replace(/,00/, "") : "Preço sob consulta");

function Actions({ car }: { car: Car }) {
  return (
    <div className="row">
      {isReady(car) && (
        <Link className="button" href={`/configurar/${car.slug}`}>
          Configurar
        </Link>
      )}
      <VisitButton dark />
    </div>
  );
}

const PERFORMANCE = /^(Potência|Binário|Cilindrada|0 aos 100|Velocidade|Peso)/;

const mm = (n: number): string => `${n.toLocaleString("pt-PT", { useGrouping: "always" })} mm`;

/** The sizes, for a car without the sheet of drawings. */
function sizes({ medidas: m }: Car): [string, string][] {
  const all: [string, string | undefined][] = [
    ["Comprimento", m.comprimento ? mm(m.comprimento) : undefined],
    ["Largura", `${mm(m.largura)}, sem espelhos`],
    ["Altura", m.altura ? mm(m.altura) : undefined],
    ["Entre eixos", mm(m.eixos)],
    ["Pneus", m.pneus && `${m.pneus[0]} à frente, ${m.pneus[1]} atrás`],
    ["Mala", m.mala ? `${m.mala} litros` : undefined],
  ];
  return all.filter((a): a is [string, string] => !!a[1]);
}

/** What someone who wants the car asks first: which one it is, what it has and how much it costs. */
export function Offer({ car }: { car: Car }) {
  const facts: [string, string][] = [
    ["Versão", car.versao],
    ["Motor", car.motor],
    ...car.factos.filter(([, label]) => PERFORMANCE.test(label)).map(([value, label]): [string, string] => [label, value]),
    ["Caixa", car.caixa],
    ["Tração", car.tracao],
    ["Combustível", car.combustivel],
    ["Lugares", String(car.lugares)],
    ...(car.tunel ? sizes(car) : []),
    ...(car.volanteDireita ? ([["Volante", "À direita"]] as [string, string][]) : []),
    ["Cor", car.cor],
    ["Uso", car.uso],
  ];
  return (
    <section className="offer" id="resumo" aria-labelledby="resumo-titulo">
      <div>
        <h2 id="resumo-titulo">
          {car.marca} {car.nome}
        </h2>
        <p>{car.texto}</p>
        <p className="price">{price(car)}</p>
        <Actions car={car} />
      </div>
      <dl>
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

/** The name, the price and the buttons stay at hand from the photographs to the end of the car. */
export function OfferBar({ car }: { car: Car }) {
  const bar = useRef<HTMLDivElement>(null);
  useEffect(() => {
    let frame = 0;
    const look = (): void => {
      frame = 0;
      const [first, last] = [document.getElementById("fotografias"), document.querySelector("footer")];
      if (!first || !last || !bar.current) return;
      const on = first.getBoundingClientRect().top < 80 && last.getBoundingClientRect().top > 80;
      bar.current.dataset.on = String(on);
      bar.current.inert = !on;
    };
    const wake = (): void => {
      if (!frame) frame = requestAnimationFrame(look);
    };
    wake();
    window.addEventListener("scroll", wake, { passive: true });
    window.addEventListener("resize", wake);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", wake);
      window.removeEventListener("resize", wake);
    };
  }, []);
  return (
    <div className="offer-bar" ref={bar} data-on="false">
      <strong>
        {car.marca} {car.nome}
      </strong>
      <nav aria-label="Nesta página">
        <a href="#fotografias">Fotografias</a>
        <a href="#interior">Interior</a>
        {car.tunel ? <a href="#tunel">Túnel de vento</a> : <a href="#medidas">Medidas</a>}
      </nav>
      <span>{price(car)}</span>
      <Actions car={car} />
    </div>
  );
}
