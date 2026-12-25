import type { BreathPattern } from "@site/lib/zones";

// The breathing clock: tells us where we are in a breath at any moment.
// It's the same maths as the website's BreathingGuide, so both breathe in the same rhythm.
export type Part = "in" | "topUp" | "hold" | "out" | "rest"; // rest = hold with empty lungs

export type BreathNow = {
  part: Part;
  word: string; //        what the guide shows
  fill: number; //        how full the ring is (0 → 1)
  secondsLeft: number; // seconds left in this part
  partSeconds: number; // how long this part lasts
  key: string; //         changes every time a new part starts (used to play one voice line per part)
  name: string; //        the technique
};

const lengthOf = (p: BreathPattern) => p.inhale + p.topUp + p.hold1 + p.exhale + p.hold2;
const ease = (x: number) => 0.5 - 0.5 * Math.cos(x * Math.PI); // slow → fast → slow, like a real breath

export class BreathClock {
  private startedAt: number | null = null;
  private count = 0; // how many breaths so far
  private next: BreathPattern | null = null; // a new technique, waiting for this breath to finish

  constructor(public pattern: BreathPattern) {}

  get running() {
    return this.startedAt !== null;
  }

  start(at: number) {
    this.startedAt = at;
    this.count = 0;
  }

  stop() {
    this.startedAt = null;
    if (this.next) this.pattern = this.next;
    this.next = null;
  }

  // Never changes in the middle of a breath
  setPattern(p: BreathPattern) {
    if (p.name === this.pattern.name) this.next = null;
    else if (this.startedAt === null) this.pattern = p;
    else this.next = p;
  }

  at(now: number): BreathNow | null {
    if (this.startedAt === null || now < this.startedAt) return null;

    while (now - this.startedAt >= lengthOf(this.pattern) * 1000) {
      this.startedAt += lengthOf(this.pattern) * 1000;
      this.count++;
      if (this.next) {
        this.pattern = this.next;
        this.next = null;
      }
    }

    const t = (now - this.startedAt) / 1000;
    const { inhale, topUp, hold1, exhale, hold2, inWord, outWord, name } = this.pattern;
    const firstFill = topUp > 0 ? 0.8 : 1; // with a top-up, the first breath fills the ring to 80%

    const make = (part: Part, word: string, from: number, seconds: number, fill: (x: number) => number): BreathNow => ({
      part,
      word: word.replace("…", ""),
      fill: fill(Math.min(1, (t - from) / seconds)),
      secondsLeft: Math.max(1, Math.ceil(from + seconds - t)),
      partSeconds: seconds,
      key: `${this.count}-${part}`,
      name,
    });

    let from = 0;
    if (t < from + inhale) return make("in", inWord, from, inhale, (x) => firstFill * ease(x));
    from += inhale;
    if (t < from + topUp) return make("topUp", "Top up", from, topUp, (x) => firstFill + (1 - firstFill) * ease(x));
    from += topUp;
    if (t < from + hold1) return make("hold", "Hold", from, hold1, () => 1);
    from += hold1;
    if (t < from + exhale) return make("out", outWord, from, exhale, (x) => 1 - ease(x));
    from += exhale;
    return make("rest", "Hold", from, hold2, () => 0);
  }
}
