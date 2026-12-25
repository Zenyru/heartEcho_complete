// =====================================================================================
// HeartEcho band: Seeed XIAO ESP32C3
// Reads the heart (MAX30102), the skin (Grove GSR) and the room (DHT11), shows the heart
// rate on the OLED, and sends everything to the phone app over Bluetooth.
//
// The band sends the same lines as the Arduino version, over Bluetooth AND over USB.
// So the phone app works without a cable, and the website still works with one:
//     BEAT              a heartbeat, right now
//     BPM:72            heart rate, sent with every beat
//     W:-35             the pulse wave, 50 times a second
//     GSR:430           skin response, once a second (higher = more sweat)
//     ROOM:27.4,68      temperature and humidity, once a second
//     NOFINGER          no pulse (the band is off, or moving too much)
//
// WIRING (the same as the HeartEcho build guide)
//     OLED + MAX30102   SDA -> D4,  SCL -> D5,  VCC -> 3V3,  GND -> GND
//     GSR signal        D1          (power it from 3V3, never 5V: the ESP32 pins can't take 5V)
//     DHT11 data        D10
//
// BEFORE YOU UPLOAD (Arduino IDE)
//     1. File > Preferences > Additional boards manager URLs, paste:
//        https://espressif.github.io/arduino-esp32/package_esp32_index.json
//     2. Tools > Board > Boards Manager > find "esp32" by Espressif Systems, choose
//        version 3.3.0, install. (Not version 4: its Bluetooth library is different)
//     3. Tools > Board > esp32 > XIAO_ESP32C3
//     4. Tools > Partition Scheme > "Huge APP" (Bluetooth needs the space)
//     5. Library Manager: install "Adafruit SSD1306" (say yes to "install all")
//        and "DHT sensor library" by Adafruit
//     Bluetooth is already built in. The MAX30102 needs no library: the code for it is below.
// =====================================================================================
#include <Wire.h>
#include <BLEDevice.h>
#include <BLEServer.h>
#include <BLE2902.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>

// ---------- Settings ----------
#define DEBUG 0                       // 1 = also print the raw numbers over USB (to check the sensor)
const int SDA_PIN = D4;
const int SCL_PIN = D5;
const int GSR_PIN = D1;
const int DHT_PIN = D10;
const float TEMP_OFFSET = 0.0;        // if the room sensor is a bit wrong, correct it here

// The Grove GSR gives a LOWER number when you sweat. The app wants higher = more sweat, so we flip it.
// Test: take a sharp breath in. The GSR number should go UP. If it goes down, change this to false.
const bool GSR_FLIP = true;

const uint8_t LED_POWER = 0x24;       // pulse sensor light, about 7 mA. Weak signal? Try 0x3F (brighter)
const long SKIN_LEVEL = 30000;        // less reflected light than this = the sensor isn't on skin

// ---------- Bluetooth: the common "Nordic UART" text service ----------
#define SERVICE_ID "6e400001-b5a3-f393-e0a9-e50e24dcca9e"
#define STREAM_ID  "6e400003-b5a3-f393-e0a9-e50e24dcca9e"
BLEServer *server = nullptr;
BLECharacteristic *stream = nullptr;
volatile bool phoneOn = false;
volatile bool phoneLeft = false;      // the phone just disconnected → become visible again
unsigned long leftAt = 0;

class PhoneEvents : public BLEServerCallbacks {
  void onConnect(BLEServer *) { phoneOn = true; }
  void onDisconnect(BLEServer *) { phoneOn = false; phoneLeft = true; }
};

// Lines are collected and sent together a few times a second. That's much lighter for Bluetooth
// than one message per line, and nobody can feel a 40 ms delay.
char outbox[512];
int outLen = 0;
unsigned long lastFlush = 0;

void flushToPhone() {
  if (outLen == 0) return;
  if (phoneOn) {
    int room = 20;                                        // every phone accepts at least 20 letters
    int mtu = server->getPeerMTU(server->getConnId());    // most accept far more
    if (mtu > 23) room = min(mtu - 3, 180);
    for (int i = 0; i < outLen; i += room) {
      stream->setValue((uint8_t *)outbox + i, min(room, outLen - i));
      stream->notify();
    }
  }
  outLen = 0;
}

