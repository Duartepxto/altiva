/** A visit to the stand. It only exists in the browser of the visitor: this is a portfolio project. */
export interface Visit {
  /** As in 2026-12-28. */
  dia: string;
  hora: string;
}

export const HOURS = ["10:00", "11:30", "14:30", "16:00", "17:30"] as const;
export const visitKey = (slug: string): string => `altiva-visita-${slug}`;

const written = (d: Date): string => [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, "0")).join("-");

/** The next days that are not a Sunday, from tomorrow on. */
export function visitDays(now: Date, many = 10): string[] {
  const days: string[] = [];
  for (let i = 1; days.length < many; i++) {
    const d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + i);
    if (d.getDay() !== 0) days.push(written(d));
  }
  return days;
}

/** What was saved, if it still makes sense. */
export function savedVisit(text: string | null, now: Date): Visit | undefined {
  try {
    const v: unknown = JSON.parse(text ?? "null");
    if (!v || typeof v !== "object" || !("dia" in v) || !("hora" in v)) return undefined;
    const { dia, hora } = v;
    if (typeof dia !== "string" || !/^\d{4}-\d\d-\d\d$/.test(dia) || dia < written(now)) return undefined;
    return typeof hora === "string" && (HOURS as readonly string[]).includes(hora) ? { dia, hora } : undefined;
  } catch {
    return undefined;
  }
}

/** The parts of a day as they are read: weekday, day and month. */
export function dayParts(dia: string): { semana: string; numero: string; mes: string } {
  const d = new Date(`${dia}T12:00`);
  const say = (o: Intl.DateTimeFormatOptions): string => d.toLocaleDateString("pt-PT", o).replace(".", "");
  return { semana: say({ weekday: "long" }), numero: String(d.getDate()), mes: say({ month: "long" }) };
}
