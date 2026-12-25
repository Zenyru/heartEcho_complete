import { Haptics, ImpactStyle, NotificationType } from "@capacitor/haptics";
import { KeepAwake } from "@capacitor-community/keep-awake";
import { Engine } from "./engine";
import { BreathClock, type BreathNow } from "./breath";
import { Band, BandError, type BandProblem } from "../io/band";
import { Demo } from "../io/demo";
import { hush, loadVoice, say, setMood, startMusic, stopMusic, unlockSound, type Line } from "../io/audio";
import { loadHistory, loadSettings, saveHistory, saveSettings, type Saved, type Settings } from "../io/store";
import { DEFAULT_ZONE } from "@site/lib/zones";

// Joins everything together: band/demo → engine → sound, vibration, pop-ups.

// ---------- a tiny box that tells the screens when its value changes ----------
export class Box<T> {
  private fns = new Set<() => void>();
  constructor(public value: T) {}
  get = () => this.value;
  set = (v: T) => {
    if (Object.is(v, this.value)) return;
    this.value = v;
    this.fns.forEach((f) => f());
  };
  subscribe = (f: () => void) => {
    this.fns.add(f);
    return () => void this.fns.delete(f);
  };
}

export type Toast = { id: number; kind: "good" | "warn" | "stress"; title: string; text?: string; stays?: boolean };
export type Breath = Pick<BreathNow, "part" | "word" | "secondsLeft" | "name"> & { fresh: boolean };

export const engine = new Engine();
export const clock = new BreathClock(DEFAULT_ZONE.pattern);
export const settings = new Box<Settings>(loadSettings());
export const history = new Box<Saved[]>(loadHistory());
export const toast = new Box<Toast | null>(null);
export const breath = new Box<Breath | null>(null);
export const problem = new Box<BandProblem | null>(null); // why connecting didn't work
export const demoOn = () => engine.state.source === "demo";

const now = () => Date.now();
const demo = new Demo((line) => engine.line(line, now()));
const band = new Band(
  (line) => engine.line(line, now()),
  (link) => engine.setLink(link === "none" ? "none" : "band", link, now()),
);

// ---------- pop-ups ----------
let toastTimer: ReturnType<typeof setTimeout> | undefined;
let toastId = 0;
function pop(t: Omit<Toast, "id">, ms = 3200) {
  clearTimeout(toastTimer);
  toast.set({ ...t, id: ++toastId });
  if (!t.stays) toastTimer = setTimeout(() => toast.set(null), ms);
}

// ---------- vibration ----------
const tap = (style: ImpactStyle) => {
  if (settings.value.haptics) void Haptics.impact({ style }).catch(() => {});
};
export const lightTap = () => tap(ImpactStyle.Light);
export const heartTap = () => {
  tap(ImpactStyle.Medium); // lub…
  setTimeout(() => tap(ImpactStyle.Light), 130); // …dub
};

const speak = (line: Line) => (settings.value.voice ? say(line) : 0);
const inSession = () => engine.state.phase === "baseline" || engine.state.phase === "calming";

// ---------- what happens when ----------
engine.on("signalLost", () => {
  pop({ kind: "warn", title: "Signal lost", stays: true });
  if (inSession()) speak("lost");
});
engine.on("signalBack", () => {
  pop({ kind: "good", title: "Connected" }, 2400);
  if (inSession()) speak("back");
});
engine.on("stress", () => {
  if (settings.value.haptics) void Haptics.notification({ type: NotificationType.Warning }).catch(() => {});
  pop({ kind: "stress", title: "Stress response", text: "Slow breath out" }, 5000);
  if (inSession()) speak("stress");
});
engine.on("extraTime", () => speak("extra"));
engine.on("almostDone", () => speak("almost"));

