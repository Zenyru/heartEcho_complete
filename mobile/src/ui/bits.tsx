import { useEffect, useRef, useSyncExternalStore, type ReactNode } from "react";
import { engine, type Box } from "../core/controller";

export const useEngine = () => useSyncExternalStore(engine.subscribe, engine.snapshot);
export const useBox = <T,>(box: Box<T>) => useSyncExternalStore(box.subscribe, box.get);

// ---------- icons (thin lines, one style) ----------
const PATHS = {
  orb: <><circle cx="12" cy="12" r="4.2" /><path d="M12 3a9 9 0 0 1 9 9M12 21a9 9 0 0 1-9-9" /></>,
  history: <path d="M3 17l5-6 4 3.5L17 7l4 4" />,
  settings: <><path d="M4 8h9M19 8h1M4 16h1M11 16h9" /><circle cx="16" cy="8" r="2.4" /><circle cx="8" cy="16" r="2.4" /></>,
  close: <path d="M6 6l12 12M18 6L6 18" />,
  back: <path d="M15 5l-7 7 7 7" />,
  voice: <><path d="M5 10v4h3l4 3.5v-11L8 10z" /><path d="M15.5 9.2a4 4 0 0 1 0 5.6M18 6.8a7.4 7.4 0 0 1 0 10.4" /></>,
  voiceOff: <><path d="M5 10v4h3l4 3.5v-11L8 10z" /><path d="M16 9.5l5 5M21 9.5l-5 5" /></>,
  music: <><path d="M9 17.5V6l10-2v11.5" /><circle cx="6.7" cy="17.5" r="2.3" /><circle cx="16.7" cy="15.5" r="2.3" /></>,
  heart: <path d="M12 19.5C6 15.2 3.5 12 3.5 8.7A4.4 4.4 0 0 1 8 4.3c1.8 0 3.2 1 4 2.4.8-1.4 2.2-2.4 4-2.4a4.4 4.4 0 0 1 4.5 4.4c0 3.3-2.5 6.5-8.5 10.800z" />,
  skin: <path d="M12 4c3.3 4 5.2 6.8 5.2 9.600a5.2 5.2 0 0 1-10.4 0C6.8 10.8 8.7 8 12 4z" />,
  room: <><path d="M10 13.800V6a2 2 0 0 1 4 0v7.800a4 4 0 1 1-4 0z" /><path d="M12 11v6" /></>,
  bolt: <path d="M13 3L5.5 13.500H12L11 21l7.5-10.500H12z" />,
  check: <path d="M5 12.500l4.5 4.500L19 7.5" />,
  link: <path d="M7 7l10 10-5 4V3l5 4L7 17" />,
  add: <path d="M12 4v11M7.5 10.5L12 15l4.5-4.5M5 19.5h14" />,
  share: <path d="M12 15V3.5M8 7l4-3.5L16 7M8.5 10.5H6v10h12v-10h-2.5" />,
  chevron: <path d="M9 5l7 7-7 7" />,
  buzz: <><rect x="8" y="5" width="8" height="14" rx="2" /><path d="M4.5 9v6M19.5 9v6" /></>,
  trash: <path d="M5 7h14M10 7V5h4v2M7 7l1 12h8l1-12" />,
  timer: <><circle cx="12" cy="13" r="7.5" /><path d="M12 9v4l2.5 2M10 3h4" /></>,
};
export type IconName = keyof typeof PATHS;
export const Icon = ({ name, size = 22 }: { name: IconName; size?: number }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    {PATHS[name]}
  </svg>
);

export const Logo = ({ size = 28 }: { size?: number }) => <img src="./logo.svg" width={size} height={size} alt="" draggable={false} />;

