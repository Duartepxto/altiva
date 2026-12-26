import type { Metadata, Viewport } from "next";
import { Barlow_Semi_Condensed } from "next/font/google";
import Link from "next/link";
import { Header } from "@/components/Header";
import { brands, ofBrand } from "@/lib/cars";
import "./globals.css";

const text = Barlow_Semi_Condensed({ weight: ["400", "500", "600"], subsets: ["latin"], variable: "--text" });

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
              {brands.map((b) => (
                <div key={b}>
                  <p>{b}</p>
                  {ofBrand(b).map((c) => (
                    <Link key={c.slug} href={`/carros/${c.slug}`}>
                      {c.nome}
                    </Link>
                  ))}
                </div>
              ))}
            </nav>
            <p>Projeto de portfólio, sem ligação às marcas. Os modelos foram feitos por nós.</p>
          </footer>
        </div>
        <div className="too-small">
          <p className="mark">ALTIVA</p>
          <p>Este site foi feito para o computador. Abre-o lá, com a janela larga.</p>
        </div>
      </body>
    </html>
  );
}
