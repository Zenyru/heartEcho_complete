import type { ReportData } from "@site/types/message";

// Everything is saved on the phone only. Nothing is ever sent anywhere.
export type Settings = { voice: boolean; music: boolean; haptics: boolean; minutes: 1 | 3 | 5 };
export type Saved = { id: number; demo: boolean; report: ReportData };

const SETTINGS = "heartecho-settings";
const HISTORY = "heartecho-history";
const KEEP = 60; // sessions

function read<T>(key: string, fallback: T): T {
  try {
    return (JSON.parse(localStorage.getItem(key) ?? "null") as T) ?? fallback;
  } catch {
    return fallback;
  }
}
function write(key: string, value: unknown) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch {
    /* storage full or blocked: the app still works, it just won't remember */
  }
}

export const loadSettings = (): Settings => ({ voice: true, music: true, haptics: true, minutes: 3, ...read(SETTINGS, {}) });
export const saveSettings = (s: Settings) => write(SETTINGS, s);
export const loadHistory = () => read<Saved[]>(HISTORY, []);
export const saveHistory = (list: Saved[]) => write(HISTORY, list.slice(0, KEEP));
