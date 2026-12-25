"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { brands, card, cars, ofBrand, readyCars } from "@/lib/cars";

/** Menu on the left, brand in the middle, configurator on the right. The configurator has a bar of its own. */
export function Header() {
  const path = usePathname();
  const menu = useRef<HTMLDialogElement>(null);
  const [slug, setSlug] = useState(cars[0]?.slug);
  const close = () => menu.current?.close();
  useEffect(() => menu.current?.close(), [path]);
  if (path.startsWith("/configurar/")) return null;
  const first = readyCars[0];
  const shown = cars.find((c) => c.slug === slug);
  return (
    <header className="top">
      <button type="button" className="menu-open" aria-haspopup="dialog" onClick={() => menu.current?.showModal()}>
        Menu
      </button>
      <Link className="mark" href="/">
        Altiva
      </Link>
      {first && <Link href={`/configurar/${first.slug}`}>Configurar</Link>}
      <dialog ref={menu} className="menu" aria-label="Menu" onClick={(e) => e.target === e.currentTarget && close()}>
        <div className="menu-in">
          <div>
            <button type="button" onClick={close}>
              Fechar
            </button>
            <nav>
              {brands.map((b) => (
                <section key={b}>
                  <h2>{b}</h2>
                  {ofBrand(b).map((c) => (
                    <Link key={c.slug} href={`/carros/${c.slug}`} onClick={close} onPointerEnter={() => setSlug(c.slug)} onFocus={() => setSlug(c.slug)}>
                      {c.nome}
                    </Link>
                  ))}
                </section>
              ))}
            </nav>
            <Link className="action" href="/carros" onClick={close}>
              Ver e comparar todos
            </Link>
          </div>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          {shown && <img key={shown.slug} src={card(shown.slug)} alt="" loading="lazy" />}
        </div>
      </dialog>
    </header>
  );
}