engine.on("phase", (phase) => {
  demo.calming = phase === "calming";
  if (phase === "baseline") {
    speak("measure");
    void KeepAwake.keepAwake().catch(() => {});
  }
  if (phase === "calming") {
    clock.stop();
    clock.setPattern(engine.state.zone.pattern);
    // the breathing starts when the guide has finished talking
    clock.start(performance.now() + speak("begin") * 1000 + 400);
    if (settings.value.music) startMusic(engine.state.zone.mood);
  }
  if (phase === "report" || phase === "idle") {
    clock.stop();
    breath.set(null);
    stopMusic();
    hush();
    void KeepAwake.allowSleep().catch(() => {});
  }
  if (phase === "report") {
    speak("done");
    if (settings.value.haptics) void Haptics.notification({ type: NotificationType.Success }).catch(() => {});
    const report = engine.state.report!;
    if (report.calmingSeconds >= 20 && report.before.bpm !== null) {
      history.set([{ id: now(), demo: demoOn(), report }, ...history.value]);
      saveHistory(history.value);
    }
  }
});

// follow the heart: new zone → new breathing (after this breath) and new music (slow crossfade)
let lastZone = DEFAULT_ZONE;
engine.subscribe(() => {
  const { zone, phase } = engine.state;
  if (zone === lastZone) return;
  lastZone = zone;
  clock.setPattern(zone.pattern);
  if (phase === "calming" && settings.value.music) void setMood(zone.mood);
});

// ---------- the guide: one voice line and one vibration for every part of the breath ----------
const OUT_LINES: Record<string, Line> = { "Long sigh out": "sigh", "Blow out slowly": "blow", "Hum out mmm": "hum", "Whoosh out": "whoosh" };
let lastKey = "";
let lastName = "";
let freshUntil = 0;

setInterval(() => {
  const b = clock.at(performance.now());
  if (!b) {
    lastKey = lastName = "";
    return;
  }
  const word = b.word.trim();
  if (b.key !== lastKey) {
    lastKey = b.key;
    if (lastName !== "" && b.name !== lastName) {
      freshUntil = performance.now() + 5000; // "New rhythm"
      speak("change");
    }
    lastName = b.name;
    if (b.part === "in") {
      speak(word.startsWith("In through") ? "nose" : "in");
      tap(ImpactStyle.Light);
    } else if (b.part === "topUp") {
      speak("topup");
      tap(ImpactStyle.Light);
    } else if (b.part === "out") {
      speak(OUT_LINES[word] ?? "out");
      tap(ImpactStyle.Medium);
    } else speak("hold");
  }
  const fresh = performance.now() < freshUntil;
  const old = breath.value;
  if (!old || old.word !== word || old.secondsLeft !== b.secondsLeft || old.fresh !== fresh || old.name !== b.name) {
    breath.set({ part: b.part, word, secondsLeft: b.secondsLeft, name: b.name, fresh });
  }
}, 50);

setInterval(() => engine.tick(now()), 1000);

// ---------- buttons ----------
export async function connectBand() {
  unlockSound();
  problem.set(null);
  engine.setLink("band", "connecting", now());
  try {
    await band.connect();
    lightTap();
  } catch (e) {
    engine.setLink("none", "none", now());
    const why = e instanceof BandError ? e.problem : "failed";
    if (why !== "cancelled") problem.set(why);
  }
}

export function startDemo() {
  unlockSound();
  problem.set(null);
  demo.calming = false;
  engine.setLink("demo", "on", now());
  demo.start();
}

export function disconnect() {
  toast.set(null);
  if (demoOn()) {
    demo.stop();
    engine.setLink("none", "none", now());
  } else void band.disconnect();
}

export async function begin() {
  unlockSound();
  lightTap();
  if (settings.value.voice) await Promise.race([loadVoice(), new Promise((r) => setTimeout(r, 1500))]);
  engine.start(settings.value.minutes * 60);
}

export const demoStartle = () => demo.startle();
export const demoDrop = () => demo.dropSignal();

export function change(part: Partial<Settings>) {
  const old = settings.value;
  settings.set({ ...old, ...part });
  saveSettings(settings.value);
  unlockSound();
  if (part.voice === false) hush();
  if (part.voice) void loadVoice();
  if (engine.state.phase === "calming" && part.music !== undefined) {
    if (part.music) startMusic(engine.state.zone.mood);
    else stopMusic();
  }
  if (part.haptics) lightTap();
}

export function forget(id: number) {
  history.set(history.value.filter((s) => s.id !== id));
  saveHistory(history.value);
}
