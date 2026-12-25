import type { Metadata, Viewport } from "next";
import { Hanken_Grotesk, Tenor_Sans } from "next/font/google";
import Link from "next/link";
import { Header } from "@/components/Header";
import { brands, ofBrand } from "@/lib/cars";
import "./globals.css";

const title = Tenor_Sans({ weight: "400", subsets: ["latin"], variable: "--title" });
const text = Hanken_Grotesk({ subsets: ["latin"], variable: "--text" });

export const metadata: Metadata = {
  title: "Altiva | Os carros",
  description: "Um stand de carros modelados de raiz. Vê cada um de todos os lados, por fora e por dentro.",
};
export const viewport: Viewport = { themeColor: "#0b0908" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-PT" className={`${title.variable} ${text.variable}`} data-scroll-behavior="smooth">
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
          <p className="mark">Altiva</p>
          <p>Este site foi feito para o computador. Abre-o lá, com a janela larga.</p>
        </div>
      </body>
    </html>
  );
}
