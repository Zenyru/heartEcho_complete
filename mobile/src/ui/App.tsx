import { useEffect, useState } from "react";
import { App as Phone } from "@capacitor/app";
import { Capacitor } from "@capacitor/core";
import { formatTime } from "@site/lib/stats";
import { scoreLabel } from "@site/lib/calmScore";
import { roomComfort } from "@site/lib/room";
import { begin, change, connectBand, demoOn, disconnect, engine, problem, settings, startDemo, toast } from "../core/controller";
import { BASELINE_SECONDS } from "../core/engine";
import type { BandProblem } from "../io/band";
import { BreathWords, Stage } from "./Stage";
import { History, Live, Settings } from "./Pages";
import { Report } from "./Report";
import { GetApp, onApple } from "./GetApp";
import { Icon, Logo, Sheet, useBox, useEngine } from "./bits";

type Tab = "home" | "history" | "settings";

// the orb is as big as the screen allows, but always leaves room to breathe
function useOrbSize() {
  const fit = () => Math.round(Math.min(innerWidth * 0.8, innerHeight * 0.42, 420));
  const [size, setSize] = useState(fit);
  useEffect(() => {
    const on = () => setSize(fit());
    addEventListener("resize", on);
    return () => removeEventListener("resize", on);
  }, []);
  return size;
}

export function App() {
  const s = useEngine();
  const [tab, setTab] = useState<Tab>("home");
  const [live, setLive] = useState(false);
  const [leaving, setLeaving] = useState(false);
  const size = useOrbSize();
  const inSession = s.phase === "baseline" || s.phase === "calming";
  const covered = tab !== "home" || s.phase === "report";

  useEffect(() => {
    if (s.phase !== "calming") setLeaving(false);
    if (inSession) setTab("home");
  }, [s.phase, inSession]);

  // Android's back button
  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return;
    const listening = Phone.addListener("backButton", () => {
      if (problem.value) problem.set(null);
      else if (live) setLive(false);
      else if (leaving) setLeaving(false);
      else if (inSession) leave();
      else if (s.phase === "report") engine.closeReport();
      else if (tab !== "home") setTab("home");
      else void Phone.minimizeApp();
    });
    return () => void listening.then((l) => l.remove());
  });

  const leave = () => (s.phase === "baseline" ? engine.cancel() : setLeaving(true));

  return (
    <div className="app" data-phase={s.phase}>
      <div className="sky" aria-hidden="true"><i /><i /><i /></div>

      <main className="stage" inert={covered}>
        {inSession ? <SessionTop onLeave={leave} /> : <HomeTop />}
        <Stage size={size} hidden={covered} />
        {inSession ? <SessionBottom onLive={() => setLive(true)} /> : <HomeBottom onLive={() => setLive(true)} />}
      </main>

      {tab === "history" && <History />}
      {tab === "settings" && <Settings />}
      {s.report && (
        <section className="page report-page" aria-label="Your results">
          <Report report={s.report} demo={demoOn()} />
          <div className="actions">
            <button className="main-button" onClick={() => engine.closeReport()}>Done</button>
            <button className="quiet" onClick={() => void begin()}>Breathe again</button>
          </div>
        </section>
      )}

      {!inSession && !s.report && (
        <nav className="tabs" aria-label="Main">
          {([["home", "orb", "Breathe"], ["history", "history", "Sessions"], ["settings", "settings", "Settings"]] as const).map(([id, icon, name]) => (
            <button key={id} aria-label={name} aria-current={tab === id ? "page" : undefined} onClick={() => setTab(id)}><Icon name={icon} size={24} /></button>
          ))}
        </nav>
      )}

      {live && !s.report && <Live onClose={() => setLive(false)} />}
      {leaving && (
        <Sheet onClose={() => setLeaving(false)} label="End the session?">
          <h2>End the session?</h2>
          <p>You can see your results so far.</p>
          <div className="actions">
            <button className="main-button" onClick={() => engine.finish()}>See results</button>
            <button className="quiet" onClick={() => setLeaving(false)}>Keep breathing</button>
          </div>
        </Sheet>
      )}
      <Problem />
      <Popup />
    </div>
  );
}

// ---------- Home ----------
function HomeTop() {
  const { source, link } = useEngine();
  return (
    <header className="top">
      <Logo />
      <span className="wordmark">Heart<b>Echo</b></span>
      {source === "none" && <GetApp />}
      {source !== "none" && link !== "connecting" && (
        <button className={"chip " + (source === "demo" ? "amber" : link === "on" ? "green" : "amber")} onClick={disconnect} aria-label={source === "demo" ? "Demo mode. Tap to stop" : "Band. Tap to disconnect"}>
          <i />{source === "demo" ? "Demo mode" : link === "on" ? "Band" : "Reconnecting"}
          <Icon name="close" size={13} />
        </button>
      )}
    </header>
  );
}

