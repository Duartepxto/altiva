import Link from "next/link";
import { Hero } from "@/components/Hero";
import { brands, card, ofBrand, picture, readyCars } from "@/lib/cars";

export default function Home() {
  const first = readyCars[0];
  const detail = first?.interior[0];
  return (
    <main>
      {first && <Hero car={first} />}
      <section className="brands" aria-labelledby="marcas">
        <h2 id="marcas">Escolhe por marca</h2>
        <ul>
          {brands.map((b) => {
            const mine = ofBrand(b);
            const front = mine[0];
            return (
              front && (
                <li key={b}>
                  <Link href={mine.length > 1 ? `/carros?marca=${encodeURIComponent(b)}` : `/carros/${front.slug}`}>
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={card(front.slug)} alt="" width={1440} height={900} loading="lazy" />
                    <h3>{b}</h3>
                    <p>{mine.map((c) => c.nome).join(", ")}</p>
                  </Link>
                </li>
              )
            );
          })}
        </ul>
      </section>
      {first && detail && (
        <section className="invite" aria-labelledby="configurar">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={picture(first.slug, detail.id)} alt={`${first.marca} ${first.nome}: ${detail.nome}`} loading="lazy" />
          <div>
            <h2 id="configurar">Vê o {first.nome} por dentro e por fora</h2>
            <p>Anda à volta do carro, abre cada categoria e confirma tudo no resumo.</p>
            <Link className="action" href={`/configurar/${first.slug}`}>
              Abrir o configurador
            </Link>
          </div>
        </section>
      )}
    </main>
  );
}
