"use client";

import { useEffect, useRef, useState } from "react";
import { clip, clipCover, clipSmall, type Car } from "@/lib/cars";
import { calm, narrow } from "./useTurn";

/** How long the last picture, the whole car, stays before the film starts again, in milliseconds. */
const REST = 8000;

/** The film of the car: its best angles. It starts by itself when it fills the screen, without sound.
 *  The page rests on it for most of a screen of scrolling and then goes on: nobody has to wait for the end. */
export function Clip({ car }: { car: Car }) {
  const video = useRef<HTMLVideoElement>(null);
  const glow = useRef<HTMLCanvasElement>(null);
  const bar = useRef<HTMLElement>(null);
  const stopped = useRef(false);
  const [state, setState] = useState<"stopped" | "playing" | "over">("stopped");

  useEffect(() => {
    const v = video.current;
    if (!v) return;
    stopped.current = calm();
    const seen = new IntersectionObserver(
      ([e]) => {
        const shown = e?.intersectionRatio ?? 0;
        if (shown >= 0.6) {
          if (!stopped.current && !v.ended) v.play().catch(() => undefined);
        } else if (shown < 0.15) {
          v.pause();
          if (shown === 0) {
            v.currentTime = 0;
            setState("stopped");
          }
        }
      },
      { threshold: [0, 0.15, 0.6] },
    );
    seen.observe(v);
    return () => seen.disconnect();
  }, []);

  useEffect(() => {
    if (state !== "over" || calm()) return;
    const again = setTimeout(() => video.current?.play().catch(() => undefined), REST);
    return () => clearTimeout(again);
  }, [state]);

  // On a phone the light of the film fills the rest of the screen, and a line says how far it is
  useEffect(() => {
    const v = video.current;
    if (!v || state !== "playing" || !narrow()) return;
    const g = glow.current?.getContext("2d");
    const paint = (): void => {
      g?.drawImage(v, 0, 0, g.canvas.width, g.canvas.height);
      bar.current?.style.setProperty("--p", String(v.currentTime / (v.duration || 1)));
    };
    paint();
    const timer = setInterval(paint, 80);
    return () => clearInterval(timer);
  }, [state]);

  /** The whole screen, lying down where the phone lets a page ask for it. */
  const whole = async (): Promise<void> => {
    const v = video.current as (HTMLVideoElement & { webkitEnterFullscreen?: () => void }) | null;
    if (!v) return;
    stopped.current = false;
    v.play().catch(() => undefined);
    if (!v.requestFullscreen) return v.webkitEnterFullscreen?.();
    try {
      await v.requestFullscreen();
      await (screen.orientation as ScreenOrientation & { lock?: (way: string) => Promise<void> }).lock?.("landscape");
    } catch {
      // the visitor turns the phone instead
    }
  };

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
        <canvas ref={glow} className="glow" width={32} height={18} aria-hidden />
        <h2>{car.nome}</h2>
        <video ref={video} poster={clipCover(car.slug)} muted playsInline preload="metadata" onPlay={() => setState("playing")} onPause={(e) => setState(e.currentTarget.ended ? "over" : "stopped")} onEnded={() => setState("over")} onClick={toggle}>
          <source media="(max-width: 959px)" src={clipSmall(car.slug)} type="video/mp4" />
          <source src={clip(car.slug)} type="video/mp4" />
        </video>
        <b ref={bar} aria-hidden />
        <button type="button" className="play" onClick={toggle} aria-label={{ playing: "Parar o vídeo", over: "Ver o vídeo outra vez", stopped: "Ver o vídeo" }[state]}>
          <svg viewBox="0 0 24 24" aria-hidden>
            {state === "over" ? <path d="M5 4v5h5M5.6 9a7.5 7.5 0 1 1-1 5" fill="none" /> : <path d={state === "playing" ? "M8 5v14M16 5v14" : "M8 5l11 7-11 7z"} />}
          </svg>
        </button>
        <button type="button" className="wide-film" onClick={whole}>
          <svg viewBox="0 0 24 24" aria-hidden>
            <path d="M4 9V4h5M20 15v5h-5M4 4l6 6M20 20l-6-6" fill="none" />
          </svg>
          Ecrã inteiro
        </button>
      </div>
    </section>
  );
}
