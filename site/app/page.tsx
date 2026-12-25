import { cars } from "@/lib/cars";

export default function Home() {
  return (
    <>
      <h1>Altiva, garagem 3D</h1>
      <ul>
        {cars.map((c) => (
          <li key={c.slug}>
            <a href={`/carro/${c.slug}`} tabIndex={-1}>
              {c.marca} {c.nome}
            </a>
            : {c.texto}
          </li>
        ))}
      </ul>
    </>
  );
}
