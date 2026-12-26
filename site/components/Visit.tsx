"use client";

import { useEffect, useRef, useState } from "react";
import type { Car } from "@/lib/cars";
import { dayParts, HOURS, savedVisit, visitDays, visitKey, type Visit as Booked } from "@/lib/visit";
import { Icon } from "./Icon";

const ID = "visita";

export function VisitButton({ dark = false }: { dark?: boolean }) {
  return (
    <button type="button" className={dark ? "button dark" : "button"} onClick={() => (document.getElementById(ID) as HTMLDialogElement | null)?.showModal()}>
      Marcar visita
    </button>
  );
}

/** Choosing a day and an hour to see the car. Nothing is sent: it stays in this browser, and the page says so. */
export function Visit({ car }: { car: Car }) {
  const sheet = useRef<HTMLDialogElement>(null);
  const [days, setDays] = useState<string[]>([]);
  const [day, setDay] = useState<string>();
  const [hour, setHour] = useState<string>();
  const [booked, setBooked] = useState<Booked>();
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const now = new Date(); // the page was built on another day
    setDays(visitDays(now));
    try {
      setBooked(savedVisit(localStorage.getItem(visitKey(car.slug)), now));
    } catch {
      // a browser that keeps nothing: the visitor can still choose
    }
  }, [car.slug]);

  const keep = (visit?: Booked): void => {
    try {
      if (visit) localStorage.setItem(visitKey(car.slug), JSON.stringify(visit));
      else localStorage.removeItem(visitKey(car.slug));
      setBooked(visit);
      setFailed(false);
    } catch {
      setFailed(true);
    }
  };
  const when = booked && dayParts(booked.dia);

  return (
    <dialog ref={sheet} id={ID} className="sheet visit" aria-labelledby="visita-titulo" onClick={(e) => e.target === e.currentTarget && sheet.current?.close()}>
      <div>
        <button type="button" className="round" aria-label="Fechar" onClick={() => sheet.current?.close()}>
          <Icon name="close" />
        </button>
        <h2 id="visita-titulo">{booked ? "Visita marcada" : `Ver o ${car.nome}`}</h2>
        {booked && when ? (
          <>
            <p className="when">
              {when.semana}, {when.numero} de {when.mes}, às {booked.hora}
            </p>
            <button type="button" className="link" onClick={() => keep()}>
              Desmarcar
            </button>
          </>
        ) : (
          <>
            <h3 id="visita-dia">Dia</h3>
            <div className="days" role="group" aria-labelledby="visita-dia">
              {days.map((d) => {
                const p = dayParts(d);
                return (
                  <button type="button" key={d} aria-pressed={d === day} aria-label={`${p.semana}, ${p.numero} de ${p.mes}`} onClick={() => setDay(d)}>
                    <small>{p.semana.slice(0, 3)}</small>
                    <b>{p.numero}</b>
                    <small>{p.mes.slice(0, 3)}</small>
                  </button>
                );
              })}
            </div>
            <h3 id="visita-hora">Hora</h3>
            <div className="hours" role="group" aria-labelledby="visita-hora">
              {HOURS.map((h) => (
                <button type="button" key={h} aria-pressed={h === hour} onClick={() => setHour(h)}>
                  {h}
                </button>
              ))}
            </div>
            <button type="button" className="button dark" disabled={!day || !hour} onClick={() => day && hour && keep({ dia: day, hora: hour })}>
              Marcar visita
            </button>
          </>
        )}
        <output>{failed && "Este navegador não deixa guardar a visita."}</output>
        <p className="fine">Este stand é um projeto de portfólio. A visita fica guardada só neste computador e ninguém a recebe.</p>
      </div>
    </dialog>
  );
}
