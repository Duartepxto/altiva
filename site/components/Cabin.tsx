"use client";

import { useEffect, useRef, useState } from "react";
import { allRound, SEEN, type Car } from "@/lib/cars";
import { within } from "@/lib/look";
import { calm } from "./useTurn";

const VERTEX = "#version 300 es\nin vec2 p; out vec2 at; void main() { at = p; gl_Position = vec4(p, 0., 1.); }";
/** Every point of the window is a direction, and every direction a point of a picture that would go all round, of which we have a part. */
const FRAGMENT = `#version 300 es
precision highp float;
in vec2 at; out vec4 color;
uniform sampler2D view; uniform vec2 look; uniform vec2 open; uniform vec4 seen;
const float PI = 3.14159265;
void main() {
  vec3 d = normalize(vec3(at * open, -1.));
  float c = cos(look.y), s = sin(look.y);
  d = vec3(d.x, d.y * c - d.z * s, d.y * s + d.z * c);
  float across = atan(d.x, -d.z) + look.x;
  vec2 at = vec2(across / (2. * PI) + .5, acos(clamp(d.y, -1., 1.)) / PI);
  color = texture(view, (at - seen.xy) / (seen.zw - seen.xy), -.5);
}`;
const [WIDE, NEAR] = [64, 30].map((d) => Math.tan((d * Math.PI) / 360)) as [number, number]; // degrees from top to bottom of the window