void sendLine(const char *text) {
  Serial.println(text);                                   // USB → the website
  int n = strlen(text);
  if (n + 1 > (int)sizeof(outbox)) return;
  if (outLen + n + 1 > (int)sizeof(outbox)) flushToPhone();
  memcpy(outbox + outLen, text, n);
  outbox[outLen + n] = '\n';
  outLen += n + 1;
}

void sendNumber(const char *name, long value) {
  char line[32];
  snprintf(line, sizeof(line), "%s:%ld", name, value);
  sendLine(line);
}

// ---------- MAX30102 pulse sensor ----------
// It shines infrared light into the skin 400 times a second, averages every 4 readings,
// and keeps the results (100 a second) in its own small memory until we collect them.
const uint8_t MAX_ADDRESS = 0x57;
bool pulseSensorOk = false;

bool maxWrite(uint8_t reg, uint8_t value) {
  Wire.beginTransmission(MAX_ADDRESS);
  Wire.write(reg);
  Wire.write(value);
  return Wire.endTransmission() == 0;
}

int maxRead(uint8_t reg) {
  Wire.beginTransmission(MAX_ADDRESS);
  Wire.write(reg);
  if (Wire.endTransmission(false) != 0) return -1;
  if (Wire.requestFrom((int)MAX_ADDRESS, 1) != 1) return -1;
  return Wire.read();
}

bool pulseSensorStart() {
  if (maxRead(0xFF) != 0x15) return false;                // 0xFF = "who are you?", 0x15 = MAX30102
  maxWrite(0x09, 0x40);                                   // restart it
  delay(50);
  maxWrite(0x08, 0x50);                                   // average 4 readings, keep going when full
  maxWrite(0x0A, 0x2F);                                   // range 4096 nA, 400 readings/s, 18-bit
  maxWrite(0x0C, LED_POWER);                              // red light
  maxWrite(0x0D, LED_POWER);                              // infrared light
  maxWrite(0x04, 0); maxWrite(0x05, 0); maxWrite(0x06, 0); // empty its memory
  return maxWrite(0x09, 0x03);                            // go: red + infrared
}

// ---------- Finding the heartbeat ----------
// 1. Remove the slow drift, so only the heartbeat wave is left (centred on 0).
// 2. Every half second, slide the last 4 seconds over themselves and see after how long the
//    wave repeats. That time is one heartbeat. It's steadier than counting peaks.
// 3. Watch the wave cross its middle to catch the exact moment of every beat.
const int N = 200;                    // 4 seconds of wave, 50 points a second
const int MIN_WINDOW = 150;           // first answer after 3 seconds
const int MIN_LAG = 16;               // 16 x 20 ms = 187 BPM is the fastest we look for
const int MAX_LAG = 75;               // 75 x 20 ms = 40 BPM is the slowest
const int MIN_AMPLITUDE = 40;         // a wave smaller than this is only noise

int wave[N];
int waveIndex = 0, waveCount = 0;
float level = -1;                     // the slow drift (pressure, breathing)
float level2 = 0;                     // what's left of the drift after removing it once
float smoothWave = 0;
bool halfStep = false;
float peak = 0, trough = 0;
bool rising = false;
float score[MAX_LAG + 2];

unsigned long sampleMs = 0;           // time counted in sensor readings (10 ms each), so it's always exact
unsigned long lastBeat = 0, beatGap = 0, lastGood = 0, weakSince = 0, lastSearch = 0;
int bpms[5], bpmCount = 0, bpmIndex = 0, lastResult = 0, bpm = 0;
bool pulseOn = false;
unsigned long beatShownAt = 0;        // for the little heart on the OLED

int medianBpm() {
  int s[5];
  for (int i = 0; i < bpmCount; i++) s[i] = bpms[i];
  for (int i = 0; i < bpmCount; i++)
    for (int j = i + 1; j < bpmCount; j++)
      if (s[j] < s[i]) { int t = s[i]; s[i] = s[j]; s[j] = t; }
  return s[bpmCount / 2];
}

void forgetPulse() {
  pulseOn = false;
  bpmCount = bpmIndex = bpm = 0;
  beatGap = 0;
  waveCount = 0;
  lastBeat = lastGood = sampleMs;
  weakSince = 0;
}

