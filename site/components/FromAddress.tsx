"use client";

import { useSearchParams } from "next/navigation";
import { brands, type ReadyCar } from "@/lib/cars";
import type { Boxes } from "@/lib/layers";
import { CarList } from "./CarList";
import { Configurator } from "./Configurator";

/** The list, already filtered when the address names a brand: /carros?marca=BMW */
export function ListFromAddress() {
  const marca = useSearchParams().get("marca");
  const brand = brands.find((b) => b === marca);
  return <CarList key={brand ?? "todos"} start={brand ? { marca: [brand] } : {}} />;
}

/** The configurator, in the colour that the address names: ?cor=preto */
export function ConfiguratorFromAddress({ car, boxes }: { car: ReadyCar; boxes: Boxes }) {
  return <Configurator car={car} boxes={boxes} start={useSearchParams().get("cor") ?? undefined} />;
}
