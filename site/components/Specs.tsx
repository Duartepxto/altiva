import { front, side, type Car } from "@/lib/cars";

const DRAWN = { wide: 5.4, tall: 5.4 * 0.36, floor: 0.12, front: 2.7 }; // metres in the drawings (views.py)

/** The size of the car on a drawing of it, both views at the same scale. */
export function Specs({ car }: { car: Car }) {
  const { comprimento, largura, altura, eixos } = car.medidas;
  const { nariz, cauda, roda } = car.desenho;
  const at = (n: number): string => `${(n * 100).toFixed(3)}%`;
  const up = (mm: number): string => at((mm / 1000 + DRAWN.floor) / DRAWN.tall);
  return (
    <section className="specs" id="medidas" aria-labelledby="medidas-titulo">
      <h2 id="medidas-titulo">Medidas</h2>
      <div className="drawing">
        <div>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={side(car.slug)} alt={`Desenho do ${car.nome} de lado`} loading="lazy" />
          <p className="measure low" style={{ left: at(roda - eixos / 1000 / DRAWN.wide), right: at(1 - roda) }}>
            <span>{eixos} mm entre eixos</span>
          </p>
          {comprimento && (
            <p className="measure lower" style={{ left: at(cauda), right: at(1 - nariz) }}>
              <span>{comprimento} mm de comprimento</span>
            </p>
          )}
        </div>
        <div>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={front(car.slug)} alt={`Desenho do ${car.nome} de frente`} loading="lazy" />
          <p className="measure low" style={{ left: at(0.5 - largura / 2000 / DRAWN.front), right: at(0.5 - largura / 2000 / DRAWN.front) }}>
            <span>{largura} mm de largura</span>
          </p>
          {altura && (
            <p className="measure tall" style={{ bottom: at(DRAWN.floor / DRAWN.tall), height: `calc(${up(altura)} - ${at(DRAWN.floor / DRAWN.tall)})` }}>
              <span>{altura} mm de altura</span>
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
