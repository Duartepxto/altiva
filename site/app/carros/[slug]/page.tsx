import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Cabin } from "@/components/Cabin";
import { Clip } from "@/components/Clip";
import { Gallery } from "@/components/Gallery";
import { Name } from "@/components/Name";
import { Offer, OfferBar } from "@/components/Offer";
import { Opening } from "@/components/Opening";
import { Specs } from "@/components/Specs";
import { Walk } from "@/components/Story";
import { Visit } from "@/components/Visit";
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
  return (
    <main className="present" key={car.slug} style={{ "--tint": car.tom } as React.CSSProperties}>
      <OfferBar car={car} />
      <Opening car={car} />
      <Clip car={car} />
      <Gallery car={car} />
      <Offer car={car} />
      <Cabin car={car} />
      <Specs car={car} />
      {isReady(car) && <Walk car={car} />}
      <Link className="after" href={`/carros/${after.slug}`} style={{ "--tint": after.tom } as React.CSSProperties}>
        <p>A seguir</p>
        <h2>
          {after.marca} {after.nome}
        </h2>
        <Name car={after} />
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img className="parked" src={profile(after.slug)} alt="" loading="lazy" />
      </Link>
      <Visit car={car} />
    </main>
  );
}
