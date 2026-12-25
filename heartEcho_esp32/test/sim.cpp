// Runs the real sketch against a pretend wrist and checks what it sends.
#include "Arduino.h"
#include "Wire.h"
#include "BLEDevice.h"
double fakeMs = 0, fakeGsrMv = 1500;
std::vector<std::string> usb; std::string air; FakeSerial Serial; FakeWire Wire; int BLEDevice::adverts = 0;

static double wantBpm = 70, strength = 500, noise = 15, phase = 0, lastT = 0; static bool worn = true;
static int trueBeats = 0;
long fakeIr(double t) {
  double wobble = 1 + 0.03 * sin(t / 1000 * 2 * M_PI * 0.25);              // breathing changes the rhythm a little
  phase += (t - lastT) / 60000 * wantBpm * wobble; lastT = t;
  if (phase >= 1) { phase -= 1; trueBeats++; }
  if (!worn) return 900 + rand() % 60;
  double pulse = exp(-pow((phase - 0.15) / 0.08, 2)) + 0.4 * exp(-pow((phase - 0.45) / 0.1, 2));
  double drift = 2 * max(strength, 250.0) * sin(t / 1000 * 2 * M_PI * 0.2);                    // breathing: twice as strong as the pulse
  return 110000 + drift - strength * pulse + (rand() % 2001 - 1000) / 1000.0 * noise;
}
#include "../heartEcho_esp32.ino"

static void run(double seconds) { double end = fakeMs + seconds * 1000; while (fakeMs < end) { loop(); fakeMs += 1; } }
static int count(const char *what) { int n = 0; for (auto &l : usb) n += l.rfind(what, 0) == 0; return n; }
static int fails = 0;
static void check(bool ok, const char *what) { printf("%s  %s\n", ok ? "ok  " : "FAIL", what); if (!ok) fails++; }

int main() {
  setup();
  server->cb->onConnect(server);
  for (double rate : {48.0, 60.0, 75.0, 90.0, 112.0, 135.0, 160.0})
    for (double s : {900.0, 250.0}) {
      strength = s; wantBpm = rate; run(12); usb.clear(); trueBeats = 0; run(20);
      double sum = 0, worst = 0; int n = 0;
      for (auto &l : usb) if (l.rfind("BPM:", 0) == 0) { double b = atoi(l.c_str() + 4); sum += b; n++; worst = max(worst, fabs(b - rate)); }
      char msg[120]; snprintf(msg, sizeof msg, "%.0f BPM, pulse size %.0f: average %.1f, worst off by %.0f, %d of %d beats", rate, s, n ? sum / n : 0, worst, count("BEAT"), trueBeats);
      check(n && fabs(sum / n - rate) <= 2 && worst <= 5 && abs(count("BEAT") - trueBeats) <= 2, msg);
    }
  usb.clear(); run(10);
  check(abs(count("W:") - 500) <= 8, "50 wave points a second, none lost");
  check(count("GSR:") >= 9 && count("ROOM:27.4,66") >= 9, "skin and room once a second");

  worn = false; usb.clear(); run(10);
  check(count("NOFINGER") == 1 && count("BEAT") <= 1, "band off: says NOFINGER once, no fake beats");
  worn = true; wantBpm = 72; usb.clear(); run(8);
  check(count("BPM:") > 2, "band back on: pulse found within 8 s");
  strength = 0; run(6); usb.clear(); run(30);
  check(count("BEAT") == 0, "skin without a pulse (only noise and drift): no fake beats");

  strength = 500; run(10); Wire.present = false; usb.clear(); run(5);
  check(count("NOFINGER") == 1, "loose wire: says NOFINGER");
  Wire.present = true; run(10); usb.clear(); run(5); check(count("BPM:") > 2, "wire fixed: works again by itself");

  usb.clear(); flushToPhone(); air.clear(); run(5); flushToPhone();
  std::string all; for (auto &l : usb) all += l + "\n";
  check(all == air, "Bluetooth text is exactly the USB text");
  int a = BLEDevice::adverts; server->cb->onDisconnect(server); run(1);
  check(BLEDevice::adverts == a + 1, "phone left: visible again");
  printf(fails ? "%d FAILED\n" : "all good\n", fails);
  return fails != 0;
}
