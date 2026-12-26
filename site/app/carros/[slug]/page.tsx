import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Facts } from "@/components/CarList";
import { Depth } from "@/components/Depth";
import { Focus } from "@/components/Focus";
import { ShortTurn } from "@/components/ShortTurn";
import { anyCar, card, cars, cutout, emblem, isReady, others, pagePicture, profile } from "@/lib/cars";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => cars.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const car = anyCar((await params).slug);
  return car ? { title: `${car.marca} ${car.nome} | Altiva`, description: car.texto, openGraph: { images: [card(car.slug)] } } : {};
}

export default async function Page({ params }: Props) {
  const car = anyCar((await params).slug);
  if (!car) notFound();
  const name = `${car.marca} ${car.nome}`;
  const specs = [["Motor", car.motor], ["Caixa", car.caixa], ["Tração", car.tracao], ["Versão", car.versao], ["Uso", car.uso]] as const;
  return (
    <main className="present" key={car.slug} style={{ "--tint": car.tom } as React.CSSProperties}>
      <Depth className="intro">
        <div className="wall">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img className="relief" src={emblem(car.marca, true)} alt="" />
          <h1 style={{ "--letters": car.nome.length } as React.CSSProperties}>
            <span className="unseen">{car.marca} </span>
            {car.nome}
          </h1>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img className="side" src={profile(car.slug)} alt={`${name}, de perfil`} fetchPriority="high" />
        </div>
        <div className="plate">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={emblem(car.marca)} alt={car.marca} />
          <p>
            <small>{car.versao}</small>
            {car.texto}
          </p>
          <Facts car={car} />
          {isReady(car) ? (
            <Link className="button dark" href={`/configurar/${car.slug}`}>
              Configurar
            </Link>
          ) : (
            <a className="button white" href="#dados">
              Dados técnicos
            </a>
          )}
        </div>
      </Depth>
      <section aria-labelledby="destaques">
        <h2 id="destaques">O que o distingue</h2>
        <Focus car={car} />
      </section>
      <ShortTurn car={car} />
      <section aria-labelledby="perto">
        <h2 id="perto">Visto de perto</h2>
        <ul className="mosaic">
          {car.galeria.map((p) => (
            <li key={p.id}>
              <figure>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={pagePicture(car.slug, p.id)} alt="" loading="lazy" />
                <figcaption>{p.nome}</figcaption>
              </figure>
            </li>
          ))}
        </ul>
      </section>
      <section className="specs" id="dados" aria-labelledby="dados-titulo">
        <h2 id="dados-titulo">Dados técnicos</h2>
        <dl>
          {specs.map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </section>
      <section aria-labelledby="outros">
        <h2 id="outros">Vê também</h2>
        <ul className="also">
          {others(car, 2).map((c) => (
            <li key={c.slug}>
              <Link href={`/carros/${c.slug}`} style={{ "--tint": c.tom } as React.CSSProperties}>
                <span>
                  {c.marca}
                  <strong>{c.nome}</strong>
                </span>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={cutout(c.slug, "lado")} alt="" loading="lazy" />
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