// ---------- a full page that slides over the orb ----------
export function Page({ title, children, onBack }: { title: string; children: ReactNode; onBack?: () => void }) {
  return (
    <section className="page" aria-label={title}>
      <header className="page-head">
        {onBack && (
          <button className="icon-button" onClick={onBack} aria-label="Back">
            <Icon name="back" />
          </button>
        )}
        <h1>{title}</h1>
      </header>
      {children}
    </section>
  );
}

// ---------- a sheet that comes up from the bottom (drag it down or tap outside to close) ----------
export function Sheet({ children, onClose, label }: { children: ReactNode; onClose: () => void; label: string }) {
  const ref = useRef<HTMLDivElement>(null);
  const from = useRef<number | null>(null);
  useEffect(() => ref.current?.focus({ preventScroll: true }), []);
  return (
    <div className="sheet-back" onClick={onClose}>
      <div
        ref={ref}
        className="sheet"
        role="dialog"
        aria-modal="true"
        aria-label={label}
        tabIndex={-1}
        onClick={(e) => e.stopPropagation()}
        onKeyDown={(e) => e.key === "Escape" && onClose()}
        onPointerDown={(e) => (from.current = e.clientY)}
        onPointerMove={(e) => {
          if (from.current === null) return;
          const d = Math.max(0, e.clientY - from.current);
          ref.current!.style.translate = `0 ${d}px`;
        }}
        onPointerUp={(e) => {
          const d = from.current === null ? 0 : e.clientY - from.current;
          from.current = null;
          if (d > 90) onClose();
          else ref.current!.style.translate = "";
        }}
        onPointerCancel={() => {
          from.current = null;
          ref.current!.style.translate = "";
        }}
      >
        <i className="grab" />
        {children}
      </div>
    </div>
  );
}

// ---------- the live pulse wave: the band's points, exactly as they arrive ----------
export function Wave({ colour }: { colour: string }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    let frame = 0;
    const POINTS = 200; // the last 4 seconds
    const draw = () => {
      frame = requestAnimationFrame(draw);
      const c = ref.current!;
      const g = c.getContext("2d")!;
      const k = Math.min(devicePixelRatio || 1, 2);
      const w = c.clientWidth * k;
      const h = c.clientHeight * k;
      if (c.width !== w || c.height !== h) [c.width, c.height] = [w, h];
      g.clearRect(0, 0, w, h);
      const p = engine.wave.slice(-POINTS);
      if (p.length < 2) return;
      const min = Math.min(...p);
      const range = Math.max(Math.max(...p) - min, 10);
      const fade = g.createLinearGradient(0, 0, w, 0);
      fade.addColorStop(0, colour + "00");
      fade.addColorStop(0.3, colour);
      g.strokeStyle = fade;
      g.lineWidth = 1.8 * k;
      g.lineJoin = "round";
      g.beginPath();
      p.forEach((v, i) => g.lineTo(w - (p.length - 1 - i) * (w / (POINTS - 1)), h - 4 - ((v - min) / range) * (h - 8)));
      g.stroke();
    };
    draw();
    return () => cancelAnimationFrame(frame);
  }, [colour]);
  return <canvas ref={ref} className="wave" />;
}

// a small line chart of the last minute
export function Spark({ values, colour, minRange = 0 }: { values: (number | null)[]; colour: string; minRange?: number }) {
  const real = values.filter((v): v is number => v !== null);
  if (real.length < 2) return <svg className="wave" />;
  let min = Math.min(...real);
  let max = Math.max(...real);
  if (max - min < minRange) [min, max] = [(min + max - minRange) / 2, (min + max + minRange) / 2];
  const n = Math.max(values.length - 1, 1);
  const pts = values.flatMap((v, i) => (v === null ? [] : [`${((i / n) * 100).toFixed(2)},${(36 - ((v - min) / (max - min || 1)) * 32).toFixed(2)}`]));
  return (
    <svg className="wave" viewBox="0 0 100 40" preserveAspectRatio="none">
      <polyline points={pts.join(" ")} fill="none" stroke={colour} strokeWidth="1.8" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}
