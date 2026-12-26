"use client";

import { usePathname } from "next/navigation";
import { useEffect, useRef } from "react";

const SMALLEST = 56;

/** The scroll bar of the page: only the handle, in the colour of whatever lies beside it. Keys and wheel work as always. */
export function ScrollBar() {
  const handle = useRef<HTMLDivElement>(null);
  const path = usePathname();
  useEffect(() => {
    const el = handle.current;
    if (!el) return;
    let frame = 0;
    let held: number | null = null;
    const sizes = () => {
      const view = window.innerHeight;
      const all = document.documentElement.scrollHeight;
      const tall = Math.max(SMALLEST, (view / all) * view);
      return { all: all - view, tall, way: view - tall };
    };
    const paint = () => {
      frame = 0;
      const { all, tall, way } = sizes();
      el.hidden = all < 2;
      const y = all < 2 ? 0 : (window.scrollY / all) * way;
      el.style.height = `${tall}px`;
      el.style.transform = `translate3d(0, ${y}px, 0)`;
      const beside = document.elementsFromPoint(window.innerWidth - 30, y + tall / 2).find((n) => !el.contains(n));
      const tint = beside ? getComputedStyle(beside).getPropertyValue("--tint").trim() : "";
      el.style.setProperty("--bar", tint || "#8b8d96");
    };
    const wake = () => {
      if (!frame) frame = requestAnimationFrame(paint);
    };
    const down = (e: PointerEvent) => {
      held = e.clientY - el.getBoundingClientRect().top;
      el.setPointerCapture(e.pointerId);
      e.preventDefault();
    };
    const move = (e: PointerEvent) => {
      if (held === null) return;
      const { all, way } = sizes();
      window.scrollTo({ top: ((e.clientY - held) / way) * all, behavior: "instant" });
    };
    const up = () => {
      held = null;
    };
    const grown = new ResizeObserver(wake);
    grown.observe(document.body);
    wake();
    window.addEventListener("scroll", wake, { passive: true });
    window.addEventListener("resize", wake);
    el.addEventListener("pointerdown", down);
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    return () => {
      cancelAnimationFrame(frame);
      grown.disconnect();
      window.removeEventListener("scroll", wake);
      window.removeEventListener("resize", wake);
      el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerup", up);
      el.removeEventListener("pointercancel", up);
    };
  }, [path]);
  return <div className="bar" ref={handle} aria-hidden hidden />;
}
