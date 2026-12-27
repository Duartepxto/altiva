"use client";

import { useEffect, useRef, useState } from "react";
import { AIR, tunnel, type Car } from "@/lib/cars";
import { calm } from "./useTurn";

const PUFFS = 26000;
/** The turbulence repeats after this many lives of a puff, far too late for anybody to notice. */
const LIVES = 16;

/**
 * The smoke is thousands of small puffs. Each leaves a nozzle, follows its line of air round the car (airflow.py) and is
 * thrown about more and more on the way; then it starts again. They are born one after the other, so it never ends.
 */
const PUFF = `#version 300 es
precision highp float;
uniform sampler2D paths; uniform float gone; uniform float force; uniform float size;
out float strength; out vec2 turn; out vec2 way; out float blur;
const int COUNT = ${AIR.nozzles.length};
const float NOZZLE[COUNT] = float[](${AIR.nozzles.map((n) => n.toFixed(3)).join(", ")});
const float LIFE = ${AIR.longest.toFixed(1)}, ROUND = LIFE * ${LIVES.toFixed(1)}, PI = 3.14159265;
const float WIDE = ${AIR.wide.toFixed(2)}, HIGH = WIDE * 9. / 16., FLOOR = ${AIR.floor.toFixed(4)};
float hash(float n) { return fract(sin(n) * 43758.5453); }
vec4 chance(float n) { return vec4(hash(n * .713 + 1.7), hash(n * 1.31 + 4.1), hash(n * .377 + 9.2), hash(n * 2.17 + 2.9)); }
/** Slow waves in the stream, by when the puff was born: neighbours sway together. */
float sway(float born, float k, float own) {
  float a = 2. * PI * born / ROUND;
  return sin(a * floor(k * 41.) + own) * .5 + sin(a * floor(k * 97.) + own * 2.3) * .3 + sin(a * floor(k * 211.) + own * 3.1) * .2;
}
void main() {
  float n = float(gl_VertexID), line = mod(n, float(COUNT));
  vec4 c = chance(n), e = chance(n + 31337.);
  float age = fract(gone / LIFE + (n + c.x) / ${PUFFS.toFixed(1)}) * LIFE;
  float born = mod(gone - age, ROUND);
  // Square root of a logarithm: most puffs keep to the middle of their stream
  float out_ = sqrt(-2. * log(max(c.y, 1e-3))) * cos(2. * PI * c.z), side = sqrt(-2. * log(max(e.y, 1e-3))) * cos(2. * PI * e.z);
  float height = NOZZLE[int(line)];
  vec2 at = vec2(age / LIFE, height / ${AIR.top.toFixed(2)});
  vec4 here = texture(paths, at);
  float stir = here.z, wild = mix(.7, 1.35, force);
  float low = line < .5 ? .35 : 1.;
  float broad = (.013 + .0030 * age * wild) * low;
  // Off its line of air, so it still goes round the car with the air beside it
  height += low * out_ * broad + low * sway(born, 1., line * 1.7) * .0040 * age * wild;
  at.y = clamp(height, .006, ${(AIR.top - 0.01).toFixed(2)}) / ${AIR.top.toFixed(2)};
  here = texture(paths, at);
  stir = max(stir, here.z);
  vec2 p = vec2((here.x * 2. - .5) * WIDE, here.y * ${AIR.most.toFixed(1)});
  // Rolling eddies, which grow where the air is stirred up
  float roll = 2. * PI * e.x + sign(e.w - .5) * age * 3.;
  float loose = stir * wild * smoothstep(1.5, 6., age);
  p += vec2(cos(roll), sin(roll)) * (.003 + .10 * loose * loose) * sqrt(c.w);
  p.y += loose * (.16 * sway(born, 2.3, line * 4. + 1.) + .07 * out_);
  p.x += side * (.015 + .10 * loose);
  // Part of the smoke is drawn into the dead air behind the car
  float drawn = step(.55, c.w) * smoothstep(5.0, 7.5, age) * stir;
  p.y -= drawn * (line < .5 ? -.38 : .42) * e.x;
  p.y = max(p.y, .012 + .03 * e.y);
  float r = (.026 + .0030 * age * wild + .060 * loose) * (.6 + .8 * e.w) * (line < .5 ? .75 : 1.);
  gl_Position = vec4(p.x / WIDE * 2. - 1., (p.y / HIGH + FLOOR) * 2. - 1., 0., 1.);
  // Where the air is squeezed, over the roof, the streams get thinner
  vec4 beside = texture(paths, at + vec2(0., .04 / ${AIR.top.toFixed(2)}));
  float squeezed = clamp(length(vec2((beside.x - here.x) * 2. * WIDE, (beside.y - here.y) * ${AIR.most.toFixed(1)})) / .04, .42, 1.15);
  r *= mix(squeezed, 1., loose);
  // Drawn out along the stream, as a camera sees it: the faster, the longer
  vec4 later = texture(paths, at + vec2(.012, 0.));
  way = normalize(vec2((later.x - here.x) * 2. * WIDE, (later.y - here.y) * ${AIR.most.toFixed(1)}) + vec2(-1e-5, 0.));
  blur = mix(mix(2.6, 5.2, force), 1.25, smoothstep(.15, .85, loose));
  gl_PointSize = 2. * r * blur / WIDE * size;
  float spread = .034 / max(r, .02);
  strength = pow(spread, 1.7) / blur * 1.15 * mix(1., .16, smoothstep(5.2, 10.5, age + e.w)) * smoothstep(0., .05, age) * smoothstep(LIFE, LIFE - 1., age) * (.55 + .9 * c.w) * (line < .5 ? .7 : 1.);
  turn = vec2(cos(roll), sin(roll)) * (1. + e.y);
}`;
const BLOT = `#version 300 es
precision highp float;
in float strength; in vec2 turn; in vec2 way; in float blur; out vec4 color;
void main() {
  vec2 p = vec2(gl_PointCoord.x * 2. - 1., 1. - gl_PointCoord.y * 2.);
  p = vec2(dot(p, way), dot(p, vec2(-way.y, way.x)) * blur);
  float d = 1. - dot(p, p);
  if (d <= 0.) discard;
  vec2 q = mat2(turn.x, turn.y, -turn.y, turn.x) * p * 3.2;
  float lumps = .5 + .5 * sin(q.x + 1.3 * sin(q.y * 1.4)) * sin(q.y * 1.1 + 1.1 * sin(q.x * 1.7));
  color = vec4(d * d * strength * (.7 + .6 * lumps));
}`;
const FLAT = "#version 300 es\nin vec2 p; out vec2 at; void main() { at = p * .5 + .5; gl_Position = vec4(p, 0., 1.); }";
/** Lights the smoke from above, hides what is behind the car and mirrors it in the floor. */
const LIGHT = `#version 300 es
precision highp float;
in vec2 at; out vec4 color;
uniform sampler2D smoke; uniform sampler2D car;
const float FLOOR = ${AIR.floor.toFixed(4)}, SEEN = .85;
float hidden(vec2 p) { return texture(car, vec2(p.x, 1. - p.y)).r; }
vec4 lit(vec2 p) {
  float d = texture(smoke, p).r;
  float over = 0.;
  for (float i = 1.; i < 6.; i++) over += texture(smoke, p + vec2(.0008, .0032) * i).r * .16;
  float light = exp(-over * .8);
  vec3 tone = mix(vec3(.60, .66, .72), vec3(.96, .985, 1.), light);
  float a = 1. - exp(-d * SEEN);
  return vec4(tone * a, a);
}
void main() {
  float edge = smoothstep(0., .16, at.x);
  if (at.y >= FLOOR) color = lit(at) * (1. - hidden(at)) * edge * smoothstep(FLOOR - .001, FLOOR + mix(.05, .006, smoothstep(.2, .34, at.x)), at.y);
  else {
    vec2 up = vec2(at.x, 2. * FLOOR - at.y);
    color = lit(up) * (1. - hidden(up)) * (1. - hidden(at)) * .2 * exp((at.y - FLOOR) * 8.) * edge;
  }
}`;

