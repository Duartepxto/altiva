import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { carBySlug, cars } from "@/lib/cars";

type Props = { params: Promise<{ slug: string }> };

export const dynamicParams = false;
export const generateStaticParams = () => cars.map(({ slug }) => ({ slug }));

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const car = carBySlug((await params).slug);
  return car ? { title: `${car.marca} ${car.nome} | Altiva`, description: car.texto, openGraph: { images: [`/carros/${car.slug}.jpg`] } } : {};
}

/** The garage itself lives in the layout, so moving between cars never reloads it. */
export default async function CarPage({ params }: Props) {
  if (!carBySlug((await params).slug)) notFound();
  return null;
}
