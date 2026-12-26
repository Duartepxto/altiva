import type { Metadata } from "next";
import Link from "next/link";
import { Name } from "@/components/Name";
import { cars, cutout, isReady, profile, readyCars } from "@/lib/cars";
import { money } from "@/lib/config";

export const metadata: Metadata = { title: "Configurador | Altiva", description: `Cores, equipamento e preço: ${readyCars.map((c) => `${c.marca} ${c.nome}`).join(", ")}.` };

export default function Page() {
  return (
    <main className="pick">
      <h1>Configurador</h1>
      {readyCars.map((c) => (
        <Link key={c.slug} className="pick-ready" href={`/configurar/${c.slug}`} style={{ "--tint": c.tom } as React.CSSProperties}>
          <Name car={c} />
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img className="parked" src={profile(c.slug)} alt="" />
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
