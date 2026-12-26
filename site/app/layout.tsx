import type { Metadata, Viewport } from "next";
import { Archivo } from "next/font/google";
import Link from "next/link";
import { Header } from "@/components/Header";
import { ScrollBar } from "@/components/ScrollBar";
import { cars } from "@/lib/cars";
import "./globals.css";

const text = Archivo({ axes: ["wdth"], subsets: ["latin"], variable: "--text" });

export const metadata: Metadata = {
  title: "Altiva | Os carros",
  description: "Um stand de carros modelados de raiz. Vê cada um de todos os lados, por fora e por dentro.",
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
          <p>Este site foi feito para o computador. Abre-o lá, com a janela larga.</p>
        </div>
      </body>
    </html>
  );
}
