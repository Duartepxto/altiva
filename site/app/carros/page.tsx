import type { Metadata } from "next";
import { Suspense } from "react";
import { CarList } from "@/components/CarList";
import { ListFromAddress } from "@/components/FromAddress";

export const metadata: Metadata = { title: "Os carros | Altiva", description: "Lista dos carros, com filtros por marca, uso, caixa e tração, e comparação de até três." };

export default function Page() {
  return (
    <Suspense fallback={<CarList start={{}} />}>
      <ListFromAddress />
    </Suspense>
  );
}
