"use client";

import { useEffect, useRef, type ReactNode } from "react";
import { calm } from "./useTurn";

/** A section whose layers move a little with the mouse, the near ones more, so the car stands clear of the wall. */
export function Depth({ className, children }: { className: string; children: ReactNode }) {
  const box = useRef<HTMLElement>(null);
  useEffect(() => {
    const el = box.current;
    if (!el || calm()) return;
    let frame = 0;
    let to = 0;
    let at = 0;
    const tick = () => {
      at += (to - at) * 0.08;
      el.style.setProperty("--look", at.toFixed(4));
      frame = Math.abs(to - at) > 0.001 ? requestAnimationFrame(tick) : 0;
    };
    const move = (e: PointerEvent) => {
      to = e.clientX / window.innerWidth - 0.5;
      if (!frame) frame = requestAnimationFrame(tick);
    };
    el.addEventListener("pointermove", move);
    return () => {
      el.removeEventListener("pointermove", move);
      cancelAnimationFrame(frame);
    };
  }, []);
  return (
    <section className={className} ref={box}>
      {children}
    </section>
  );
}