void findRhythm() {
  int start = (waveIndex - waveCount + N) % N;
  long sum = 0;
  for (int i = 0; i < waveCount; i++) sum += wave[(start + i) % N];
  int mean = sum / waveCount;

  for (int lag = MIN_LAG - 1; lag <= MAX_LAG + 1; lag++) {
    float match = 0, a2 = 0, b2 = 0;
    int ia = start, ib = (start + lag) % N;
    for (int i = 0; i + lag < waveCount; i++) {
      float a = wave[ia] - mean, b = wave[ib] - mean;
      match += a * b; a2 += a * a; b2 += b * b;
      if (++ia >= N) ia = 0;
      if (++ib >= N) ib = 0;
    }
    score[lag] = match / (sqrtf(a2 * b2) + 1);
  }

  int best = MIN_LAG;
  for (int L = MIN_LAG; L <= MAX_LAG; L++) if (score[L] > score[best]) best = L;
  // The wave also repeats after TWO beats. If half that time matches almost as well, that's the real beat.
  int half = 0;
  for (int L = max(MIN_LAG, best / 2 - 2); L <= best / 2 + 2; L++) if (half == 0 || score[L] > score[half]) half = L;
  if (half > MIN_LAG && score[half] > score[best] * 0.85 && score[half] >= score[half - 1] && score[half] >= score[half + 1]) best = half;
  // Stay near the last answer when it's almost as good
  if (beatGap) {
    int prev = beatGap / 20, near = 0;
    for (int L = max(MIN_LAG, prev * 8 / 10); L <= min(MAX_LAG, prev * 12 / 10); L++)
      if (near == 0 || score[L] > score[near]) near = L;
    if (near && score[near] >= score[best] * 0.85) best = near;
  }

  // A real pulse has a clear peak, with a dip before it. Slow drift doesn't.
  if (best <= MIN_LAG || best >= MAX_LAG || score[best] < score[best - 1] || score[best] < score[best + 1]) return;
  float lowest = score[best];
  for (int L = MIN_LAG; L < best; L++) if (score[L] < lowest) lowest = score[L];
  if (score[best] - lowest < 0.3 || score[best] < 0.5) return;

  float a = score[best - 1], b = score[best], c = score[best + 1];
  float curve = a - 2 * b + c;
  float shift = curve != 0 ? constrain(0.5f * (a - c) / curve, -0.5f, 0.5f) : 0;
  float gap = (best + shift) * 20;                        // milliseconds per beat
  int result = (int)(60000 / gap + 0.5f);

  // Two answers in a row must agree (within 12%) before we trust a new pulse
  if (!pulseOn && bpmCount > 0 && abs(result - lastResult) > lastResult * 12 / 100) bpmCount = bpmIndex = 0;
  lastResult = result;
  beatGap = (unsigned long)gap;
  bpms[bpmIndex] = result;
  bpmIndex = (bpmIndex + 1) % 5;
  if (bpmCount < 5) bpmCount++;
  bpm = medianBpm();
  lastGood = sampleMs;
  if (bpmCount >= 2 && !pulseOn) { pulseOn = true; lastBeat = sampleMs; }
}

