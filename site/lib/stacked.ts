/** A film, and how far to the side it is drawn, in picture widths. */
export interface Parked {
  video: HTMLVideoElement;
  shift: number;
}

/** Draws films that have the car on black above and, below it, how solid every point is. This is how a see-through film plays on an iPhone. */
export interface Stacked {
  /** Keeps the picture a film shows now. */
  take: (video: HTMLVideoElement) => void;
  /** Draws the pictures that were kept. */
  draw: (cars: Parked[]) => void;
  free: () => void;
}

const VERTEX = "attribute vec2 p; uniform float shift; varying vec2 v; void main() { v = vec2(p.x, 1. - p.y); gl_Position = vec4(p * 2. - 1. + vec2(shift * 2., 0.), 0., 1.); }";
// Half a point away from the seam, so that the foot of the picture does not mix with the top of the mask
const FRAGMENT = `precision mediump float; varying vec2 v; uniform sampler2D film;
void main() {
  float y = clamp(v.y, .002, .998) * .5;
  float a = clamp((texture2D(film, vec2(v.x, y + .5)).r - .02) / .96, 0., 1.);
  gl_FragColor = vec4(min(texture2D(film, vec2(v.x, y)).rgb, vec3(a)), a);
}`;

/** Null when the browser cannot do it. */
export function stacked(canvas: HTMLCanvasElement): Stacked | null {
  const g = canvas.getContext("webgl", { premultipliedAlpha: true, alpha: true });
  const program = g?.createProgram();
  if (!g || !program) return null;
  for (const [kind, source] of [[g.VERTEX_SHADER, VERTEX], [g.FRAGMENT_SHADER, FRAGMENT]] as const) {
    const shader = g.createShader(kind);
    if (!shader) return null;
    g.shaderSource(shader, source);
    g.compileShader(shader);
    g.attachShader(program, shader);
  }
  g.linkProgram(program);
  if (!g.getProgramParameter(program, g.LINK_STATUS)) return null;
  g.useProgram(program);
  g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer());
  g.bufferData(g.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), g.STATIC_DRAW);
  const p = g.getAttribLocation(program, "p");
  g.enableVertexAttribArray(p);
  g.vertexAttribPointer(p, 2, g.FLOAT, false, 0, 0);
  const shift = g.getUniformLocation(program, "shift");
  const kept = new Map<HTMLVideoElement, WebGLTexture>();
  const room = (video: HTMLVideoElement): void => {
    const texture = g.createTexture();
    g.bindTexture(g.TEXTURE_2D, texture);
    for (const wrap of [g.TEXTURE_WRAP_S, g.TEXTURE_WRAP_T]) g.texParameteri(g.TEXTURE_2D, wrap, g.CLAMP_TO_EDGE);
    for (const size of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(g.TEXTURE_2D, size, g.LINEAR);
    kept.set(video, texture);
  };
  g.enable(g.BLEND);
  g.blendFunc(g.ONE, g.ONE_MINUS_SRC_ALPHA);
  return {
    take: (video) => {
      if (!kept.has(video)) room(video);
      g.bindTexture(g.TEXTURE_2D, kept.get(video)!);
      g.texImage2D(g.TEXTURE_2D, 0, g.RGBA, g.RGBA, g.UNSIGNED_BYTE, video);
    },
    draw: (cars) => {
      g.clear(g.COLOR_BUFFER_BIT);
      for (const { video: v, shift: by } of cars) {
        const texture = kept.get(v);
        if (!texture) continue;
        g.bindTexture(g.TEXTURE_2D, texture);
        g.uniform1f(shift, by);
        g.drawArrays(g.TRIANGLE_STRIP, 0, 4);
      }
    },
    free: () => {
      kept.forEach((t) => g.deleteTexture(t));
      kept.clear();
    },
  };
}