const SLOWEST = 50;
/** Metres a second on the screen: the real air would cross the picture before anybody saw it. */
const pace = (speed: number, most: number): number => 0.35 + 2.1 * (speed / most);
const ROUND = AIR.longest * LIVES;

/** The car in the wind tunnel: the visitor sets the speed and the smoke shows the way of the air. */
export function Tunnel({ car, most }: { car: Car; most: number }) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const [speed, setSpeed] = useState(140);
  const wanted = useRef(speed);
  const again = useRef<() => void>(() => undefined);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    wanted.current = speed;
    again.current();
  }, [speed]);

  useEffect(() => {
    const el = canvas.current;
    const gl = el?.getContext("webgl2", { antialias: false, premultipliedAlpha: true });
    if (!el || !gl) return;
    if (!gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("EXT_color_buffer_half_float")) return;
    gl.getExtension("EXT_float_blend");
    const build = (vertex: string, fragment: string): WebGLProgram => {
      const program = gl.createProgram();
      for (const [kind, text] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]] as const) {
        const shader = gl.createShader(kind);
        if (!shader) continue;
        gl.shaderSource(shader, text);
        gl.compileShader(shader);
        gl.attachShader(program, shader);
      }
      gl.bindAttribLocation(program, 0, "p");
      gl.linkProgram(program);
      if (!gl.getProgramParameter(program, gl.LINK_STATUS) && !gl.isContextLost()) console.error(gl.getProgramInfoLog(program));
      return program;
    };
    const puffs = build(PUFF, BLOT);
    const light = build(FLAT, LIGHT);
    const [goneAt, forceAt, sizeAt] = ["gone", "force", "size"].map((n) => gl.getUniformLocation(puffs, n));
    gl.useProgram(light);
    gl.uniform1i(gl.getUniformLocation(light, "car"), 1);
    gl.uniform1i(gl.getUniformLocation(light, "smoke"), 2);
    const none = gl.createVertexArray();
    const corners = gl.createVertexArray();
    gl.bindVertexArray(corners);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0);
    gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const thick = gl.createTexture();
    const aside = gl.createFramebuffer();

    const still = calm();
    let now = wanted.current;
    let gone = 0;
    let loaded = false;
    let seen = false;
    let frame = 0;
    let before = 0;
    const draw = (time: number): void => {
      frame = 0;
      if (!loaded || !seen) return;
      const passed = Math.min(50, time - before);
      before = time;
      now = still ? wanted.current : now + (wanted.current - now) * (1 - Math.exp(-passed / 500)); // the fan takes a moment
      if (!still) gone = (gone + (pace(now, most) * passed) / 1000) % ROUND;
      const w = Math.min(1920, Math.round(el.clientWidth * devicePixelRatio));
      const h = Math.round((w * 9) / 16);
      if (el.width !== w || el.height !== h) {
        el.width = w;
        el.height = h;
        gl.viewport(0, 0, w, h);
        gl.activeTexture(gl.TEXTURE2);
        gl.bindTexture(gl.TEXTURE_2D, thick);
        for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE);
        for (const size of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, size, gl.LINEAR);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null);
        gl.bindFramebuffer(gl.FRAMEBUFFER, aside);
        gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, thick, 0);
      }
      // First how much smoke there is everywhere, then the light on it
      gl.bindFramebuffer(gl.FRAMEBUFFER, aside);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(puffs);
      gl.uniform1f(goneAt ?? null, gone);
      gl.uniform1f(forceAt ?? null, now / most);
      gl.uniform1f(sizeAt ?? null, w);
      gl.enable(gl.BLEND);
      gl.blendFunc(gl.ONE, gl.ONE);
      gl.bindVertexArray(none);
      gl.drawArrays(gl.POINTS, 0, PUFFS);
      gl.disable(gl.BLEND);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);
      gl.useProgram(light);
      gl.bindVertexArray(corners);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      if (!still) wake();
    };
    const wake = (): void => {
      if (!frame) frame = requestAnimationFrame(draw);
    };
    again.current = wake;

    const texture = (unit: number): void => {
      gl.activeTexture(gl.TEXTURE0 + unit);
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      for (const side of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, side, gl.CLAMP_TO_EDGE);
      for (const size of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, size, gl.LINEAR);
    };
    let left = false;
    const load = async (): Promise<void> => {
      const shape = new Image();
      shape.src = tunnel(car.slug, "carro.webp");
      const [answer] = await Promise.all([fetch(tunnel(car.slug, "ar.bin")), shape.decode()]);
      if (!answer.ok) return;
      const bytes = new DataView(await answer.arrayBuffer());
      if (left) return;
      const values = new Float32Array(AIR.columns * AIR.rows * 4);
      for (let i = 0; i < AIR.columns * AIR.rows; i++) for (let k = 0; k < 4; k++) values[i * 4 + k] = bytes.getUint16((i * 4 + k) * 2, true) / 65535;
      texture(0);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, AIR.columns, AIR.rows, 0, gl.RGBA, gl.FLOAT, values);
      texture(1);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, shape);
      loaded = true;
      setReady(true);
      wake();
    };
    const near = new IntersectionObserver(
      ([e]) => {
        if (!e?.isIntersecting) return;
        near.disconnect();
        load().catch(() => undefined); // without the air there is still the car
      },
      { rootMargin: "120% 0px" },
    );
    near.observe(el);
    const visible = new IntersectionObserver(([e]) => {
      seen = !!e?.isIntersecting;
      wake();
    });
    visible.observe(el);
    window.addEventListener("resize", wake);
    return () => {
      left = true;
      again.current = () => undefined;
      cancelAnimationFrame(frame);
      near.disconnect();
      visible.disconnect();
      window.removeEventListener("resize", wake);
    };
  }, [car, most]);

  return (
    <section className="tunnel" id="tunel" data-ready={ready} aria-labelledby="tunel-titulo">
      <div className="hall">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={tunnel(car.slug, "fundo.webp")} alt={`${car.marca} ${car.nome} de lado, num túnel de vento`} loading="lazy" />
        <canvas ref={canvas} aria-hidden />
      </div>
      <h2 id="tunel-titulo">Túnel de vento</h2>
      <label>
        <span>Velocidade do ar</span>
        <output>{speed} km/h</output>
        <input type="range" min={SLOWEST} max={most} value={speed} aria-valuetext={`${speed} km/h`} style={{ "--at": `${((speed - SLOWEST) / (most - SLOWEST)) * 100}%` } as React.CSSProperties} onChange={(e) => setSpeed(e.target.valueAsNumber)} />
      </label>
      <p>Em câmara lenta. É uma aproximação visual, sem valores de aerodinâmica.</p>
    </section>
  );
}
