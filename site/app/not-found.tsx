import Link from "next/link";

export default function NotFound() {
  return (
    <main className="missing">
      <h1>Esta página não existe</h1>
      <Link className="button" href="/carros">
        Ver os carros
      </Link>
    </main>
  );
}
