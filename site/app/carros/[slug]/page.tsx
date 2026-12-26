import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Icon } from "@/components/Icon";
import { Name } from "@/components/Name";
import { Opening } from "@/components/Opening";
import { Closer, Paints, Scenes, Walk } from "@/components/Story";
import { anyCar, card, cars, isReady, next, profile } from "@/lib/cars";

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
  const after = next(car);
  const specs = [
    ["engine", "Motor", car.motor],
    ["gears", "Caixa", car.caixa],
    [car.tracao === "Dianteira" ? "fwd" : "rwd", "Tração", car.tracao],
    [car.uso === "Corrida" ? "flag" : "road", "Uso", car.uso],
  ] as const;
  return (
    <main className="present" key={car.slug} style={{ "--tint": car.tom } as React.CSSProperties}>
      <Opening car={car} />
      <Scenes car={car} />
      <Closer car={car} />
      <section className="specs" id="dados" aria-labelledby="dados-titulo">
        <h2 id="dados-titulo">Dados técnicos</h2>
        <dl>
          {specs.map(([icon, label, value]) => (
            <div key={label}>
              <Icon name={icon} />
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
          {car.factos.map(([value, label]) => (
            <div key={label}>
              <i />
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </section>
      <Walk car={car} />
      {isReady(car) && <Paints car={car} />}
      <Link className="after" href={`/carros/${after.slug}`} style={{ "--tint": after.tom } as React.CSSProperties}>
        <p>A seguir</p>
        <h2>
          {after.marca} {after.nome}
        </h2>
        <Name car={after} />
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="parked" src={profile(after.slug)} alt="" loading="lazy" />
      </Link>
    </main>
  );
}
