import { Brand } from "@/components/Brand";
import { Lineup } from "@/components/Lineup";
import { Reel } from "@/components/Reel";
import { brands } from "@/lib/cars";

export default function Home() {
  return (
    <main className="home">
      <Lineup />
      <Reel />
      {brands.map((b) => (
        <Brand key={b} name={b} />
      ))}
    </main>
  );
}
