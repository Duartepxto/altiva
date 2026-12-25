"use client";

import { useEffect, useState } from "react";
import type { Car } from "@/lib/cars";
import { ShortTurn } from "./ShortTurn";

/** The big picture that opens a car's page: the car turns towards the visitor once. */
export function Opening({ car }: { car: Car }) {
  const [playing, setPlaying] = useState(false);
  useEffect(() => {
    const t = window.setTimeout(() => setPlaying(true), 500);
    return () => window.clearTimeout(t);
  }, []);
  return <ShortTurn car={car} playing={playing} first />;
}
