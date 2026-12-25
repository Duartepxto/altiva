import { Catalogue } from "@/components/Catalogue";
import { Hero } from "@/components/Hero";
import { readyCars } from "@/lib/cars";

export default function Home() {
  const first = readyCars[0];
  return (
    <main>
      {first && <Hero car={first} />}
      <Catalogue />
    </main>
  );
}
