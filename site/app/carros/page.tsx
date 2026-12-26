import type { Metadata } from "next";
import { CarList } from "@/components/CarList";
import { brands } from "@/lib/cars";

export const metadata: Metadata = { title: "Os carros | Altiva", description: "Lista dos carros, com filtros por marca, uso, caixa e tração, e comparação de até três." };

export default async function Page({ searchParams }: { searchParams: Promise<{ marca?: string | string[] }> }) {
  const { marca } = await searchParams;
  const brand = brands.find((b) => b === marca);
  return <CarList key={brand ?? "todos"} start={brand ? { marca: [brand] } : {}} />;
}
