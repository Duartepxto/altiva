import { drawing, type Car } from "@/lib/cars";

/**
 * The sheet is measured in millimetres of the real car, so everything on it has the same scale. The size of the four views and how far
 * the floor is from their lower edge come from blueprint.py.
 */
const SHEET = { wide: 9900, tall: 5920, edge: 110 };
const LONG = { x: 650, wide: 5400 };
const SHORT = { x: 6700, wide: 2700 };
const FLOOR = 120;
const VIEW = 1944;
const TOP = 2400;
const [SIDE_Y, ABOVE_Y, BACK_Y] = [300, 2950, 2840];
const [ground, middle, behind] = [SIDE_Y + VIEW - FLOOR, SHORT.x + SHORT.wide / 2, BACK_Y + VIEW - FLOOR];
const axis = ABOVE_Y + TOP / 2;
const STRIP = { y: 5370, tall: 400 };

const arrow = (x: number, y: number, dx: number, dy: number): string => `M${x} ${y}l${dx * 105 - dy * 21} ${dy * 105 + dx * 21}l${dy * 42} ${-dx * 42}z`;

/** A size with its two arrows; the thin lines go back to what is measured. */
function Across({ from, to, y, start, children }: { from: number; to: number; y: number; start: number; children: React.ReactNode }) {
  return (
    <g>
      <path className="thin" d={`M${from} ${start + 60}V${y + 50}M${to} ${start + 60}V${y + 50}M${from} ${y}H${to}`} />
      <path className="tip" d={arrow(from, y, 1, 0) + arrow(to, y, -1, 0)} />
      <text x={(from + to) / 2} y={y - 38}>
        {children}
      </text>
    </g>
  );
}

function Upright({ low, high, x, start, children }: { low: number; high: number; x: number; start: number; children: React.ReactNode }) {
  const half = (low + high) / 2;
  return (
    <g>
      <path className="thin" d={`M${start} ${low}H${x + 50}M${start} ${high}H${x + 50}M${x} ${low}V${high}`} />
      <path className="tip" d={arrow(x, low, 0, -1) + arrow(x, high, 0, 1)} />
      <text transform={`translate(${x - 38} ${half}) rotate(-90)`}>{children}</text>
    </g>
  );
}

/** The car as an engineer would draw it, with its sizes. The ones that no source gives are left out. */
export function Specs({ car }: { car: Car }) {
  const { comprimento, largura, altura, eixos, vias, livre, consolas, pneus, viragem, mala } = car.medidas;
  const at = (part: number): number => LONG.x + part * LONG.wide;
  const [nose, tail, frontAxle] = [at(car.desenho.nariz), at(car.desenho.cauda), at(car.desenho.roda)];
  const rearAxle = frontAxle - eixos;
  const [first, second] = [ground + 290, ground + 590];
  const facts = [
    pneus && ["Pneus da frente", pneus[0]],
    pneus && ["Pneus de trás", pneus[1]],
    livre && ["Distância ao chão", `${livre} mm`],
    viragem && ["Diâmetro de viragem", `${viragem.toLocaleString("pt-PT")} m`],
    mala && ["Bagageira", `${mala} litros`],
  ].filter((f): f is [string, string] => !!f);
  const [left, title, unit] = [SHEET.edge, 2350, 1500];
  const cell = (SHEET.wide - 2 * SHEET.edge - title - unit) / Math.max(1, facts.length);
  return (
    <section className="specs" id="medidas" aria-labelledby="medidas-titulo">
      <h2 id="medidas-titulo">Medidas</h2>
      <svg viewBox={`0 0 ${SHEET.wide} ${SHEET.tall}`} role="group" aria-label={`Desenho técnico do ${car.marca} ${car.nome}`}>
        <rect className="frame" x={SHEET.edge} y={SHEET.edge} width={SHEET.wide - 2 * SHEET.edge} height={SHEET.tall - 2 * SHEET.edge} />
        <path
          className="axis"
          d={`M${tail - 230} ${axis}H${nose + 230}M${middle} ${SIDE_Y + 60}V${ground + 130}M${middle} ${BACK_Y + 60}V${behind + 130}` + [frontAxle, rearAxle].map((x) => `M${x} ${ground - 800}V${ground + 60}M${x} ${axis - 1130}V${axis + 1130}`).join("")}
        />
        <image href={drawing(car.slug, "lado")} x={LONG.x} y={SIDE_Y} width={LONG.wide} height={VIEW} aria-label="De lado" />
        <image href={drawing(car.slug, "frente")} x={SHORT.x} y={SIDE_Y} width={SHORT.wide} height={VIEW} aria-label="De frente" />
        <image href={drawing(car.slug, "cima")} x={LONG.x} y={ABOVE_Y} width={LONG.wide} height={TOP} aria-label="De cima" />
        <image href={drawing(car.slug, "tras")} x={SHORT.x} y={BACK_Y} width={SHORT.wide} height={VIEW} aria-label="De trás" />
        <path className="thin" d={`M${tail - 150} ${ground}H${nose + 150}M${middle - 1250} ${ground}H${middle + 1250}M${middle - 1250} ${behind}H${middle + 1250}`} />

        <Across from={rearAxle} to={frontAxle} y={first} start={ground}>
          {eixos} entre eixos
        </Across>
        {consolas && (
          <>
            <Across from={frontAxle} to={frontAxle + consolas[0]} y={first} start={ground}>
              {consolas[0]}
            </Across>
            <Across from={rearAxle - consolas[1]} to={rearAxle} y={first} start={ground}>
              {consolas[1]}
            </Across>
          </>
        )}
        {comprimento && (
          <Across from={tail} to={nose} y={second} start={ground}>
            {comprimento} de comprimento
          </Across>
        )}
        {vias && (
          <>
            <Across from={middle - vias[0] / 2} to={middle + vias[0] / 2} y={first} start={ground}>
              {vias[0]} entre rodas
            </Across>
            <Across from={middle - vias[1] / 2} to={middle + vias[1] / 2} y={behind + 290} start={behind}>
              {vias[1]} entre rodas
            </Across>
          </>
        )}
        <Across from={middle - largura / 2} to={middle + largura / 2} y={second} start={ground}>
          {largura} de largura
        </Across>
        {altura && (
          <Upright low={ground} high={ground - altura} x={middle + 1420} start={middle + 640}>
            {altura} de altura
          </Upright>
        )}

        <g className="strip">
          <path className="frame" d={`M${left} ${STRIP.y}H${SHEET.wide - left}` + [title, ...facts.map((_, i) => title + cell * (i + 1))].map((x) => `M${left + x} ${STRIP.y}v${SHEET.tall - left - STRIP.y}`).join("")} />
          <text className="car" x={left + 90} y={STRIP.y + 205}>
            {car.marca} {car.nome}
          </text>
          <text x={left + 90} y={STRIP.y + 350}>
            {car.versao.split(",").slice(0, 2).join(",")}
          </text>
          {facts.map(([label, value], i) => (
            <g key={label}>
              <text x={left + title + cell * i + 80} y={STRIP.y + 150}>
                {label}
              </text>
              <text className="value" x={left + title + cell * i + 80} y={STRIP.y + 325}>
                {value}
              </text>
            </g>
          ))}
          <text x={SHEET.wide - left - unit + 80} y={STRIP.y + 150}>
            Cotas
          </text>
          <text className="value" x={SHEET.wide - left - unit + 80} y={STRIP.y + 325}>
            em milímetros
          </text>
        </g>
      </svg>
    </section>
  );
}
