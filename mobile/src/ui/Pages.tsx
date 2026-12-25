import { useState, type ReactNode } from "react";
import { change, connectBand, demoDrop, demoStartle, disconnect, forget, history, settings, startDemo } from "../core/controller";
import type { Saved } from "../io/store";
import { averagesOf } from "@site/lib/stats";
import { roomComfort } from "@site/lib/room";
import { Icon, Page, Sheet, Spark, Wave, useBox, useEngine, type IconName } from "./bits";
import { Report, headlineOf } from "./Report";

// ---------- History ----------
const when = (id: number) => {
  const d = new Date(id);
  const days = Math.round((new Date().setHours(0, 0, 0, 0) - new Date(id).setHours(0, 0, 0, 0)) / 864e5);
  const day = days === 0 ? "Today" : days === 1 ? "Yesterday" : d.toLocaleDateString(undefined, { day: "numeric", month: "short" });
  return `${day}, ${d.toLocaleTimeString(undefined, { hour: "numeric", minute: "2-digit" })}`;
};

export function History() {
  const list = useBox(history);
  const [open, setOpen] = useState<Saved | null>(null);
  if (open)
    return (
      <Page title={when(open.id)} onBack={() => setOpen(null)}>
        <Report report={open.report} demo={open.demo} />
        <button className="quiet danger" onClick={() => (forget(open.id), setOpen(null))}><Icon name="trash" size={18} /> Delete this session</button>
      </Page>
    );
  const real = list.filter((s) => !s.demo);
  const drops = real.map((s) => s.report.before.bpm! - (s.report.after.bpm ?? s.report.before.bpm!));
  const mean = drops.length ? Math.round(drops.reduce((a, b) => a + b, 0) / drops.length) : 0;
  return (
    <Page title="Your sessions">
      {list.length === 0 && (
        <div className="empty">
          <Icon name="history" size={34} />
          <p>Your first session will show up here.</p>
        </div>
      )}
      {real.length > 1 && mean > 0 && <p className="lead">On average, your heart slows by <b>{mean} BPM</b>.</p>}
      <div className="list">
        {list.map((s, i) => (
          <button key={s.id} className="session" style={{ animationDelay: `${Math.min(i, 8) * 40}ms` }} onClick={() => setOpen(s)}>
            <span className="session-score">{s.report.finalScore ?? "--"}</span>
            <span className="session-text">{headlineOf(s.report)}<small>{when(s.id)}{s.demo ? " · demo" : ""}</small></span>
            <span className="session-spark"><Spark values={s.report.readings.filter((_, j) => j % 4 === 0).map((r) => r.bpm)} colour="#a06bff" /></span>
          </button>
        ))}
      </div>
    </Page>
  );
}

// ---------- Settings ----------
function Row({ icon, name, text, children }: { icon: IconName; name: string; text?: string; children: ReactNode }) {
  return (
    <div className="row">
      <i><Icon name={icon} /></i>
      <div className="row-name">{name}{text && <small>{text}</small>}</div>
      {children}
    </div>
  );
}
const Switch = ({ on, label, set }: { on: boolean; label: string; set: (v: boolean) => void }) => (
  <button role="switch" aria-checked={on} aria-label={label} className="switch" onClick={() => set(!on)}><i /></button>
);

export function Settings() {
  const s = useBox(settings);
  const { source, link } = useEngine();
  return (
    <Page title="Settings">
      <h2 className="group">Session</h2>
      <div className="rows">
        <Row icon="timer" name="Breathing time">
          <div className="pick" role="radiogroup" aria-label="Breathing time">
            {([1, 3, 5] as const).map((m) => (
              <button key={m} role="radio" aria-checked={s.minutes === m} onClick={() => change({ minutes: m })}>{m} min</button>
            ))}
          </div>
        </Row>
        <Row icon="voice" name="Voice guide"><Switch on={s.voice} label="Voice guide" set={(voice) => change({ voice })} /></Row>
        <Row icon="music" name="Music" text="Changes with your heart"><Switch on={s.music} label="Music" set={(music) => change({ music })} /></Row>
        <Row icon="buzz" name="Vibration"><Switch on={s.haptics} label="Vibration" set={(haptics) => change({ haptics })} /></Row>
      </div>
      <h2 className="group">Band</h2>
      <div className="rows">
        <Row icon="link" name="HeartEcho band" text={source !== "band" ? "Not connected" : link === "on" ? "Connected" : link === "connecting" ? "Looking for it" : "Reconnecting"}>
          {source === "band" ? <button className="mini" onClick={disconnect}>Disconnect</button> : source === "none" && <button className="mini" onClick={connectBand}>Connect</button>}
        </Row>
        <Row icon="orb" name="Demo mode" text="A pretend heart, for showing the app">
          <Switch on={source === "demo"} label="Demo mode" set={(on) => (disconnect(), on && startDemo())} />
        </Row>
      </div>
      {source === "demo" && <DemoTools />}
      <p className="fine">Your sessions stay on this phone.<br />HeartEcho is a student project, not a medical device.<br />Made by Seniru, Kavinash, Nethsara, Ayami and Sanuthi.</p>
    </Page>
  );
}

export const DemoTools = () => (
  <div className="demo-tools">
    <button className="mini" onClick={demoStartle}><Icon name="bolt" size={16} /> Fright</button>
    <button className="mini" onClick={demoDrop}><Icon name="link" size={16} /> Lose signal</button>
  </div>
);

// ---------- Live readings ----------
export function Live({ onClose }: { onClose: () => void }) {
  const { bpm, gsr, temp, humidity, baseline, live, source } = useEngine();
  const comfort = roomComfort(temp, humidity);
  const since = (now: number | null, start: number | null | undefined, percent = false) => {
    if (now === null || start == null) return null;
    const d = Math.round(percent ? ((now - start) / start) * 100 : now - start);
    return <small className={d <= 0 ? "good" : "warn"}>{d === 0 ? "Same as the start" : `${Math.abs(d)}${percent ? "%" : ""} ${d < 0 ? "below" : "above"} the start`}</small>;
  };
  const start = baseline ?? averagesOf([]);
  return (
    <Sheet onClose={onClose} label="Live readings">
      <div className="live">
        <div><Icon name="heart" /><span>Heart rate{since(bpm, start.bpm)}</span><b>{bpm ?? "--"}<em>BPM</em></b></div>
        <Wave colour="#ff4f9a" />
        <div><Icon name="skin" /><span>Skin response{since(gsr, start.gsr, true)}</span><b>{gsr ?? "--"}</b></div>
        <Spark values={live.map((r) => r.gsr)} colour="#b98cff" minRange={20} />
        <div><Icon name="room" /><span>Room{comfort.good !== null && <small className={comfort.good ? "good" : "warn"}>{comfort.label}</small>}</span><b>{temp?.toFixed(1) ?? "--"}<em>°C</em>{humidity !== null && <> {humidity.toFixed(0)}<em>%</em></>}</b></div>
      </div>
      {source === "demo" && <DemoTools />}
    </Sheet>
  );
}
