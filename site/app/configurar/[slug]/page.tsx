import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Configurator } from "@/components/Configurator";
import { card, readyCar, readyCars } from "@/lib/cars";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => readyCars.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const car = readyCar((await params).slug);
  return car ? { title: `Configurar ${car.marca} ${car.nome} | Altiva`, description: car.texto, openGraph: { images: [card(car.slug)] } } : {};
}

export default async function Page({ params }: Props) {
  const car = readyCar((await params).slug);
  if (!car) notFound();
  return <Configurator key={car.slug} car={car} />;
}
