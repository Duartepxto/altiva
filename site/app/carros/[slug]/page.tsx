import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Highlights } from "@/components/Highlights";
import { Opening } from "@/components/Opening";
import { anyCar, card, cars, isReady, others, pagePicture } from "@/lib/cars";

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
  const configure = isReady(car) ? (
    <Link className="action" href={`/configurar/${car.slug}`}>
      Configurar
    </Link>
  ) : (
    <span className="note">Configurador em preparação</span>
  );
  const specs = [...car.factos.map(([value, label]) => [label, value]), ["Motor", car.motor], ["Caixa", car.caixa], ["Tração", car.tracao], ["Versão", car.versao], ["Uso", car.uso]];
  return (
    <main className="present" key={car.slug}>
      <section className="opening">
        <Opening car={car} />
        <div>
          <p>{car.marca}</p>
          <h1>{car.nome}</h1>
        </div>
      </section>
      <div className="present-bar">
        <p>{car.nome}</p>
        <Link href="/carros">Mudar de carro</Link>
        <a href="#dados">Dados técnicos</a>
        {configure}
      </div>
      <section className="intro">
        <div>
          <p className="lead">{car.texto}</p>
          <dl className="facts">
            {car.factos.map(([value, label]) => (
              <div key={label}>
                <dt>{label}</dt>
                <dd>{value}</dd>
              </div>
            ))}
          </dl>
        </div>
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={pagePicture(car.slug, "atelier-side")} alt={`${name}, de lado`} width={1600} height={900} />
      </section>
      <Highlights car={car} />
      <section className="pictures" aria-label="Imagens">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={pagePicture(car.slug, "atelier-rear34")} alt={`${name}, visto de trás`} width={1600} height={900} loading="lazy" />
        {car.galeria.map((p) => (
          <figure key={p.id}>
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={pagePicture(car.slug, p.id)} alt="" width={1600} height={900} loading="lazy" />
            <figcaption>{p.nome}</figcaption>
          </figure>
        ))}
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
      <section className="next" aria-labelledby="outros">
        <div className="section-head">
          <h2 id="outros">Outros carros</h2>
          <Link className="action" href="/carros">
            Ver todos
          </Link>
        </div>
        <ul>
          {others(car, 3).map((c) => (
            <li key={c.slug}>
              <Link href={`/carros/${c.slug}`}>
                {/* eslint-disable-next-line @next/next/no-img-element */}
                <img src={card(c.slug)} alt="" width={1440} height={900} loading="lazy" />
                <h3>
                  <span>{c.marca}</span> {c.nome}
                </h3>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
