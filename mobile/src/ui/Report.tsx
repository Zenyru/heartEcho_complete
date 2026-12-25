import { useEffect, useRef, useState } from "react";
import type { ReportData } from "@site/types/message";
import { averagesOf, formatTime } from "@site/lib/stats";
import { scoreLabel } from "@site/lib/calmScore";
import { roomComfort } from "@site/lib/room";
import { Icon, type IconName } from "./bits";
import { lightTap } from "../core/controller";

export function headlineOf(r: ReportData) {
  if (r.before.bpm === null || r.after.bpm === null) return "Session complete";
  const drop = Math.round(r.before.bpm - r.after.bpm);
  if (drop > 0) return `Your heart slowed by ${drop} BPM`;
  return drop === 0 ? "Your heart stayed steady" : "Session complete";
}

export function Report({ report, demo }: { report: ReportData; demo: boolean }) {
  const { before, after } = report;
  const whole = averagesOf(report.readings);
  const comfort = roomComfort(whole.roomTemp, whole.humidity);
  return (
    <div className="report">
      <p className="over">{formatTime(report.calmingSeconds)} of breathing{demo ? " · demo" : ""}</p>
      <h1 className="headline">{headlineOf(report)}</h1>
      <Score value={report.finalScore} />
      <HeartChart report={report} />
      <div className="rows">
        <Change icon="heart" name="Heart rate" unit="BPM" colour="#ff4f9a" from={before.bpm} to={after.bpm} />
        <Change icon="skin" name="Skin response" unit="" colour="#b98cff" from={before.gsr} to={after.gsr} />
        {comfort.good !== null && (
          <div className="row">
            <i style={{ color: "#4fd6ff" }}><Icon name="room" /></i>
            <div className="row-name">Room<small>{comfort.label}</small></div>
            <div className="row-value"><b>{whole.roomTemp!.toFixed(1)}°</b><small>{whole.humidity!.toFixed(0)}% humidity</small></div>
          </div>
        )}
      </div>
      {comfort.good === false && <p className="note">{comfort.tip}</p>}
      <p className="fine">HeartEcho is a student project, not a medical device.</p>
    </div>
  );
}

function Change({ icon, name, unit, colour, from, to }: { icon: IconName; name: string; unit: string; colour: string; from: number | null; to: number | null }) {
  if (from === null || to === null) return null;
  const diff = Math.round(to) - Math.round(from);
  return (
    <div className="row">
      <i style={{ color: colour }}><Icon name={icon} /></i>
      <div className="row-name">
        {name}
        <small className={diff < 0 ? "good" : diff > 0 ? "warn" : ""}>
          {diff === 0 ? "No change" : `${Math.abs(diff)}${unit && " " + unit} ${diff < 0 ? "lower" : "higher"}`}
        </small>
      </div>
      <div className="row-value">
        <span>{from.toFixed(0)}</span>
        <svg width="18" height="8" viewBox="0 0 18 8" fill="none" stroke="currentColor" aria-label="to"><path d="M0 4h16M13 1l3 3-3 3" /></svg>
        <b>{to.toFixed(0)}</b>
      </div>
    </div>
  );
}

// the calm score: a ring that fills up while the number counts
function Score({ value }: { value: number | null }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    if (value === null) return;
    const start = performance.now() + 350;
    let frame = 0;
    const draw = (now: number) => {
      const t = Math.min(1, Math.max(0, (now - start) / 1400));
      setShown(value * (1 - (1 - t) ** 3));
      if (t < 1) frame = requestAnimationFrame(draw);
    };
    frame = requestAnimationFrame(draw);
    return () => cancelAnimationFrame(frame);
  }, [value]);
  const around = 2 * Math.PI * 66;
  return (
    <div className="score">
      <svg viewBox="0 0 148 148" aria-hidden="true">
        <defs>
          <linearGradient id="score-line" x1="0" y1="1" x2="1" y2="0">
            <stop offset="0" stopColor="#ff2de1" /><stop offset=".5" stopColor="#822dff" /><stop offset="1" stopColor="#3cd2ff" />
          </linearGradient>
        </defs>
        <circle cx="74" cy="74" r="66" className="ring-track" />
        {value !== null && <circle cx="74" cy="74" r="66" fill="none" stroke="url(#score-line)" strokeWidth="4" strokeLinecap="round" strokeDasharray={around} strokeDashoffset={around * (1 - shown / 100)} transform="rotate(-90 74 74)" />}
      </svg>
      <div><b>{value === null ? "--" : Math.round(shown)}</b><span>Calm score</span></div>
      <p>{value === null ? "Not enough readings for a score" : scoreLabel(value)}</p>
    </div>
  );
}

