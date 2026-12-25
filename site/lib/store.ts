import { create } from "zustand";
import { ORIGINAL, type Vec3 } from "./cars";

interface Stand {
  paint: Record<string, string>;
  lamps: boolean;
  inside: boolean;
  hovered: string | null;
  /** Cars that have arrived, with the middle of each model. Their bay lights up. */
  ready: Record<string, Vec3>;
  detail: string | null;
  setPaint: (slug: string, id: string) => void;
  toggleLamps: () => void;
  setInside: (inside: boolean) => void;
  setHovered: (slug: string | null) => void;
  arrived: (slug: string, middle: Vec3) => void;
  setDetail: (slug: string | null) => void;
  leave: () => void;
}

export const useStand = create<Stand>((set) => ({
  paint: {},
  lamps: false,
  inside: false,
  hovered: null,
  ready: {},
  detail: null,
  setPaint: (slug, id) => set((s) => ({ paint: { ...s.paint, [slug]: id } })),
  toggleLamps: () => set((s) => ({ lamps: !s.lamps })),
  setInside: (inside) => set({ inside }),
  setHovered: (hovered) => set({ hovered }),
  arrived: (slug, middle) => set((s) => (s.ready[slug] ? s : { ready: { ...s.ready, [slug]: middle } })),
  setDetail: (detail) => set({ detail }),
  leave: () => set({ inside: false, lamps: false }),
}));

export const paintOf = (paint: Record<string, string>, slug: string): string => paint[slug] ?? ORIGINAL;
