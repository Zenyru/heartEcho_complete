// ====================================================================================
// Sound: the calming music + the guide's voice
// ====================================================================================
// The music is the website's own (public/music), played the same way: each heart-rate zone has a
// track, and changing zone crossfades slowly. It's never changed, not even when the voice speaks.

// ---------- One sound player for everything ----------
let ctx: AudioContext | null = null;

// Phones only allow sound that starts from a tap, so every main button calls this first
export function unlockSound() {
  // iPhone: play like a music app, so the silent switch doesn't mute the guide
  const session = (navigator as { audioSession?: { type: string } }).audioSession;
  if (session) session.type = "playback";
  ctx ??= new AudioContext();
  if (ctx.state !== "running") void ctx.resume();
}

if (typeof document !== "undefined") {
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && ctx && ctx.state !== "running" && (playing || speaking)) void ctx.resume();
  });
}

async function load(url: string): Promise<AudioBuffer> {
  const data = await (await fetch(url)).arrayBuffer();
  return ctx!.decodeAudioData(data);
}

// ---------- Music ----------
const NAMES = ["still", "ground", "anchor", "drift", "flow", "float"]; // in mood order (see zones.ts)
const musicFiles = import.meta.glob("../../../public/music/*.mp3", { query: "?url", import: "default", eager: true }) as Record<string, string>;
const LOOP_START = 2; // the files have 2 spare seconds on each end, so the loop has no gap
const LOOP_END = 98;
const FADE_IN = 6;
const FADE_OUT = 10;
const VOLUME = 0.9;

type Player = { source: AudioBufferSourceNode; gain: GainNode };
const tracks = new Map<number, Promise<AudioBuffer>>();
const players = new Map<number, Player>();
let master: GainNode | null = null;
let mood = -1;
let playing = false;
let stopTimer: ReturnType<typeof setTimeout> | null = null;

function track(i: number) {
  if (!tracks.has(i)) {
    const url = Object.entries(musicFiles).find(([path]) => path.endsWith(`/${NAMES[i]}.mp3`))![1];
    const loading = load(url);
    loading.catch(() => tracks.delete(i)); // failed → allow another try
    tracks.set(i, loading);
    // a decoded track is big, so keep only the three newest ones
    for (const old of tracks.keys()) if (tracks.size > 3 && !players.has(old) && old !== i) tracks.delete(old);
  }
  return tracks.get(i)!;
}

function fade(gain: GainNode, to: number, seconds: number) {
  const now = ctx!.currentTime;
  gain.gain.cancelScheduledValues(now);
  gain.gain.setValueAtTime(gain.gain.value, now);
  gain.gain.linearRampToValueAtTime(to, now + seconds);
}

export async function setMood(index: number) {
  if (!ctx || !master || !playing || index === mood) return;
  mood = index;
  for (const [i, p] of players) {
    fade(p.gain, 0, FADE_OUT);
    p.source.stop(ctx.currentTime + FADE_OUT + 0.5);
    players.delete(i);
  }
  const buffer = await track(index).catch(() => null);
  if (!buffer || mood !== index || !playing) return;
  const gain = ctx.createGain();
  gain.gain.value = 0;
  gain.connect(master);
  const source = ctx.createBufferSource();
  source.buffer = buffer;
  source.loop = true;
  source.loopStart = LOOP_START;
  source.loopEnd = LOOP_END;
  source.connect(gain);
  source.start(ctx.currentTime + 0.05, LOOP_START);
  fade(gain, 1, FADE_IN);
  players.set(index, { source, gain });
}

export function startMusic(index: number) {
  unlockSound();
  if (!master) {
    master = ctx!.createGain();
    master.gain.value = 0;
    master.connect(ctx!.destination);
  }
  if (stopTimer) clearTimeout(stopTimer);
  stopTimer = null;
  playing = true;
  fade(master, VOLUME, 2);
  void setMood(index);
}

export function stopMusic() {
  if (!ctx || !master || !playing) return;
  playing = false;
  mood = -1;
  fade(master, 0, 3);
  stopTimer = setTimeout(() => {
    for (const p of players.values()) p.source.stop();
    players.clear();
    stopTimer = null;
  }, 3200);
}

// ---------- The guide's voice ----------
// Every line is one MP3 in assets/voice. A line with no file yet is simply skipped (or uses its
// stand-in below), so new recordings can be added at any time: drop the file in and rebuild.
export type Line =
  | "in" | "hold" | "out" //                                     the breath itself
  | "nose" | "topup" | "sigh" | "blow" | "hum" | "whoosh" //     special breaths
  | "measure" | "begin" | "change" | "stress" | "extra" | "almost" | "done"; // the guide

const STAND_IN: Partial<Record<Line, Line>> = { nose: "in", sigh: "out", blow: "out", hum: "out", whoosh: "out" };
const GUIDE = new Set<Line>(["measure", "begin", "change", "stress", "extra", "almost", "done"]);

const voiceFiles = import.meta.glob("../../assets/voice/*.mp3", { query: "?url", import: "default", eager: true }) as Record<string, string>;
const voiceUrl = (line: Line) => Object.entries(voiceFiles).find(([path]) => path.endsWith(`/${line}.mp3`))?.[1];
export const hasLine = (line: Line) => voiceUrl(line) !== undefined;

const clips = new Map<Line, AudioBuffer>();
let speaking: { source: AudioBufferSourceNode; gain: GainNode; until: number; guide: boolean } | null = null;

// load all lines early, so they start exactly on time
export async function loadVoice() {
  unlockSound();
  await Promise.all(
    Object.keys(voiceFiles).map(async (path) => {
      const line = path.split("/").pop()!.replace(".mp3", "") as Line;
      if (!clips.has(line)) clips.set(line, await load(voiceUrl(line)!).catch(() => null as never));
    }),
  );
}

// Says a line. Gives back how long it takes in seconds (0 = nothing was said).
// A guide sentence is never cut off by "breathe in"; that breath is just silent.
export function say(line: Line): number {
  const clip = clips.get(line) ?? (STAND_IN[line] ? clips.get(STAND_IN[line]!) : undefined);
  if (!ctx || !clip || ctx.state !== "running") return 0;
  const guide = GUIDE.has(line);
  const now = ctx.currentTime;
  if (speaking && speaking.until > now) {
    if (speaking.guide && !guide) return 0;
    hush();
  }
  const gain = ctx.createGain();
  gain.connect(ctx.destination);
  const source = ctx.createBufferSource();
  source.buffer = clip;
  source.connect(gain);
  source.start();
  speaking = { source, gain, until: now + clip.duration, guide };
  return clip.duration;
}

// stop talking (with a tiny fade, so there's no click)
export function hush() {
  if (!ctx || !speaking) return;
  const now = ctx.currentTime;
  if (speaking.until > now) {
    speaking.gain.gain.setValueAtTime(1, now);
    speaking.gain.gain.linearRampToValueAtTime(0, now + 0.08);
    speaking.source.stop(now + 0.1);
  }
  speaking = null;
}