// Heart rate over the session. Slide a finger along it to read any moment.
function HeartChart({ report }: { report: ReportData }) {
  const box = useRef<HTMLDivElement>(null);
  const [at, setAt] = useState<number | null>(null);
  const points = report.readings.filter((r) => r.bpm !== null);
  if (points.length < 2) return null;
  const W = 320;
  const H = 130;
  const bpms = points.map((r) => r.bpm!);
  const min = Math.min(...bpms) - 3;
  const max = Math.max(...bpms) + 3;
  const end = report.readings[report.readings.length - 1].time || 1;
  const x = (t: number) => (t / end) * W;
  const y = (b: number) => H - ((b - min) / (max - min)) * H;
  // a gap in the signal is a gap in the line, never an invented value
  let path = "";
  points.forEach((r, i) => (path += `${i === 0 || r.time - points[i - 1].time > 2 ? "M" : "L"}${x(r.time).toFixed(1)} ${y(r.bpm!).toFixed(1)}`));
  const start = report.breathingStart;
  const near = at === null ? null : points.reduce((a, b) => (Math.abs(b.time - at) < Math.abs(a.time - at) ? b : a));
  const find = (clientX: number) => {
    const r = box.current!.getBoundingClientRect();
    setAt(Math.min(1, Math.max(0, (clientX - r.left) / r.width)) * end);
  };
  return (
    <figure className="chart">
      <figcaption>
        {near ? <><b>{near.bpm} BPM</b> at {formatTime(near.time)}</> : <>Heart rate<span>{Math.max(...bpms)} to {Math.min(...bpms)} BPM</span></>}
      </figcaption>
      <div
        ref={box}
        className="chart-area"
        onPointerDown={(e) => {
          e.currentTarget.setPointerCapture(e.pointerId);
          lightTap();
          find(e.clientX);
        }}
        onPointerMove={(e) => at !== null && find(e.clientX)}
        onPointerUp={() => setAt(null)}
        onPointerCancel={() => setAt(null)}
      >
        <svg viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="none" role="img" aria-label={`Heart rate from ${bpms[0]} to ${bpms[bpms.length - 1]} BPM`}>
          <defs>
            <linearGradient id="heart-line" gradientUnits="userSpaceOnUse" x1="0" x2={W} y1="0" y2="0">
              <stop offset="0" stopColor="#ff3c5a" /><stop offset=".5" stopColor="#822dff" /><stop offset="1" stopColor="#3cd2ff" />
            </linearGradient>
          </defs>
          {report.calmingSeconds > 0 && <line x1={x(start)} x2={x(start)} y1="0" y2={H} stroke="#fff" strokeOpacity=".28" strokeDasharray="4 5" vectorEffect="non-scaling-stroke" />}
          {report.stressTimes.map((t) => <line key={t} x1={x(t)} x2={x(t)} y1="0" y2={H} stroke="#ffc36b" strokeOpacity=".6" strokeWidth="1.5" vectorEffect="non-scaling-stroke" />)}
          <path d={path} fill="none" stroke="url(#heart-line)" strokeWidth="2.5" strokeLinejoin="round" strokeLinecap="round" vectorEffect="non-scaling-stroke" className="draw-in" pathLength={1} />
        </svg>
        {near && <i className="probe" style={{ left: `${(near.time / end) * 100}%`, top: `${(y(near.bpm!) / H) * 100}%` }} />}
      </div>
      <div className="chart-foot">
        <span style={{ left: 0 }}>Start</span>
        {report.calmingSeconds > 0 && start / end > 0.08 && start / end < 0.7 && <span className="mid" style={{ left: `${Math.max(24, (start / end) * 100)}%` }}>Breathing</span>}
        {report.stressTimes.map((t) => <span key={t} className="mid bolt" style={{ left: `${(t / end) * 100}%` }}><Icon name="bolt" size={13} /></span>)}
        <span style={{ right: 0 }}>End</span>
      </div>
      {report.stressTimes.length > 0 && <p className="legend"><Icon name="bolt" size={13} /> Your body reacted to something</p>}
    </figure>
  );
}
