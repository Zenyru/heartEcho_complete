import { useEffect, useRef, useState } from "react";
import { Orb, colorsFor } from "./orb";
import { clock, engine, heartTap, breath } from "../core/controller";
import { BASELINE_SECONDS } from "../core/engine";
import { useBox, useEngine } from "./bits";

// The orb with everything around it: the glow, the number, the breathing ring and the heartbeat echoes.
// Spin it with a finger. Rest a finger on it and the phone taps along with your heart.
export function Stage({ size, hidden }: { size: number; hidden: boolean }) {
  const { bpm, phase, elapsed } = useEngine();
  const host = useRef<HTMLDivElement>(null);
  const glow = useRef<HTMLCanvasElement>(null);
  const echoes = useRef<HTMLDivElement>(null);
  const arc = useRef<SVGCircleElement>(null);
  const dot = useRef<SVGCircleElement>(null);
  const orb = useRef<Orb | null>(null);
  const touching = useRef(false);
  const [broken, setBroken] = useState(false);

  useEffect(() => {
    try {
      const o = new Orb(host.current!, glow.current!, size);
      orb.current = o;
      o.bpm = engine.state.bpm;
      return () => {
        orb.current = null;
        o.dispose();
      };
    } catch {
      setBroken(true); // no 3D on this phone → the soft glow below takes over
    }
  }, [size]);

  useEffect(() => {
    if (orb.current) orb.current.bpm = bpm;
    const [r, g, b] = colorsFor(bpm).bottom;
    document.documentElement.style.setProperty("--mood", `${r | 0} ${g | 0} ${b | 0}`);
  }, [bpm]);
  useEffect(() => {
    if (orb.current) orb.current.paused = hidden;
  }, [hidden, size]);

  // every heartbeat: the orb swells and an echo ring travels outwards
  useEffect(
    () =>
      engine.on("beat", () => {
        if (engine.state.bpm === null) return;
        orb.current?.beat();
        if (touching.current) heartTap();
        if (breath.value || document.hidden) return; // while breathing, only the ring matters
        const ring = document.createElement("i");
        ring.onanimationend = () => ring.remove();
        echoes.current?.appendChild(ring);
      }),
    [],
  );

  // the ring: fills while breathing in, empties while breathing out (drawn directly, 60 times a second)
  const breathing = phase === "calming";
  const R = size / 2 - 4;
  const around = 2 * Math.PI * R;
  useEffect(() => {
    const show = (fill: number) => {
      arc.current?.setAttribute("stroke-dashoffset", String(around * (1 - fill)));
      const a = fill * 2 * Math.PI;
      dot.current?.setAttribute("cx", String(size / 2 + Math.cos(a) * R));
      dot.current?.setAttribute("cy", String(size / 2 + Math.sin(a) * R));
      dot.current?.setAttribute("opacity", fill > 0.004 ? "1" : "0");
      host.current?.parentElement?.style.setProperty("--breath", fill.toFixed(3));
    };
    if (!breathing) {
      show(phase === "baseline" ? elapsed / BASELINE_SECONDS : 0);
      return;
    }
    let frame = 0;
    const draw = (now: number) => {
      show(clock.at(now)?.fill ?? 0);
      frame = requestAnimationFrame(draw);
    };
    frame = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(frame);
  }, [breathing, phase, elapsed, size, R, around]);

  const ring = phase === "baseline" || breathing;
  return (
    <div
      className={"orb" + (ring ? " with-ring" : "") + (broken ? " orb-flat" : "")}
      style={{ width: size, height: size }}
      role="img"
      aria-label={bpm === null ? "Waiting for your heart rate" : `Heart rate ${bpm} beats per minute`}
      onPointerDown={(e) => {
        e.currentTarget.setPointerCapture(e.pointerId);
        touching.current = true;
        orb.current?.hold(e.clientX, e.clientY);
      }}
      onPointerMove={(e) => orb.current?.drag(e.clientX, e.clientY)}
      onPointerUp={() => {
        touching.current = false;
        orb.current?.letGo();
      }}
      onPointerCancel={() => {
        touching.current = false;
        orb.current?.letGo();
      }}
    >
      <div className="echoes" ref={echoes} />
      <canvas className="orb-glow" ref={glow} />
      <div className="orb-3d" ref={host} />
      <svg className={"ring" + (phase === "baseline" ? " ring-slow" : "")} viewBox={`0 0 ${size} ${size}`} aria-hidden="true">
        <circle className="ring-track" cx={size / 2} cy={size / 2} r={R} />
        <g transform={`rotate(-90 ${size / 2} ${size / 2})`}>
          <circle ref={arc} className="ring-fill" cx={size / 2} cy={size / 2} r={R} strokeDasharray={around} strokeDashoffset={around} />
          <circle ref={dot} className="ring-dot" r={4.5} />
        </g>
      </svg>
      <div className="orb-number">
        <b className={bpm === null ? "none" : ""} style={{ fontSize: size * 0.2 }}>{bpm ?? "––"}</b>
        <span>BPM</span>
      </div>
    </div>
  );
}

// "Breathe in" + seconds + the technique. Tap the technique to see why it helps.
export function BreathWords({ tip, setTip }: { tip: boolean; setTip: (v: boolean) => void }) {
  const b = useBox(breath);
  const { zone } = useEngine();
  useEffect(() => {
    if (!tip) return;
    const t = setTimeout(() => setTip(false), 9000);
    return () => clearTimeout(t);
  }, [tip, setTip]);
  if (!b) return <div className="words"><h2>Follow the ring</h2></div>;
  return (
    <div className="words">
      <h2 key={b.part + b.word} aria-live="polite">{b.word === "Hum out mmm" ? "Hum out, mmm" : b.word}</h2>
      <div className="count">{b.secondsLeft}</div>
      <button className={"technique" + (b.fresh ? " fresh" : "")} onClick={() => setTip(!tip)} aria-expanded={tip}>
        {b.fresh ? "New rhythm · " : ""}{b.name}
      </button>
      {tip && zone.pattern.name === b.name && <p className="tip">{zone.tip}</p>}
    </div>
  );
}
