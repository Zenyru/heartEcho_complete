#pragma once
#include "Arduino.h"
// Pretend I2C bus with a MAX30102 on it: a 32-place memory, one new reading every 10 ms
struct FakeWire {
  uint8_t reg[256] = {}; uint8_t ptr = 0; bool first = true, present = true, running = false;
  long fifo[32]; int w = 0, r = 0, over = 0; double nextAt = 0; std::deque<uint8_t> out;
  void begin(int, int) { reg[0xFF] = 0x15; }
  void setClock(long) {}
  void fill() {
    if (!running) { nextAt = fakeMs + 10; return; }
    for (; nextAt <= fakeMs; nextAt += 10) {
      if (full) { over = min(over + 1, 31); r = (r + 1) & 31; }
      fifo[w] = fakeIr(nextAt); w = (w + 1) & 31; full = (w == r);
    }
  }
  bool full = false;
  void beginTransmission(int) { first = true; fill(); }
  void write(int v) {
    if (first) { ptr = v; first = false; return; }
    reg[ptr] = v;
    if (ptr == 0x04) w = v;
    if (ptr == 0x06) { r = v; full = false; }
    if (ptr == 0x05) over = v;
    if (ptr == 0x09) running = (v == 0x03);
  }
  int endTransmission(bool = true) { return present ? 0 : 2; }
  int requestFrom(int, int n) {
    if (!present) return 0;
    out.clear();
    fakeMs += n * 0.025;                                     // reading takes time, like the real bus
    if (ptr == 0x07) for (int i = 0; i < n / 6; i++) {
      long v = fifo[r]; r = (r + 1) & 31; full = false; over = 0;
      for (long x : {v, v}) { out.push_back(x >> 16); out.push_back(x >> 8); out.push_back(x); }
    } else out.push_back(ptr == 0x04 ? w : ptr == 0x06 ? r : ptr == 0x05 ? over : reg[ptr]);
    return n;
  }
  int read() { int v = out.front(); out.pop_front(); return v; }
};
extern FakeWire Wire;
