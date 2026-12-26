"use client";

import { useCallback, useEffect, useImperativeHandle, useRef, type Ref } from "react";
import { profile, WHEEL, wheel, type Car } from "@/lib/cars";

export interface Wheels {
  /** Turns the wheels to these angles, in radians. */
  roll: (front: number, rear: number) => void;
}

const WIDE = 1920;
const TURN = Math.PI * 2;
const ENDS = ["frente", "tras"] as const;

/** The car from the side, with wheels that turn. Until they have loaded, and without scripts, it is a plain picture. */
export function Side({ car, ref, first = false }: { car: Car; ref: Ref<Wheels>; first?: boolean }) {
  const body = useRef<HTMLImageElement>(null);
  const canvas = useRef<HTMLCanvasElement>(null);
  const sheets = useRef<Partial<Record<(typeof ENDS)[number], HTMLImageElement>>>({});
  const angles = useRef({ now: [0, 0], before: [0, 0] });

  const draw = useCallback(() => {
    const g = canvas.current?.getContext("2d");
    if (!g) return;
    g.clearRect(0, 0, g.canvas.width, g.canvas.height);
    ENDS.forEach((end, k) => {
      const sheet = sheets.current[end];
      if (!sheet) return;
      const [x, y, r] = car.rodas[end];
      const cell = sheet.naturalWidth / WHEEL.across;
      const to = angles.current.now[k]!;
      const from = angles.current.before[k]!;
      // Everything the wheel went through since the last picture, one over the other: the blur of a camera.
      const shots = Math.min(9, Math.max(1, Math.round((Math.abs(to - from) / TURN) * WHEEL.steps)));
      for (let s = 0; s < shots; s++) {
        const turn = to + ((from - to) * s) / shots;
        const i = ((Math.round((turn / TURN) * WHEEL.steps) % WHEEL.steps) + WHEEL.steps) % WHEEL.steps;
        g.globalAlpha = 1 / (s + 1);
        g.drawImage(sheet, (i % WHEEL.across) * cell, Math.floor(i / WHEEL.across) * cell, cell, cell, (x - r) * WIDE, (y - r) * WIDE, 2 * r * WIDE, 2 * r * WIDE);
      }
      g.globalAlpha = 1;
    });
  }, [car]);

  useImperativeHandle(
    ref,
    () => ({
      roll: (front, rear) => {
        angles.current = { now: [front, rear], before: angles.current.now };
        draw();
      },
    }),
    [draw],
  );

  useEffect(() => {
    let gone = false;
    const near = new IntersectionObserver(
      ([entry]) => {
        if (!entry?.isIntersecting) return;
        near.disconnect();
        for (const end of ENDS) {
          const image = new Image();
          image.src = wheel(car.slug, end);
          image.decode().then(
            () => {
              if (gone) return;
              sheets.current[end] = image;
              draw();
            },
            () => undefined, // the wheel of the picture below stays
          );
        }
      },
      { rootMargin: "60% 100%" },
    );
    if (body.current) near.observe(body.current);
    return () => {
      gone = true;
      near.disconnect();
      sheets.current = {};
    };
  }, [car.slug, draw]);

  return (
    <>
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img ref={body} src={profile(car.slug)} alt={`${car.marca} ${car.nome}, de perfil`} fetchPriority={first ? "high" : "auto"} loading={first ? "eager" : "lazy"} />
      <canvas ref={canvas} width={WIDE} height={Math.round((WIDE * 952) / 2560)} aria-hidden />
    </>
  );
}
