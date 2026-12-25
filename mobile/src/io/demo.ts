// A pretend body, for showing the app without the band. It sends the same lines the band sends.
// (Same numbers as the website's demo.) It stays stressed until the breathing starts, then relaxes.
const STRESSED = { bpm: 112, gsr: 620 };
const CALM = { bpm: 66, gsr: 450 };
const ROOM = { temp: 27.4, humidity: 66 };
const RELAX_SPEED = 0.0005;
const STEP_MS = 20;

export class Demo {
  private timer: ReturnType<typeof setInterval> | null = null;
  private body = { ...STRESSED };
  private beat = 0;
  private sinceGsr = 0;
  private sinceRoom = 0;
  private last = 0;
  private quietUntil = 0;
  calming = false;

  constructor(private send: (line: string) => void) {}

  start() {
    this.stop();
    this.body = { ...STRESSED };
    this.sinceRoom = 2000; // show the room straight away
    this.last = performance.now();
    // catch up if the phone was slow, so the fake heart keeps its rhythm
    this.timer = setInterval(() => {
      const now = performance.now();
      let steps = Math.min(100, Math.floor((now - this.last) / STEP_MS));
      this.last += steps * STEP_MS;
      if (now - this.last > 1000) this.last = now;
      while (steps-- > 0) this.step(now);
    }, STEP_MS);
  }

  stop() {
    if (this.timer) clearInterval(this.timer);
    this.timer = null;
  }

  // something scared you: heart and sweat jump
  startle() {
    this.body.bpm += 16;
    this.body.gsr *= 1.2;
  }

  // pretend the band lost contact for a few seconds
  dropSignal(ms = 6000) {
    this.quietUntil = performance.now() + ms;
    this.send("NOFINGER");
  }

  private step(now: number) {
    const b = this.body;
    const target = this.calming ? CALM : STRESSED;
    b.bpm += (target.bpm - b.bpm) * RELAX_SPEED;
    b.gsr += (target.gsr - b.gsr) * RELAX_SPEED;
    if (now < this.quietUntil) return;

    this.sinceGsr += STEP_MS;
    this.sinceRoom += STEP_MS;
    this.beat += (STEP_MS * b.bpm) / 60000;
    if (this.beat >= 1) {
      this.beat -= 1;
      this.send("BEAT");
      this.send("BPM:" + Math.round(b.bpm + Math.random() * 2 - 1));
    }
    const t = this.beat;
    const bump = Math.exp(-(((t - 0.12) / 0.07) ** 2)) + 0.35 * Math.exp(-(((t - 0.45) / 0.1) ** 2));
    this.send("W:" + Math.round(bump * 200 + Math.random() * 6));
    if (this.sinceGsr >= 500) {
      this.sinceGsr = 0;
      this.send("GSR:" + Math.round(b.gsr + Math.random() * 6 - 3));
    }
    if (this.sinceRoom >= 2000) {
      this.sinceRoom = 0;
      this.send(`ROOM:${(ROOM.temp + Math.random() * 0.2 - 0.1).toFixed(1)},${ROOM.humidity + Math.round(Math.random() * 2 - 1)}`);
    }
  }
}
