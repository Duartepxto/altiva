import Link from "next/link";
import { Lineup } from "@/components/Lineup";
import { brands, emblem, ofBrand, profile } from "@/lib/cars";

export default function Home() {
  return (
    <main className="home">
      <Lineup />
      {brands.map((b) => {
        const mine = ofBrand(b);
        return (
          <section key={b} className="brand" aria-labelledby={`marca-${b}`} style={{ "--tint": mine[0]!.tom, "--count": mine.length } as React.CSSProperties}>
            <h2 id={`marca-${b}`}>{b}</h2>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img className="brand-logo" src={emblem(b)} alt="" loading="lazy" />
            <ul>
              {mine.map((c) => (
                <li key={c.slug}>
                  <Link href={`/carros/${c.slug}`}>
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={profile(c.slug)} alt="" loading="lazy" />
                    <span>{c.nome}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        );
      })}
    </main>
  );
}
