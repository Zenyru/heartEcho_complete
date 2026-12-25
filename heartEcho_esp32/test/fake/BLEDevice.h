#pragma once
#include "Arduino.h"
struct BLEServer; struct BLE2902 {};
struct BLEServerCallbacks { virtual void onConnect(BLEServer *) {} virtual void onDisconnect(BLEServer *) {} virtual ~BLEServerCallbacks() {} };
struct BLECharacteristic { enum { PROPERTY_NOTIFY = 1 }; std::string v; void setValue(uint8_t *p, int n) { v.assign((char *)p, n); } void notify() { air += v; } void addDescriptor(BLE2902 *) {} };
struct BLEService { BLECharacteristic *createCharacteristic(const char *, int) { return new BLECharacteristic; } void start() {} };
struct BLEServer { BLEServerCallbacks *cb; void setCallbacks(BLEServerCallbacks *c) { cb = c; } BLEService *createService(const char *) { return new BLEService; } int getConnId() { return 0; } int getPeerMTU(int) { return 23; } };
struct BLEAdvertising { void addServiceUUID(const char *) {} void setScanResponse(bool) {} };
struct BLEDevice { static int adverts; static void init(const char *) {} static void setMTU(int) {} static BLEServer *createServer() { return new BLEServer; } static BLEAdvertising *getAdvertising() { static BLEAdvertising a; return &a; } static void startAdvertising() { adverts++; } };
