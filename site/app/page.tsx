import { Brand } from "@/components/Brand";
import { Lineup } from "@/components/Lineup";
import { Arrivals } from "@/components/Arrivals";
import { brands } from "@/lib/cars";

export default function Home() {
  return (
    <main className="home">
      <Lineup />
      <Arrivals />
      {brands.map((b) => (
        <Brand key={b} name={b} />
      ))}
    </main>
  );
}
