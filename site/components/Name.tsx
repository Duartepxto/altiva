import type { Car } from "@/lib/cars";

/** Names with few letters use the wide cut of the font, so they fill the wall like the long ones. */
const cut = (text: string) => (text.length < 3 ? 125 : 62);

/** Width of a letter in thousandths of its size, close enough for the picture frame; the text is then fitted to it. */
const WIDTHS: Record<string, number> = { "GT3 RS": 2500, "296 GT3": 2820, "M2 CS": 2183, "NSX-R": 2201, M2: 1931, S2000: 2164, ACCORD: 3073 };

/** The short name of a car in huge flat letters, standing still behind it. */
export function Name({ car }: { car: Car }) {
  const width = WIDTHS[car.letras] ?? car.letras.length * 450;
  return (
    <svg className="name" viewBox={`0 0 ${width} 712`} preserveAspectRatio="xMidYMax meet" aria-hidden>
      <text x={0} y={700} textLength={width} lengthAdjust="spacingAndGlyphs" style={{ fontStretch: `${cut(car.letras)}%` }}>
        {car.letras}
      </text>
    </svg>
  );
}
