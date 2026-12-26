const PATHS = {
  menu: "M4 7h16M4 12h16M4 17h16",
  close: "M6 6l12 12M18 6L6 18",
  left: "M14.5 6l-6 6 6 6",
  right: "M9.5 6l6 6-6 6",
  down: "M6 9.5l6 6 6-6",
  arrow: "M4 12h16M14 6l6 6-6 6",
  back: "M20 12H4M10 6l-6 6 6 6",
  save: "M7 4h10v16l-5-4-5 4z",
  load: "M5 12a7 7 0 1 0 2.2-5.1M5 4v4h4",
  compare: "M3 12h18M7 8l-4 4 4 4M17 8l4 4-4 4",
  orbit: "M12 9v6M9 12h6M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4",
  full: "M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7",
  plus: "M12 5v14M5 12h14",
  minus: "M5 12h14",
  engine: "M4 10v6M4 13h3M7 9h3l1.5-2H16v3h2l2 2v5h-3l-2 2H9l-2-2zM11.5 7V4.5M9 4.5h5",
  gears: "M5 5v14M12 5v14M19 5v7M5 12h14M5 5h.01M12 5h.01M19 5h.01M5 19h.01M12 19h.01",
  road: "M8.5 4L4 20M15.5 4L20 20M12 4v3M12 10.5v3M12 17v3",
  flag: "M5 21V4M5 4h14v10H5M5 9h14M9.7 4v10M14.3 4v10",
  rwd: "M12 6v12M7.5 6h9M7.5 18h9",
  fwd: "M12 6v12M7.5 6h9M7.5 18h9",
  search: "M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM15.2 15.2L20 20",
  pause: "M9 6v12M15 6v12",
  play: "M8 5l11 7-11 7z",
} as const;

export const Icon = ({ name }: { name: keyof typeof PATHS }) => (
  <svg className="icon" viewBox="0 0 24 24" aria-hidden>
    <path d={PATHS[name]} />
    {/* The wheels, nose up: the filled ones are driven */}
    {(name === "rwd" || name === "fwd") &&
      [3.5, 15.5].map((y) => [4.5, 16.5].map((x) => <rect key={`${x}-${y}`} x={x} y={y} width="3" height="5" rx="0.8" fill={(y < 9) === (name === "fwd") ? "currentColor" : "none"} />))}
    {name === "flag" && <path d="M5 4h4.7v5H5zM14.3 4H19v5h-4.7zM9.7 9h4.6v5H9.7z" fill="currentColor" stroke="none" />}
  </svg>
);
