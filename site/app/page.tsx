import Link from "next/link";
import { Icon } from "@/components/Icon";
import { Lineup } from "@/components/Lineup";
import { brands, cutout, emblem, ofBrand, readyCars } from "@/lib/cars";

export default function Home() {
  const first = readyCars[0];
  const paints = first?.categorias.find((c) => c.id === "pintura")?.opcoes.filter((o) => o.pronta && o.cor) ?? [];
  return (
    <main className="home">
      <Lineup />
      <section className="brands" aria-labelledby="marcas">
        <h2 id="marcas">Por marca</h2>
        <ul>
          {brands.map((b) => {
            const mine = ofBrand(b);
            return (
              <li key={b}>
                <Link href={mine.length > 1 ? `/carros?marca=${encodeURIComponent(b)}` : `/carros/${mine[0]!.slug}`} style={{ "--tint": mine[0]!.tom } as React.CSSProperties}>
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img className="emblem" src={emblem(b)} alt="" loading="lazy" />
                  <div>
                    <h3>{b}</h3>
                    <p>{mine.map((c) => c.nome).join(", ")}</p>
                  </div>
                  <span>
                    {mine.map((c) => (
                      // eslint-disable-next-line @next/next/no-img-element
                      <img key={c.slug} src={cutout(c.slug, "lado")} alt="" loading="lazy" />
                    ))}
                  </span>
                  <Icon name="arrow" />
                </Link>
              </li>
            );
          })}
        </ul>
      </section>
      {first && (
        <section className="invite" aria-labelledby="configurar">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={cutout(first.slug, "frente")} alt={`${first.marca} ${first.nome}, de frente`} loading="lazy" />
          <div>
            <h2 id="configurar">Escolhe a cor do {first.nome}</h2>
            <p>O configurador abre já com o carro pintado.</p>
            <ul>
              {paints.map((o) => (
                <li key={o.id}>
                  <Link href={`/configurar/${first.slug}?cor=${o.id}`}>
                    <i style={{ backgroundColor: o.cor }} />
                    {o.nome}
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}
    </main>
  );
}
