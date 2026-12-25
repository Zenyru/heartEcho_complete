import { describe, expect, it } from "vitest";
import { Engine, BASELINE_SECONDS } from "../src/core/engine";
import { BreathClock } from "../src/core/breath";
import { LineReader } from "../src/io/lines";
import { ZONES } from "@site/lib/zones";

// a pretend minute-by-minute body: bpm(second) and gsr(second)
function rig(seconds = 180) {
  const e = new Engine();
  let now = 1_000_000;
  const events: string[] = [];
  (["signalLost", "signalBack", "stress", "extraTime", "almostDone"] as const).forEach((n) => e.on(n, () => events.push(n)));
  e.on("phase", (p) => events.push("phase:" + p));
  const second = (bpm: number | null, gsr = 500, silent = false) => {
    if (!silent) {
      if (bpm === null) e.line("NOFINGER", now);
      else e.line("BPM:" + bpm, now);
      e.line("GSR:" + gsr, now);
    }
    now += 1000;
    e.tick(now);
  };
  e.setLink("band", "on", now);
  return { e, events, second, start: () => e.start(seconds), now: () => now };
}

describe("numbers", () => {
  it("shows exactly what the band sends, even a jump (no smoothing)", () => {
    const { e, now } = rig();
    for (const b of [72, 73, 140, 71]) {
      e.line("BPM:" + b, now());
      expect(e.state.bpm).toBe(b);
    }
  });
  it("keeps the wave as it arrives", () => {
    const { e, now } = rig();
    [-35, 10, 400].forEach((v) => e.line("W:" + v, now()));
    expect(e.wave).toEqual([-35, 10, 400]);
  });
});

describe("a normal session", () => {
  it("measures 20 s, breathes, then reports", () => {
    const r = rig();
    r.start();
    for (let i = 0; i < BASELINE_SECONDS; i++) r.second(100, 600);
    expect(r.e.state.phase).toBe("calming");
    for (let i = 0; i < 180; i++) r.second(Math.round(100 - i / 6), 600 - i);
    expect(r.e.state.phase).toBe("report");
    const rep = r.e.state.report!;
    expect(rep.before.bpm).toBe(100);
    expect(rep.calmingSeconds).toBe(180);
    expect(rep.readings.length).toBe(200);
    expect(rep.breathingStart).toBe(20);
    expect(rep.after.bpm!).toBeLessThan(74);
    expect(rep.finalScore).toBe(100);
    expect(r.events).toContain("almostDone");
    expect(r.events).not.toContain("extraTime");
  });
  it("waits for a pulse before measuring", () => {
    const r = rig();
    r.start();
    for (let i = 0; i < 40; i++) r.second(null);
    expect(r.e.state.phase).toBe("baseline");
    expect(r.e.state.elapsed).toBe(0);
  });
});

describe("stress near the end", () => {
  const upTo = (r: ReturnType<typeof rig>, s: number) => {
    r.start();
    for (let i = 0; i < 20 + s; i++) r.second(80);
  };
  it("adds 30 s, then ends when calm", () => {
    const r = rig();
    upTo(r, 170);
    r.second(95); // a fright
    for (let i = 0; i < 9; i++) r.second(82);
    expect(r.e.state.phase).toBe("calming");
    expect(r.e.state.extra).toBe(30);
    for (let i = 0; i < 30; i++) r.second(80);
    expect(r.e.state.phase).toBe("report");
    expect(r.e.state.report!.calmingSeconds).toBe(210);
    expect(r.e.state.report!.stressTimes.length).toBe(1);
  });
  it("never adds more than 90 s", () => {
    const r = rig();
    upTo(r, 170);
    for (let i = 0; i < 200 && r.e.state.phase === "calming"; i++) r.second(i % 12 === 0 ? 100 : 80);
    expect(r.e.state.phase).toBe("report");
    expect(r.e.state.report!.calmingSeconds).toBe(270);
  });
  it("a sweat jump of 8% counts too", () => {
    const r = rig();
    upTo(r, 100);
    r.second(80, 560);
    expect(r.events.filter((x) => x === "stress").length).toBe(1);
  });
});

describe("signal pop-ups", () => {
  it("lost once, back once", () => {
    const r = rig();
    r.second(80);
    r.events.length = 0;
    r.second(null);
    r.second(null);
    r.second(null);
    expect(r.e.state.bpm).toBeNull();
    r.second(81);
    r.second(81);
    expect(r.events).toEqual(["signalLost", "signalBack"]);
  });
  it("notices silence after 3 s", () => {
    const r = rig();
    r.second(80);
    r.events.length = 0;
    for (let i = 0; i < 5; i++) r.second(80, 500, true);
    expect(r.events).toEqual(["signalLost"]);
  });
  it("a Bluetooth drop in the middle of a session keeps the session going", () => {
    const r = rig();
    r.start();
    for (let i = 0; i < 50; i++) r.second(80);
    r.events.length = 0;
    r.e.setLink("band", "reconnecting", r.now());
    for (let i = 0; i < 5; i++) r.second(80, 500, true);
    r.e.setLink("band", "on", r.now());
    r.second(79);
    expect(r.events).toEqual(["signalLost", "signalBack"]);
    expect(r.e.state.phase).toBe("calming");
    expect(r.e.state.bpm).toBe(79);
  });
  it("no pop-up when the band is connected but not worn yet", () => {
    const r = rig();
    r.events.length = 0;
    r.second(null);
    r.second(null);
    expect(r.events).toEqual([]);
  });
});

describe("breathing clock", () => {
  const find = (id: string) => ZONES.find((z) => z.id === id)!.pattern;
  it("walks through box breathing", () => {
    const c = new BreathClock(find("elevated"));
    c.start(0);
    expect([1, 5, 9, 13].map((s) => c.at(s * 1000)!.part)).toEqual(["in", "hold", "out", "rest"]);
    expect(c.at(16_500)!.key).toBe("1-in");
  });
  it("changes technique only after the breath ends", () => {
    const c = new BreathClock(find("elevated"));
    c.start(0);
    c.at(1000);
    c.setPattern(find("calm"));
    expect(c.at(15_000)!.name).toBe("Box breathing");
    expect(c.at(17_000)!.name).toBe("4-7-8 breathing");
  });
  it("tops up from 80%", () => {
    const c = new BreathClock(find("surging"));
    c.start(0);
    expect(c.at(1999)!.fill).toBeCloseTo(0.8, 2);
    expect(c.at(2500)!.part).toBe("topUp");
    expect(c.at(2999)!.fill).toBeCloseTo(1, 2);
  });
});

it("glues cut-up Bluetooth text back into lines", () => {
  const got: string[] = [];
  const r = new LineReader((l) => got.push(l));
  ["BP", "M:7", "2\nW:-3", "5\nBEAT\n", "GSR"].forEach((t) => r.push(t));
  expect(got).toEqual(["BPM:72", "W:-35", "BEAT"]);
});
