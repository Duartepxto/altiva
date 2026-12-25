import type { Metadata, Viewport } from "next";
import { Hanken_Grotesk, Tenor_Sans } from "next/font/google";
import { Stand } from "@/components/Stand";
import "./globals.css";

const title = Tenor_Sans({ weight: "400", subsets: ["latin"], variable: "--title" });
const text = Hanken_Grotesk({ subsets: ["latin"], variable: "--text" });

export const metadata: Metadata = {
  title: "Altiva | Garagem 3D",
  description: "Uma garagem de luxo em 3D. Anda entre os carros, escolhe um, entra e muda-lhe a cor.",
};
export const viewport: Viewport = { themeColor: "#040302", viewportFit: "cover" };

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-PT" className={`${title.variable} ${text.variable}`}>
      <body>
        <Stand>{children}</Stand>
      </body>
    </html>
  );
}
