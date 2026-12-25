import type { Metadata } from "next";
import { CarList } from "@/components/CarList";
import { brands } from "@/lib/cars";

export const metadata: Metadata = { title: "Os carros | Altiva", description: "Todos os carros, com filtros e comparação lado a lado." };

export default async function Page({ searchParams }: { searchParams: Promise<{ marca?: string | string[] }> }) {
  const { marca } = await searchParams;
  const brand = brands.find((b) => b === marca);
  return <CarList key={brand ?? "todos"} start={brand ? { marca: [brand] } : {}} />;
}
