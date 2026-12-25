import type { Averages, Phase, Reading, ReportData } from "@site/types/message";
import { parseArduinoMessage } from "@site/lib/parse";
import { calmScore, isStressSpike } from "@site/lib/calmScore";
import { averagesOf } from "@site/lib/stats";
import { DEFAULT_ZONE, ZoneTracker, type Zone } from "@site/lib/zones";

// ====================================================================================
// The brain of the app. No buttons or drawings in here, only the rules, so it can be tested.
//   band (or demo) → line("BPM:72") → numbers, session, stress marks → the screens
// The rules are the same as the website's. One thing is different on purpose:
// the app does NOT smooth or reject heart-rate values. What the band sends is what you see.
// ====================================================================================

export const BASELINE_SECONDS = 20; //  measuring your starting point
export const EXTRA_SECONDS = 30; //     still stressed at the end? → breathe this much longer…
export const MAX_EXTRA_SECONDS = 90; // …but never more than this in total
export const SILENCE_MS = 3000; //      nothing from the band for this long = signal lost
const STRESS_GAP_SECONDS = 10; //       at most one stress mark every 10 s
const LIVE_SECONDS = 60; //             history for the little live charts

export type Link = "none" | "connecting" | "on" | "reconnecting";
export type Source = "none" | "band" | "demo";

export type State = {
  source: Source;
  link: Link;
  signal: "waiting" | "good" | "lost"; // waiting = connected, no pulse yet
  bpm: number | null;
  gsr: number | null;
  temp: number | null;
  humidity: number | null;
  phase: Phase;
  elapsed: number; //        seconds into this phase
  sessionSeconds: number; // length of the breathing part (grows when you're stressed near the end)
  extra: number; //          extra seconds added so far
  baseline: Averages | null;
  score: number | null;
  zone: Zone;
  live: Reading[]; //        the last minute
  report: ReportData | null;
};

export type Events = {
  beat: void;
  signalLost: void;
  signalBack: void;
  stress: void;
  extraTime: void;
  almostDone: void;
  phase: Phase;
};

const EMPTY = { bpm: null, gsr: null, temp: null, humidity: null } as const;

export class Engine {
  state: State = {
    source: "none",
    link: "none",
    signal: "waiting",
    ...EMPTY,
    phase: "idle",
    elapsed: 0,
    sessionSeconds: 180,
    extra: 0,
    baseline: null,
    score: null,
    zone: DEFAULT_ZONE,
    live: [],
    report: null,
  };
  wave: number[] = []; // the live pulse wave, exactly as it arrives (50 points a second)

  private listeners = new Set<() => void>();
  private handlers: { [K in keyof Events]?: Set<(v: Events[K]) => void> } = {};
  private readings: Reading[] = [];
  private stressTimes: number[] = [];
  private recentGsr: number[] = [];
  private lastSpike = -Infinity;
  private lastLine = 0;
  private calmStart = 0; // when the breathing part started (ms)
  private lastToldLost = false; // did we already say "signal lost"?
  private zones = new ZoneTracker();
  private planned = 180;

  // ---------- telling the screens ----------
  subscribe = (fn: () => void) => {
    this.listeners.add(fn);
    return () => void this.listeners.delete(fn);
  };
  snapshot = () => this.state;
  on<K extends keyof Events>(event: K, fn: (v: Events[K]) => void) {
    ((this.handlers[event] ??= new Set() as never) as Set<(v: Events[K]) => void>).add(fn);
    return () => void (this.handlers[event] as Set<(v: Events[K]) => void>).delete(fn);
  }
  private emit<K extends keyof Events>(event: K, ...v: Events[K] extends void ? [] : [Events[K]]) {
    (this.handlers[event] as Set<(v?: Events[K]) => void> | undefined)?.forEach((fn) => fn(v[0]));
  }
  private set(change: Partial<State>) {
    this.state = { ...this.state, ...change };
    this.listeners.forEach((fn) => fn());
  }

  // ---------- connection ----------
  setLink(source: Source, link: Link, now: number) {
    const before = this.state.link;
    if (link === "on") {
      this.lastLine = now; // give the band a moment to start talking
      this.set({ source, link, signal: "waiting" });
      this.emit("signalBack"); // → "Connected"
      this.lastToldLost = false;
      return;
    }
    if (link === "reconnecting" && before === "on") {
      this.set({ source, link });
      this.lose();
      return;
    }
    if (link === "none") {
      this.wave = [];
      this.zones.reset();
      this.recentGsr = [];
      this.lastToldLost = false;
      this.set({ source: "none", link, signal: "waiting", ...EMPTY, live: [], zone: DEFAULT_ZONE });
      return;
    }
    this.set({ source, link });
  }

  // the pulse is gone (band off, out of range, or silent)
  private lose() {
    this.recentGsr = [];
    this.wave = [];
    const hadPulse = this.state.signal === "good";
    this.set({ bpm: null, signal: "lost" });
    if (!this.lastToldLost && (hadPulse || this.state.link !== "on" || this.state.phase !== "idle")) {
      this.lastToldLost = true;
      this.emit("signalLost");
    }
  }

