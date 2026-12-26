import { Brand } from "@/components/Brand";
import { Lineup } from "@/components/Lineup";
import { brands } from "@/lib/cars";

export default function Home() {
  return (
    <main className="home">
      <Lineup />
      {brands.map((b) => (
        <Brand key={b} name={b} />
      ))}
    </main>
  );
}
