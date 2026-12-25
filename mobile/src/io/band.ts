import { Capacitor } from "@capacitor/core";
import { BleClient, ConnectionPriority } from "@capacitor-community/bluetooth-le";
import { LineReader } from "./lines";

// Talks to the HeartEcho band (ESP32-C3) over Bluetooth LE.
// The band uses the common "Nordic UART" service: a text stream of lines like "BPM:72".
// The same code works in the Android app and in browsers that support Web Bluetooth.
export const SERVICE = "6e400001-b5a3-f393-e0a9-e50e24dcca9e";
export const STREAM = "6e400003-b5a3-f393-e0a9-e50e24dcca9e"; // band → phone
const SEARCH_MS = 12000;

const native = Capacitor.isNativePlatform();

export type BandProblem = "unsupported" | "off" | "denied" | "notFound" | "cancelled" | "failed";
export class BandError extends Error {
  constructor(public problem: BandProblem) {
    super(problem);
  }
}

export const bluetoothPossible = () => native || (typeof navigator !== "undefined" && "bluetooth" in navigator);

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

export class Band {
  private id: string | null = null;
  private wanted = false; // true = we want to be connected (so reconnect if it drops)
  private attempt = 0;
  private recovering = false; // already busy reconnecting
  private decoder = new TextDecoder();
  private reader: LineReader;

  constructor(
    onLine: (line: string) => void,
    private onLink: (link: "on" | "reconnecting" | "none") => void,
  ) {
    this.reader = new LineReader(onLine);
  }

  async connect() {
    if (!bluetoothPossible()) throw new BandError("unsupported");
    const mine = ++this.attempt;
    this.wanted = true;
    try {
      await this.ready();
      const id = native ? await this.search() : (await BleClient.requestDevice({ services: [SERVICE] })).deviceId;
      if (mine !== this.attempt) throw new BandError("cancelled");
      this.id = id;
      await this.open(id);
      if (mine !== this.attempt) {
        await BleClient.disconnect(id).catch(() => {});
        throw new BandError("cancelled");
      }
      this.onLink("on");
    } catch (e) {
      if (mine === this.attempt) this.wanted = false;
      if (e instanceof BandError) throw e;
      const text = String((e as Error)?.message ?? e).toLowerCase();
      if (/cancel|no device selected|user/.test(text)) throw new BandError("cancelled");
      if (/denied|permission/.test(text)) throw new BandError("denied");
      throw new BandError("failed");
    }
  }

  async disconnect() {
    this.wanted = false;
    this.attempt++;
    const id = this.id;
    this.id = null;
    this.onLink("none");
    if (native) await BleClient.stopLEScan().catch(() => {});
    if (id) await BleClient.disconnect(id).catch(() => {});
  }

  // permission + Bluetooth switched on
  private async ready() {
    try {
      await BleClient.initialize({ androidNeverForLocation: true });
    } catch (e) {
      const text = String((e as Error)?.message ?? e).toLowerCase();
      throw new BandError(/unsupport|not available|no ble/.test(text) ? "unsupported" : "denied");
    }
    if (native && !(await BleClient.isEnabled())) {
      await BleClient.requestEnable().catch(() => {
        throw new BandError("off");
      });
    }
  }

  // Android: find the band by itself (no list to pick from). If there are several, the closest one wins.
  private search(): Promise<string> {
    return new Promise((resolve, reject) => {
      const found = new Map<string, number>();
      let settle: ReturnType<typeof setTimeout> | null = null;
      const finish = async (error?: unknown) => {
        clearTimeout(giveUp);
        if (settle) clearTimeout(settle);
        await BleClient.stopLEScan().catch(() => {});
        const best = [...found].sort((a, b) => b[1] - a[1])[0];
        if (best) resolve(best[0]);
        else reject(error ?? new BandError("notFound"));
      };
      const giveUp = setTimeout(finish, SEARCH_MS);
      BleClient.requestLEScan({ services: [SERVICE] }, (r) => {
        found.set(r.device.deviceId, r.rssi ?? -100);
        settle ??= setTimeout(finish, 900); // wait a moment in case a closer one shows up
      }).catch(finish);
    });
  }

  private async open(id: string) {
    this.reader.reset();
    this.decoder = new TextDecoder();
    await BleClient.connect(id, () => void this.dropped(id), { timeout: 10000 });
    await BleClient.startNotifications(id, SERVICE, STREAM, (value) => {
      this.reader.push(this.decoder.decode(value, { stream: true }));
    });
    // Android: ask for a quick connection, so the orb beats together with the heart
    if (Capacitor.getPlatform() === "android") {
      await BleClient.requestConnectionPriority(id, ConnectionPriority.CONNECTION_PRIORITY_HIGH).catch(() => {});
    }
  }

  // The connection dropped by itself → keep trying until it's back (or the user disconnects)
  private async dropped(id: string) {
    if (!this.wanted || this.id !== id || this.recovering) return;
    this.recovering = true;
    try {
      await this.recover(id);
    } finally {
      this.recovering = false;
    }
  }

  private async recover(id: string) {
    const mine = ++this.attempt;
    this.onLink("reconnecting");
    for (let tries = 0; this.wanted && mine === this.attempt; tries++) {
      await wait(Math.min(500 + tries * 500, 4000));
      if (!this.wanted || mine !== this.attempt) return;
      try {
        await this.open(id);
        if (mine === this.attempt) this.onLink("on");
        else await BleClient.disconnect(id).catch(() => {});
        return;
      } catch {
        await BleClient.disconnect(id).catch(() => {}); // clean up, then try again
      }
    }
  }
}
