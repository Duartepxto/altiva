import { existsSync } from "node:fs";
import path from "node:path";
import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Cabin } from "@/components/Cabin";
import { Clip } from "@/components/Clip";
import { Gallery } from "@/components/Gallery";
import { Offer, OfferBar } from "@/components/Offer";
import { Opening } from "@/components/Opening";
import { Specs } from "@/components/Specs";
import { Walk } from "@/components/Story";
import { Tunnel } from "@/components/Tunnel";
import { Visit } from "@/components/Visit";
import { anyCar, card, cars, isReady } from "@/lib/cars";

/** The films take long to render: until a car has its own, the page goes on without it. */
const has = (slug: string, film: "video.mp4" | "entrada.webm"): boolean => existsSync(path.join(process.cwd(), "public", "carros", slug, film));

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
  return (
    <main className="present" key={car.slug} style={{ "--tint": car.tom } as React.CSSProperties}>
      <OfferBar car={car} />
      <Opening car={car} enters={has(car.slug, "entrada.webm")} />
      {has(car.slug, "video.mp4") && <Clip car={car} />}
      <Gallery car={car} />
      <Offer car={car} />
      <Cabin car={car} />
      {car.tunel ? <Tunnel car={car} most={car.tunel} /> : <Specs car={car} />}
      {isReady(car) && <Walk car={car} />}
      <Visit car={car} />
    </main>
  );
}
