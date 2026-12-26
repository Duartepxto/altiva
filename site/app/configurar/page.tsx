import type { Metadata } from "next";
import Link from "next/link";
import { cars, cutout, isReady, letter, LETTER_REST, profile, readyCars } from "@/lib/cars";
import { money } from "@/lib/config";

export const metadata: Metadata = { title: "Configurador | Altiva", description: "Escolhe o carro que queres configurar." };

export default function Page() {
  return (
    <main className="pick">
      <h1>Que carro vais configurar?</h1>
      {readyCars.map((c) => (
        <Link key={c.slug} className="pick-ready" href={`/configurar/${c.slug}`} style={{ "--tint": c.tom } as React.CSSProperties}>
          <div className="set">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img className="still-letters" src={letter(c.slug, LETTER_REST)} alt="" />
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img className="side" src={profile(c.slug)} alt="" />
          </div>
          <p>
            <strong>
              {c.marca} {c.nome}
            </strong>
            desde {money(c.precoBase)}
          </p>
          <span className="button dark">Configurar</span>
        </Link>
      ))}
      <h2>Ainda sem configurador</h2>
      <ul>
        {cars.filter((c) => !isReady(c)).map((c) => (
          <li key={c.slug}>
            <Link href={`/carros/${c.slug}`}>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={cutout(c.slug, "lado")} alt="" loading="lazy" />
              {c.nome}
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
