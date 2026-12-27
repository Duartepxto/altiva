import type { Metadata, Viewport } from "next";
import { Archivo } from "next/font/google";
import Link from "next/link";
import { Header } from "@/components/Header";
import { ScrollBar } from "@/components/ScrollBar";
import { brands, cars } from "@/lib/cars";
import "./globals.css";

const text = Archivo({ axes: ["wdth"], subsets: ["latin"], variable: "--text" });

export const metadata: Metadata = {
  metadataBase: new URL(process.env.NEXT_PUBLIC_BASE === undefined ? "http://localhost:3000" : "https://duartepxto.github.io"),
  title: "Altiva | Os carros",
  description: `${cars.length} carros da ${new Intl.ListFormat("pt-PT").format(brands)}, com vídeo, fotografias, ficha técnica, interior e medidas.`,
};
export const viewport: Viewport = { themeColor: "#ffffff" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-PT" className={text.variable} data-scroll-behavior="smooth">
      <body>
        <div className="site">
          <Header />
          {children}
          <footer>
            <nav aria-label="Rodapé">
              {cars.map((c) => (
                <Link key={c.slug} href={`/carros/${c.slug}`}>
                  {c.nome}
                </Link>
              ))}
            </nav>
            <p>Projeto de portfólio, sem ligação às marcas. Os modelos 3D foram feitos por nós e os preços são fictícios.</p>
            <Link className="big" href="/" aria-label="Altiva, início">
              ALTIVA
            </Link>
          </footer>
          <ScrollBar />
        </div>
        <div className="too-small">
          <p className="mark">ALTIVA</p>
          <p>Este site precisa de um ecrã largo. Abre-o num computador.</p>
        </div>
      </body>
    </html>
  );
}