/** The visitor sits at the wheel, looks round by dragging and leans forward with a double click. */
export function Cabin({ car }: { car: Car }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [touched, setTouched] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const el = canvas.current;
    const gl = el?.getContext("webgl2", { antialias: false });
    if (!el || !gl) return;
    const program = gl.createProgram();
    for (const [kind, text] of [[gl.VERTEX_SHADER, VERTEX], [gl.FRAGMENT_SHADER, FRAGMENT]] as const) {
      const shader = gl.createShader(kind);
      if (!shader) return;
      gl.shaderSource(shader, text);
      gl.compileShader(shader);
      gl.attachShader(program, shader);
    }
    gl.linkProgram(program);
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(gl.getAttribLocation(program, "p"), 2, gl.FLOAT, false, 0, 0);
    const look = gl.getUniformLocation(program, "look");
    const open = gl.getUniformLocation(program, "open");

    const seenAt = gl.getUniformLocation(program, "seen");
    let reach = SEEN.right - 0.5;

    const now = { x: 0, y: -0.24, open: WIDE }; // ahead, over the wheel
    const goal = { ...now };
    const middle = car.volanteDireita ? -1 : 1; // which side the rest of the cabin is on
    let loaded = false;
    let own = !calm(); // until the visitor takes over it looks round slowly by itself
    let seen = false;
    let frame = 0;
    let before = 0;
    let idle = 0;

    const draw = (time: number): void => {
      frame = 0;
      if (!loaded || !seen) return;
      const passed = Math.min(50, time - before);
      before = time;
      const shape = el.clientWidth / el.clientHeight;
      if (own) goal.x = middle * (0.3 - 0.3 * Math.cos((idle += passed) * 0.00022));
      Object.assign(goal, within(goal, goal.open, shape, reach));
      const pull = 1 - Math.exp(-passed / 90);
      now.x += (goal.x - now.x) * pull;
      now.y += (goal.y - now.y) * pull;
      now.open += (goal.open - now.open) * pull;
      Object.assign(now, within(now, now.open, shape, reach));
      const [w, h] = [el.clientWidth * Math.min(2, devicePixelRatio), el.clientHeight * Math.min(2, devicePixelRatio)].map(Math.round) as [number, number];
      if (el.width !== w || el.height !== h) {
        el.width = w;
        el.height = h;
        gl.viewport(0, 0, w, h);
      }
      gl.uniform2f(look, now.x, now.y);
      gl.uniform2f(open, (now.open * w) / h, now.open);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (own || Math.abs(goal.x - now.x) + Math.abs(goal.y - now.y) + Math.abs(goal.open - now.open) > 0.0003) wake();
    };
    const wake = (): void => {
      if (!frame) frame = requestAnimationFrame(draw);
    };

    const image = new Image();
    let gone = false;
    const near = new IntersectionObserver(
      ([e]) => {
        if (!e?.isIntersecting) return;
        near.disconnect();
        image.src = allRound(car.slug);
        image.decode().then(
          () => {
            if (gone) return;
            // Not every car shows as much of what is behind: the shape of the picture tells
            reach = ((image.naturalWidth / image.naturalHeight) * (SEEN.bottom - SEEN.top)) / 4;
            gl.uniform4f(seenAt, 0.5 - reach, SEEN.top, 0.5 + reach, SEEN.bottom);
            const most = gl.getParameter(gl.MAX_TEXTURE_SIZE) as number;
            let source: TexImageSource = image;
            if (image.naturalWidth > most) {
              const small = document.createElement("canvas");
              small.width = most;
              small.height = Math.round((most * image.naturalHeight) / image.naturalWidth);
              small.getContext("2d")?.drawImage(image, 0, 0, small.width, small.height);
              source = small;
            }
            gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
            gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
            gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, source);
            gl.generateMipmap(gl.TEXTURE_2D);
            loaded = true;
            setReady(true);
            wake();
          },
          () => undefined,
        );
      },
      { rootMargin: "120% 0px" },
    );
    near.observe(el);
    const visible = new IntersectionObserver(([e]) => {
      seen = !!e?.isIntersecting;
      wake();
    });
    visible.observe(el);

    const turn = (x: number, y: number): void => {
      own = false;
      setTouched(true);
      goal.x += x;
      goal.y += y;
      wake();
    };
    let held: { x: number; y: number } | null = null;
    const down = (e: PointerEvent): void => {
      held = { x: e.clientX, y: e.clientY };
      el.setPointerCapture(e.pointerId);
    };
    const move = (e: PointerEvent): void => {
      if (!held) return;
      const each = (2 * goal.open) / el.clientHeight;
      turn((held.x - e.clientX) * each, (e.clientY - held.y) * each);
      held = { x: e.clientX, y: e.clientY };
    };
    const up = (): void => {
      held = null;
    };
    const lean = (): void => {
      goal.open = goal.open === WIDE ? NEAR : WIDE;
      turn(0, 0);
    };
    const key = (e: KeyboardEvent): void => {
      if (e.key === "Enter") return lean();
      const way = { ArrowLeft: [-0.25, 0], ArrowRight: [0.25, 0], ArrowUp: [0, 0.18], ArrowDown: [0, -0.18] }[e.key];
      if (!way) return;
      e.preventDefault();
      turn(way[0]!, way[1]!);
    };
    el.addEventListener("pointerdown", down);
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerup", up);
    el.addEventListener("pointercancel", up);
    el.addEventListener("dblclick", lean);
    el.addEventListener("keydown", key);
    window.addEventListener("resize", wake);
    return () => {
      gone = true;
      cancelAnimationFrame(frame);
      near.disconnect();
      visible.disconnect();
      el.removeEventListener("pointerdown", down);
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerup", up);
      el.removeEventListener("pointercancel", up);
      el.removeEventListener("dblclick", lean);
      el.removeEventListener("keydown", key);
      window.removeEventListener("resize", wake);
    };
  }, [car]);

  return (
    <section className="cabin" id="interior" data-ready={ready} aria-labelledby="interior-titulo">
      <canvas ref={canvas} tabIndex={0} role="img" aria-label={`Interior do ${car.marca} ${car.nome}. Usa as setas para olhar à volta e Enter para aproximar.`} />
      <div data-off={touched}>
        <h2 id="interior-titulo">Interior</h2>
        <p>Arrasta para olhar à volta. Dois cliques, ou dois toques, aproximam.</p>
      </div>
    </section>
  );
}
