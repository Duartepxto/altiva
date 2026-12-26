"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { readyCars } from "@/lib/cars";

/** Brand on the left, the few places there are to go on the right. */
export function Header() {
  const path = usePathname();
  const first = readyCars[0];
  const links = [["/carros", "Carros"], ...(first ? [[`/configurar/${first.slug}`, "Configurador"]] : [])] as [string, string][];
  return (
    <header className="top">
      <Link className="mark" href="/">
        ALTIVA
      </Link>
      <nav aria-label="Principal">
        {links.map(([to, name]) => (
          <Link key={to} href={to} aria-current={path.startsWith(to.split("/").slice(0, 2).join("/")) ? "page" : undefined}>
            {name}
          </Link>
        ))}
      </nav>
    </header>
  );
}
