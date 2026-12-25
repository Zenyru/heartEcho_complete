#pragma once
#include "Wire.h"
#define SSD1306_WHITE 1
#define SSD1306_SWITCHCAPVCC 2
struct Adafruit_SSD1306 { Adafruit_SSD1306(int, int, FakeWire *, int) {} bool begin(int, int, bool, bool) { return true; } void clearDisplay() {} void setTextColor(int) {} void setTextSize(int) {} void setCursor(int, int) {} void print(const char *) {}
  void fillCircle(int, int, int, int) {} void drawCircle(int, int, int, int) {} void fillTriangle(int, int, int, int, int, int, int) {} void drawLine(int, int, int, int, int) {} void display() { fakeMs += 25; } };
