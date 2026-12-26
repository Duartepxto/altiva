"use client";

import { useEffect, useRef, useState } from "react";
import { clip, clipCover, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

/** The film of the car: its best angles, outside and inside. It starts by itself when it fills the screen, without sound.
 *  The page rests on it for most of a screen of scrolling and then goes on: nobody has to wait for the end. */
export function Clip({ car }: { car: Car }) {
  const video = useRef<HTMLVideoElement>(null);
  const stopped = useRef(false);
  const [playing, setPlaying] = useState(false);

  useEffect(() => {
    const v = video.current;
    if (!v) return;
    stopped.current = calm();
    const seen = new IntersectionObserver(
      ([e]) => {
        const shown = e?.intersectionRatio ?? 0;
        if (shown >= 0.6) {
          if (!stopped.current) v.play().catch(() => undefined);
        } else if (shown < 0.15) {
          v.pause();
          if (shown === 0) v.currentTime = 0;
        }
      },
      { threshold: [0, 0.15, 0.6] },
    );
    seen.observe(v);
    return () => seen.disconnect();
  }, []);

  const toggle = () => {
    const v = video.current;
    if (!v) return;
    stopped.current = !v.paused;
    if (v.paused) v.play().catch(() => undefined);
    else v.pause();
  };

  return (
    <section className="clip" aria-label={`Vídeo do ${car.nome}`}>
      <div className="pin">
        <video ref={video} src={clip(car.slug)} poster={clipCover(car.slug)} muted loop playsInline preload="metadata" onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)} onClick={toggle} />
        <button type="button" onClick={toggle} aria-label={playing ? "Parar o vídeo" : "Ver o vídeo"}>
          <svg viewBox="0 0 24 24" aria-hidden>
            <path d={playing ? "M8 5v14M16 5v14" : "M8 5l11 7-11 7z"} />
          </svg>
        </button>
      </div>
    </section>
  );
}