// one reading from the pulse sensor (100 a second)
void pulseSample(long ir) {
  sampleMs += 10;

  if (ir < SKIN_LEVEL) {                                  // not on skin
    if (pulseOn) sendLine("NOFINGER");
    forgetPulse();
    level = -1;
    peak = trough = smoothWave = 0;
    return;
  }
  if (level < 0) { level = ir; level2 = smoothWave = 0; }
  level += (ir - level) / 30.0f;                          // follows the drift, about 0.3 s behind
  float clean = level - ir;                               // more blood = less light, so this flips it upright
  level2 += (clean - level2) / 30.0f;                     // remove drift a second time: breathing is stronger
  clean -= level2;                                        // than the pulse, once isn't enough
  smoothWave += (clean - smoothWave) * 0.4f;              // a little less noise
  int p = (int)constrain(smoothWave, -9999.0f, 9999.0f);

  // a wrist that moves makes a huge jump: let the limits shrink back quickly after it
  if (p > peak) peak = p; else peak -= (peak - p) / 100.0f;
  if (p < trough) trough = p; else trough += (p - trough) / 100.0f;
  float amplitude = peak - trough;
  float middle = trough + amplitude / 2;
  float margin = amplitude / 6;

  halfStep = !halfStep;
  if (halfStep) {                                         // every 20 ms
    wave[waveIndex] = p;
    waveIndex = (waveIndex + 1) % N;
    if (waveCount < N) waveCount++;
    sendNumber("W", p);
  }

  if (waveCount >= MIN_WINDOW && amplitude >= MIN_AMPLITUDE && sampleMs - lastSearch >= 500) {
    lastSearch = sampleMs;
    findRhythm();
  }

  // the wave rises clearly above its middle, and not too soon after the last beat → a heartbeat
  unsigned long tooSoon = beatGap ? beatGap * 6 / 10 : 330;
  if (!rising && p > middle + margin && amplitude >= MIN_AMPLITUDE && sampleMs - lastBeat > tooSoon) {
    rising = true;
    lastBeat = sampleMs;
    if (pulseOn) {
      sendLine("BEAT");
      sendNumber("BPM", bpm);
      flushToPhone();                                     // a beat goes out straight away
      beatShownAt = millis();
    }
  }
  if (rising && p < middle - margin) rising = false;

  // is the pulse really gone? (one small dip doesn't count)
  if (amplitude >= MIN_AMPLITUDE) weakSince = 0;
  else if (weakSince == 0) weakSince = sampleMs;
  bool gone = (weakSince && sampleMs - weakSince > 1500) || sampleMs - lastBeat > 3000 || sampleMs - lastGood > 5000;
  if (pulseOn && gone) {
    sendLine("NOFINGER");
    forgetPulse();
  }
}

// collect everything the pulse sensor has saved up
void readPulse() {
  int w = maxRead(0x04), r = maxRead(0x06), missed = maxRead(0x05);
  if (w < 0 || r < 0) { pulseSensorOk = false; return; }  // a wire came loose
  int count = (w - r) & 31;
  if (count == 0 && missed > 0) count = 32;               // completely full
  while (count > 0) {
    int n = min(count, 16);
    Wire.beginTransmission(MAX_ADDRESS);
    Wire.write(0x07);
    Wire.endTransmission(false);
    if (Wire.requestFrom((int)MAX_ADDRESS, n * 6) != n * 6) return;
    for (int i = 0; i < n; i++) {
      for (int k = 0; k < 3; k++) Wire.read();            // red light: not needed
      long ir = Wire.read() & 0x03;
      ir = (ir << 8) | Wire.read();
      ir = (ir << 8) | Wire.read();
      pulseSample(ir);
    }
    count -= n;
  }
}

// ---------- Skin and room ----------
DHT dht(DHT_PIN, DHT11);
float gsr = -1, temperature = 0, humidity = 0;
bool roomOk = false;

void readSkin() {
  long mv = 0;
  for (int i = 0; i < 8; i++) mv += analogReadMilliVolts(GSR_PIN);
  float g = constrain(mv / 8.0f * 1023.0f / 3300.0f, 0.0f, 1023.0f); // same 0-1023 scale as the Arduino
  if (GSR_FLIP) g = 1023 - g;
  gsr = gsr < 0 ? g : gsr * 0.9f + g * 0.1f;
}

void readRoom() {
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (!isnan(t) && !isnan(h)) { temperature = t + TEMP_OFFSET; humidity = h; roomOk = true; }
}

// ---------- OLED ----------
Adafruit_SSD1306 oled(128, 64, &Wire, -1);
bool oledOk = false;

void centred(const char *text, int y, int size) {
  oled.setTextSize(size);
  oled.setCursor((128 - (int)strlen(text) * 6 * size + size) / 2, y);
  oled.print(text);
}

void drawHeart(int x, int y, int r) {
  oled.fillCircle(x - r, y, r, SSD1306_WHITE);
  oled.fillCircle(x + r, y, r, SSD1306_WHITE);
  oled.fillTriangle(x - 2 * r, y + r / 2, x + 2 * r, y + r / 2, x, y + 3 * r, SSD1306_WHITE);
}