function HomeBottom({ onLive }: { onLive: () => void }) {
  const { source, link, bpm, gsr, temp, humidity, signal, zone } = useEngine();
  const { minutes } = useBox(settings);

  if (source === "none")
    return (
      <div className="below" key="none">
        <h2>Breathe with your heart</h2>
        <p>Wear your band, sit back, and connect.</p>
        <div className="actions">
          <button className="main-button" onClick={connectBand}>Connect band</button>
          <button className="quiet" onClick={startDemo}>Try the demo</button>
        </div>
      </div>
    );
  if (link === "connecting")
    return (
      <div className="below" key="connecting">
        <h2 className="searching">Looking for your band</h2>
        <p>Keep it switched on and close by.</p>
        <div className="actions"><button className="quiet" onClick={disconnect}>Cancel</button></div>
      </div>
    );
  const comfort = roomComfort(temp, humidity);
  return (
    <div className="below" key="on">
      <h2>{bpm !== null ? zone.label : signal === "lost" ? "Waiting for your pulse" : "Finding your pulse"}</h2>
      {bpm !== null ? (
        <button className="facts" onClick={onLive} aria-label="Show live readings">
          <span>Skin <b>{gsr ?? "--"}</b></span>
          {temp !== null && <span>Room <b>{temp.toFixed(1)}°</b></span>}
          {humidity !== null && <span>Air <b className={comfort.good ? "" : "warn"}>{humidity.toFixed(0)}%</b></span>}
          <Icon name="chevron" size={14} />
        </button>
      ) : (
        <p>Wear the band snugly and keep still.</p>
      )}
      <div className="actions"><button className="main-button" onClick={() => void begin()}>Begin<em>{minutes} min</em></button></div>
    </div>
  );
}

// ---------- Session ----------
function SessionTop({ onLeave }: { onLeave: () => void }) {
  const { phase, elapsed, sessionSeconds } = useEngine();
  const s = useBox(settings);
  const left = Math.max(0, sessionSeconds - elapsed);
  return (
    <header className="top">
      <button className="icon-button" onClick={onLeave} aria-label="End session"><Icon name="close" /></button>
      {phase === "calming" && (
        <div className="time" aria-label={`${formatTime(left)} left`}>
          {formatTime(left)}
          <i><b style={{ transform: `scaleX(${Math.min(1, elapsed / sessionSeconds)})` }} /></i>
        </div>
      )}
      <div className="top-right">
        <button className={"icon-button" + (s.voice ? "" : " off")} aria-pressed={s.voice} aria-label="Voice guide" onClick={() => change({ voice: !s.voice })}><Icon name={s.voice ? "voice" : "voiceOff"} /></button>
        <button className={"icon-button" + (s.music ? "" : " off")} aria-pressed={s.music} aria-label="Music" onClick={() => change({ music: !s.music })}><Icon name="music" /></button>
      </div>
    </header>
  );
}

function SessionBottom({ onLive }: { onLive: () => void }) {
  const { phase, elapsed, score, extra, bpm } = useEngine();
  const [tip, setTip] = useState(false);
  if (phase === "baseline")
    return (
      <div className="below session-below" key="measure">
        <div className="words">
          <h2>{bpm === null ? "Finding your pulse" : "Just be still"}</h2>
          <div className="count">{BASELINE_SECONDS - elapsed}</div>
          <p className="tip">Finding your starting point</p>
        </div>
      </div>
    );
  return (
    <div className="below session-below" key="breathe">
      <BreathWords tip={tip} setTip={setTip} />
      {!tip && <button className="calm" onClick={onLive} aria-label={`Calm score ${score ?? "not ready"}. Show live readings`}>
        <span className="calm-top"><span>Calm score</span><b>{score ?? "--"}</b></span>
        <span className="calm-bar"><i style={{ left: `${score ?? 50}%` }} /></span>
        <small>{extra > 0 ? "A little longer, until you settle" : scoreLabel(score)}</small>
      </button>}
    </div>
  );
}

// ---------- Pop-ups ----------
function Popup() {
  const t = useBox(toast);
  return (
    <div className="popups" role="status" aria-live="polite">
      {t && (
        <div key={t.id} className={"popup " + t.kind}>
          <Icon name={t.kind === "good" ? "check" : t.kind === "stress" ? "bolt" : "link"} size={18} />
          <span>{t.title}{t.text && <small>{t.text}</small>}</span>
        </div>
      )}
    </div>
  );
}

const HELP: Record<BandProblem, [string, string]> = {
  unsupported: ["No Bluetooth here", "To use your band, open this page in Chrome, or use the HeartEcho Android app."],
  off: ["Bluetooth is off", "Switch it on, then try again."],
  denied: ["Bluetooth isn't allowed yet", "Allow “Nearby devices” for HeartEcho in your phone's settings, then try again."],
  notFound: ["Can't find your band", "Switch it on and hold it close. If another phone is using it, disconnect that one first."],
  failed: ["That didn't connect", "Switch the band off and on, then try again."],
  cancelled: ["", ""],
};
function Problem() {
  const p = useBox(problem);
  if (!p) return null;
  const [title, general] = HELP[p];
  const text = p === "unsupported" && onApple() ? "On iPhone, the band only works in the free Bluefy app. Open this same link there. The demo works right here." : general;
  const close = () => problem.set(null);
  return (
    <Sheet onClose={close} label={title}>
      <h2>{title}</h2>
      <p>{text}</p>
      <div className="actions">
        {p === "unsupported" ? <button className="main-button" onClick={startDemo}>Try the demo</button> : <button className="main-button" onClick={connectBand}>Try again</button>}
        <button className="quiet" onClick={close}>Not now</button>
      </div>
    </Sheet>
  );
}
