"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";

/** Lies over the page without a background, leaves while scrolling down and comes back, on white, while scrolling up. */
export function Header() {
  const path = usePathname();
  const [state, setState] = useState<"top" | "away" | "back">("top");
  useEffect(() => {
    let last = window.scrollY;
    const scroll = () => {
      const y = window.scrollY;
      if (y < 40) setState("top");
      else if (Math.abs(y - last) > 4) setState(y > last ? "away" : "back");
      last = y;
    };
    scroll();
    window.addEventListener("scroll", scroll, { passive: true });
    return () => window.removeEventListener("scroll", scroll);
  }, [path]);
  const links = [
    ["/carros", "Carros"],
    ["/configurar", "Configurador"],
  ] as const;
  return (
    <header className="top" data-state={state}>
      <Link className="mark" href="/">
        ALTIVA
      </Link>
      <nav aria-label="Principal">
        {links.map(([to, name]) => (
          <Link key={to} href={to} aria-current={path.startsWith(to) ? "page" : undefined}>
            {name}
          </Link>
        ))}
      </nav>
    </header>
  );
}