  // ---------- every line from the band (or the demo) ----------
  line(text: string, now: number) {
    if (text.trim() === "") return;
    this.lastLine = now;
    const m = parseArduinoMessage(text);
    if (m === null) return;

    switch (m.type) {
      case "wave":
        this.wave.push(m.value);
        if (this.wave.length > 400) this.wave.splice(0, this.wave.length - 400);
        return;
      case "beat":
        this.emit("beat");
        return;
      case "noFinger":
        if (this.state.signal !== "lost") {
          if (this.state.signal === "good") this.lose();
          else this.set({ bpm: null }); // it never had a pulse → nothing was "lost"
        }
        return;
      case "bpm":
        if (m.bpm <= 0) return; // 0 = "no result yet"
        this.set({ bpm: m.bpm, signal: "good" }); // exactly what the band measured
        if (this.lastToldLost) {
          this.lastToldLost = false;
          this.emit("signalBack");
        }
        return;
      case "gsr":
        this.set({ gsr: m.value });
        this.recentGsr = [...this.recentGsr, m.value].slice(-6);
        if (isStressSpike(this.recentGsr) && now - this.lastSpike > 10000) {
          this.lastSpike = now;
          this.markStress();
          this.emit("stress");
        }
        return;
      case "room":
        this.set({ temp: m.temp, humidity: m.humidity });
    }
  }

  private inSession() {
    return this.state.phase === "baseline" || this.state.phase === "calming";
  }

  private get second() {
    const last = this.readings[this.readings.length - 1];
    return last ? last.time + 1 : 0;
  }

  // remember WHEN stress showed up (the ⚡ marks on the report)
  private markStress(): boolean {
    if (!this.inSession()) return false;
    const last = this.stressTimes[this.stressTimes.length - 1];
    if (last !== undefined && this.second - last < STRESS_GAP_SECONDS) return false;
    this.stressTimes.push(this.second);
    return true;
  }

  // ---------- the session ----------
  start(seconds: number) {
    this.readings = [];
    this.stressTimes = [];
    this.planned = seconds;
    this.set({ phase: "baseline", elapsed: 0, sessionSeconds: seconds, extra: 0, baseline: null, score: null, report: null });
    this.emit("phase", "baseline");
  }

  // leave without a report
  cancel() {
    this.set({ phase: "idle", elapsed: 0, score: null, baseline: null });
    this.emit("phase", "idle");
  }

  finish() {
    const readings = [...this.readings];
    const measured = readings.filter((r) => r.time < BASELINE_SECONDS).length;
    const breathingStart = Math.min(BASELINE_SECONDS, measured);
    const before = this.state.baseline ?? averagesOf(readings);
    const end = readings.length ? readings[readings.length - 1].time : 0;
    const after = averagesOf(readings.filter((r) => r.time > end - 20)); // the last 20 seconds
    const report: ReportData = {
      before,
      after,
      readings,
      finalScore: calmScore(before, after),
      calmingSeconds: Math.max(0, end + 1 - breathingStart),
      breathingStart,
      stressTimes: [...this.stressTimes],
    };
    this.set({ phase: "report", report });
    this.emit("phase", "report");
  }

  // ---------- once a second ----------
  tick(now: number) {
    const s = this.state;
    if (s.source === "none") return;

    if (s.link === "on" && s.signal !== "lost" && now - this.lastLine > SILENCE_MS) this.lose();

    const { bpm, gsr, temp, humidity } = this.state;
    const reading: Reading = { time: 0, bpm, gsr, roomTemp: temp, humidity, score: null };
    const zone = this.zones.update(bpm);
    this.set({ zone, live: [...this.state.live, reading].slice(-LIVE_SECONDS) });

    if (s.phase === "baseline") {
      // only seconds WITH a pulse count: without a starting point there's nothing to compare to
      if (bpm === null) return;
      this.readings.push({ ...reading, time: this.readings.length });
      this.set({ elapsed: this.readings.length });
      if (this.readings.length >= BASELINE_SECONDS) {
        this.calmStart = now;
        this.set({ baseline: averagesOf(this.readings), phase: "calming", elapsed: 0 });
        this.emit("phase", "calming");
      }
      return;
    }

    if (s.phase !== "calming") return;
    const elapsed = Math.floor((now - this.calmStart) / 1000);
    const time = BASELINE_SECONDS + elapsed - 1;
    if (time > this.readings[this.readings.length - 1].time) this.readings.push({ ...reading, time });

    const score = calmScore(s.baseline!, averagesOf(this.readings.slice(-5))); // last 5 s
    this.readings[this.readings.length - 1].score = score;

    // heart jumped 10+ BPM above its lowest point of the last 10 s = a stress reaction
    const heart = (seconds: number) => this.readings.slice(-seconds).flatMap((r) => (r.bpm === null ? [] : [r.bpm]));
    const last10 = heart(10);
    if (bpm !== null && bpm - Math.min(...last10) >= 10 && this.markStress()) this.emit("stress");

    this.set({ elapsed, score });
    const left = s.sessionSeconds - elapsed;
    if (left === 15) this.emit("almostDone");
    if (left > 0) return;

    // Time's up. Never end on a stressed moment: breathe a bit longer first.
    const last30 = heart(30);
    const heartStillUp = last30.length > 0 && last30[last30.length - 1] - Math.min(...last30) >= 10;
    const lastStress = this.stressTimes[this.stressTimes.length - 1] ?? -999;
    const stressedLately = this.second - lastStress <= 30;
    if ((heartStillUp || stressedLately) && s.extra < MAX_EXTRA_SECONDS) {
      const extra = s.extra + EXTRA_SECONDS;
      this.set({ extra, sessionSeconds: this.planned + extra });
      this.emit("extraTime");
    } else {
      this.finish();
    }
  }

  closeReport() {
    this.set({ phase: "idle", report: null, elapsed: 0, score: null, baseline: null });
    this.emit("phase", "idle");
  }
}
