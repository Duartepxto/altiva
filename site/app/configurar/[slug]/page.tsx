import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Configurator } from "@/components/Configurator";
import { card, readyCar } from "@/lib/cars";

type Props = { params: Promise<{ slug: string }>; searchParams: Promise<{ cor?: string | string[] }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const car = readyCar((await params).slug);
  return car ? { title: `Configurar ${car.marca} ${car.nome} | Altiva`, description: car.texto, openGraph: { images: [card(car.slug)] } } : {};
}

export default async function Page({ params, searchParams }: Props) {
  const car = readyCar((await params).slug);
  if (!car) notFound();
  const { cor } = await searchParams;
  return <Configurator key={car.slug} car={car} start={typeof cor === "string" ? cor : undefined} />;
}
