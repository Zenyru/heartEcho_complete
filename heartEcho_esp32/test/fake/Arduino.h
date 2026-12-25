// Pretend Arduino parts, only what the sketch uses, so it can run on a computer.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <deque>
#include <string>
#include <vector>
using std::isnan; using std::max; using std::min;
enum { D1 = 3, D4 = 6, D5 = 7, D10 = 10 };
template <class T> T constrain(T v, T a, T b) { return v < a ? a : v > b ? b : v; }
extern double fakeMs;
extern double fakeGsrMv;
extern std::vector<std::string> usb;
extern std::string air;               // everything sent over Bluetooth
extern long fakeIr(double ms);
inline unsigned long millis() { return (unsigned long)fakeMs; }
inline void delay(int ms) { fakeMs += ms; }
inline int analogReadMilliVolts(int) { return (int)fakeGsrMv; }
struct FakeSerial { void begin(long) {} void println(const char *s) { usb.push_back(s); } };
extern FakeSerial Serial;
