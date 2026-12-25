#pragma once
#define DHT11 11
struct DHT { DHT(int, int) {} void begin() {} float readTemperature() { fakeMs += 24; return 27.4f; } float readHumidity() { return 66; } };