void drawScreen() {
  oled.clearDisplay();
  oled.setTextColor(SSD1306_WHITE);
  if (phoneOn) oled.fillCircle(123, 4, 3, SSD1306_WHITE); // full dot = phone connected
  else oled.drawCircle(123, 4, 3, SSD1306_WHITE);

  if (!pulseSensorOk) {
    centred("Check the", 18, 1);
    centred("pulse sensor", 32, 1);
  } else if (!pulseOn) {
    centred("HeartEcho", 16, 2);
    centred("Keep still", 44, 1);
  } else {
    char text[8];
    snprintf(text, sizeof(text), "%d", bpm);
    oled.setTextSize(4);
    oled.setCursor(bpm > 99 ? 46 : 58, 2);
    oled.print(text);
    drawHeart(22, 12, millis() - beatShownAt < 180 ? 7 : 5);
    // the last 128 points of the wave
    float range = max(peak - trough, 1.0f);
    int before = 0;
    for (int x = 0; x < 128 && x < waveCount; x++) {
      int v = wave[(waveIndex - 1 - x + 2 * N) % N];
      int y = 63 - constrain((int)((v - trough) / range * 24), 0, 24);
      if (x > 0) oled.drawLine(128 - x, before, 127 - x, y, SSD1306_WHITE);
      before = y;
    }
  }
  oled.display();
}

// ---------- Start ----------
unsigned long lastSkin = 0, lastRoom = 0, lastSecond = 0, lastScreen = 0, lastRetry = 0;

void setup() {
  Serial.begin(115200);
#if ARDUINO_USB_CDC_ON_BOOT
  Serial.setTxTimeoutMs(0);                               // no cable? then don't wait for one
#endif
  Wire.begin(SDA_PIN, SCL_PIN);
  Wire.setClock(400000);
  oledOk = oled.begin(SSD1306_SWITCHCAPVCC, 0x3C, true, false);
  if (oledOk) drawScreen();
  pulseSensorOk = pulseSensorStart();
  dht.begin();

  BLEDevice::init("HeartEcho");
  BLEDevice::setMTU(247);
  server = BLEDevice::createServer();
  server->setCallbacks(new PhoneEvents());
  BLEService *service = server->createService(SERVICE_ID);
  stream = service->createCharacteristic(STREAM_ID, BLECharacteristic::PROPERTY_NOTIFY);
#ifndef CONFIG_NIMBLE_ENABLED
  stream->addDescriptor(new BLE2902());                   // lets the phone switch the stream on (newer versions do it by themselves)
#endif
  service->start();
  BLEAdvertising *advertising = BLEDevice::getAdvertising();
  advertising->addServiceUUID(SERVICE_ID);                // this is how the app finds the band
  advertising->setScanResponse(true);
  BLEDevice::startAdvertising();
  sendLine("READY");
}

// ---------- Over and over ----------
void loop() {
  unsigned long now = millis();

  if (pulseSensorOk) readPulse();
  else if (now - lastRetry >= 2000) {                     // sensor missing → keep trying
    lastRetry = now;
    if (pulseOn) { sendLine("NOFINGER"); forgetPulse(); }
    pulseSensorOk = pulseSensorStart();
  }

  if (now - lastSkin >= 50) { lastSkin = now; readSkin(); }

  if (now - lastSecond >= 1000) {
    lastSecond = now;
    sendNumber("GSR", (long)(gsr + 0.5f));
    if (roomOk) {
      char line[32];
      snprintf(line, sizeof(line), "ROOM:%.1f,%.0f", temperature, humidity);
      sendLine(line);
    }
#if DEBUG
    Serial.printf("DBG light=%.0f wave=%.0f need>=%d bpm=%d pulse=%d\n", level, peak - trough, MIN_AMPLITUDE, bpm, pulseOn);
#endif
  }

  if (now - lastRoom >= 3000) { lastRoom = now; readRoom(); }
  if (oledOk && now - lastScreen >= 120) { lastScreen = now; drawScreen(); }
  if (now - lastFlush >= 40) { lastFlush = now; flushToPhone(); }

  if (phoneLeft) {                                        // phone gone → let it find us again
    phoneLeft = false;
    leftAt = now ? now : 1;
  }
  if (leftAt && now - leftAt >= 300) {
    leftAt = 0;
    BLEDevice::startAdvertising();
  }
  delay(2);                                               // give Bluetooth its share of the chip
}
