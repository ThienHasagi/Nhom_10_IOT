#include <Arduino.h>
#include "secrets.h"
#define BLYNK_PRINT Serial
// Instantiate our own client to bound individual TCP connect attempts.
#define NO_GLOBAL_BLYNK
#include <WiFi.h>
#include <WiFiClient.h>
#include <BlynkSimpleEsp32.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <Preferences.h>
#include <time.h>
#include "measurement.h"

WiFiClient cloudClient;
BlynkEsp32Client cloudTransport(cloudClient);
BlynkWifi Blynk(cloudTransport);
LiquidCrystal_I2C lcd(0x27, 16, 2);
Preferences storage;
BlynkTimer timer;

constexpr uint8_t MQ3_PIN = 36;
constexpr uint8_t LED_PIN = 26;
constexpr uint8_t QUEUE_CAPACITY = 16;
constexpr uint32_t EVENT_INTERVAL_MS = 60000;
constexpr uint32_t RECONNECT_INTERVAL_MS = 15000;
constexpr uint32_t QUEUE_MAGIC = 0x4D513301;
constexpr char EVENT_CODE[] = "canh_bao_nong_do_con";

struct Alert {
  int32_t adc;
  int32_t index;
  int32_t threshold;
  int64_t epoch;
  uint32_t uptimeSeconds;
  uint32_t bootId;
};
struct AlertQueue {
  uint32_t magic;
  uint32_t count;
  uint32_t dropped;
  Alert items[QUEUE_CAPACITY];
};
AlertQueue alerts{};
bool storageReady = false;
bool measuring = true;  // First boot works offline; later boots restore saved state.
bool alarmActive = false;
bool hasSample = false;
bool attemptedEvent = false;
bool wasWifiConnected = false;
int thresholdIndex = 50;
int adcValue = 0;
int indexValue = 0;
uint32_t lastEventAttempt = 0;
uint32_t lastConnectionAttempt = 0;
uint32_t lastWifiAttempt = 0;
uint32_t bootId = 0;

void saveQueue() {
  if (!storageReady || storage.putBytes("alerts", &alerts, sizeof(alerts)) != sizeof(alerts)) {
    Serial.println("WARN: alert queue is not persisted");
  }
}

void lcdLine(uint8_t row, const char* text) {
  char padded[17];
  snprintf(padded, sizeof(padded), "%-16.16s", text);
  lcd.setCursor(0, row);
  lcd.print(padded);
}

void renderDisplay() {
  if (!measuring) {
    lcdLine(0, "HE THONG: TAT");
    lcdLine(1, "Bat lai: Blynk");
    return;
  }
  char line[17];
  if (!hasSample) {
    lcdLine(0, "DANG CHO MAU...");
  } else {
    snprintf(line, sizeof(line), "MQ3:%3d ADC:%4d", indexValue, adcValue);
    lcdLine(0, line);
  }
  snprintf(line, sizeof(line), "%s N:%d", alarmActive ? "CANH BAO" : "DANG DO", thresholdIndex);
  lcdLine(1, line);
}

void publishState() {
  if (!Blynk.connected()) return;
  Blynk.virtualWrite(V3, alarmActive ? 255 : 0);
  Blynk.virtualWrite(V4, measuring ? 1 : 0);
  // V1/V5 retain the last sample while OFF; V4 indicates whether it is live.
  if (hasSample) {
    Blynk.virtualWrite(V1, indexValue);
    Blynk.virtualWrite(V5, adcValue);
  }
}

void enqueueAlert() {
  if (alerts.count >= QUEUE_CAPACITY) {
    // Keep the earliest pending records rather than silently overwrite them.
    ++alerts.dropped;
    saveQueue();
    Serial.printf("WARN: queue full; dropped alerts=%lu\n", static_cast<unsigned long>(alerts.dropped));
    return;
  }
  const time_t now = time(nullptr);
  Alert& alert = alerts.items[alerts.count++];
  alert = {};
  alert.adc = adcValue;
  alert.index = indexValue;
  alert.threshold = thresholdIndex;
  alert.epoch = now >= 1700000000 ? static_cast<int64_t>(now) : 0;
  alert.uptimeSeconds = millis() / 1000;
  alert.bootId = bootId;
  saveQueue();
  Serial.printf("Alert queued: index=%d threshold=%d pending=%lu\n", indexValue,
                thresholdIndex, static_cast<unsigned long>(alerts.count));
}

void updateAlarm() {
  const bool next = alarmState(alarmActive, indexValue, thresholdIndex);
  if (next && !alarmActive) enqueueAlert();
  alarmActive = next;
  digitalWrite(LED_PIN, alarmActive ? HIGH : LOW);
}

BLYNK_WRITE(V0) {
  const int requested = param.asInt();
  if (requested != 0 && requested != 1) return;
  const bool enabled = requested == 1;
  if (enabled != measuring) {
    measuring = enabled;
    if (storageReady && storage.putBool("enabled", measuring) != 1) {
      Serial.println("WARN: cannot persist enabled state");
    }
    hasSample = false;
    alarmActive = false;
    digitalWrite(LED_PIN, LOW);
    Serial.printf("System: %s\n", measuring ? "ON" : "OFF");
  }
  publishState();
  renderDisplay();
}

BLYNK_WRITE(V2) {
  const int requested = param.asInt();
  if (requested < 0 || requested > 500) {
    Blynk.virtualWrite(V2, thresholdIndex);
    Serial.println("Rejected threshold outside 0..500");
    return;
  }
  if (requested != thresholdIndex) {
    thresholdIndex = requested;
    if (storageReady && storage.putInt("threshold", thresholdIndex) != sizeof(int32_t)) {
      Serial.println("WARN: cannot persist threshold");
    }
    // Re-evaluate only on the next fresh sensor sample.
    Serial.printf("Threshold index: %d\n", thresholdIndex);
  }
  renderDisplay();
}

BLYNK_CONNECTED() {
  Serial.println("Blynk connected; requesting V0/V2");
  Blynk.syncVirtual(V0, V2);
  publishState();
}

void sampleSensor() {
  if (!measuring) return;
  uint32_t total = 0;
  for (int i = 0; i < 16; ++i) total += analogRead(MQ3_PIN);
  adcValue = static_cast<int>(total / 16);
  indexValue = mq3Index(adcValue);
  hasSample = true;
  updateAlarm();
  Serial.printf("MQ3 ADC: %d -> Index: %d threshold=%d alarm=%d\n",
                adcValue, indexValue, thresholdIndex, alarmActive);
  renderDisplay();
}

void flushOneAlert() {
  if (!Blynk.connected() || alerts.count == 0) return;
  if (attemptedEvent && static_cast<uint32_t>(millis() - lastEventAttempt) < EVENT_INTERVAL_MS) return;
  const Alert alert = alerts.items[0];
  char description[240];
  if (alert.epoch != 0) {
    snprintf(description, sizeof(description),
             "Vuot nguong MQ3: chi so=%ld, nguong=%ld, ADC=%ld; UTC epoch=%lld. Chua hieu chuan BAC.",
             static_cast<long>(alert.index), static_cast<long>(alert.threshold),
             static_cast<long>(alert.adc), static_cast<long long>(alert.epoch));
  } else {
    snprintf(description, sizeof(description),
             "Vuot nguong MQ3: chi so=%ld, nguong=%ld, ADC=%ld; boot=%08lx, uptime=%lus (chua dong bo gio). Chua hieu chuan BAC.",
             static_cast<long>(alert.index), static_cast<long>(alert.threshold),
             static_cast<long>(alert.adc), static_cast<unsigned long>(alert.bootId),
             static_cast<unsigned long>(alert.uptimeSeconds));
  }
  attemptedEvent = true;
  lastEventAttempt = millis();
  Blynk.logEvent(EVENT_CODE, description);
  // logEvent has no per-event application acknowledgement. Do NOT claim delivery.
  Serial.println("Event submitted to Blynk API (delivery not confirmed)");
  for (uint32_t i = 1; i < alerts.count; ++i) alerts.items[i - 1] = alerts.items[i];
  alerts.items[--alerts.count] = {};
  saveQueue();
}

void serviceNetwork() {
  const bool wifiConnected = WiFi.status() == WL_CONNECTED;
  if (wifiConnected != wasWifiConnected) {
    Serial.println(wifiConnected ? "WiFi connected" : "WiFi disconnected");
    wasWifiConnected = wifiConnected;
    if (!wifiConnected) Blynk.disconnect();
  }
  if (!wifiConnected) {
    if (static_cast<uint32_t>(millis() - lastWifiAttempt) >= 30000) {
      lastWifiAttempt = millis();
      WiFi.reconnect();
    }
    return;
  }
  if (Blynk.connected()) {
    Blynk.run();
  } else if (static_cast<uint32_t>(millis() - lastConnectionAttempt) >= RECONNECT_INTERVAL_MS) {
    lastConnectionAttempt = millis();
    Blynk.connect(1000);
    // TCP/DNS and library work may still delay this single-threaded loop.
  }
}

void setup() {
  Serial.begin(115200);
  Serial.println("MQ3 remote control firmware v1.0 (uncalibrated index)");
  bootId = esp_random();
  pinMode(MQ3_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  analogReadResolution(12);
  analogSetPinAttenuation(MQ3_PIN, ADC_11db);
  Wire.begin(21, 22);
  lcd.init();
  lcd.backlight();
  storageReady = storage.begin("mq3remote", false);
  if (storageReady) {
    measuring = storage.getBool("enabled", true);
    thresholdIndex = storage.getInt("threshold", 50);
    if (thresholdIndex < 0 || thresholdIndex > 500) thresholdIndex = 50;
    if (storage.getBytesLength("alerts") == sizeof(alerts)) {
      storage.getBytes("alerts", &alerts, sizeof(alerts));
    }
  }
  if (alerts.magic != QUEUE_MAGIC || alerts.count > QUEUE_CAPACITY) {
    alerts = {};
    alerts.magic = QUEUE_MAGIC;
  }
  if (!storageReady) Serial.println("WARN: NVS unavailable; settings and alerts are RAM only");
  renderDisplay();
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  lastWifiAttempt = millis();
  configTime(0, 0, "pool.ntp.org", "time.google.com");
  Blynk.config(BLYNK_AUTH_TOKEN);
  cloudClient.setConnectionTimeout(1000);
  lastConnectionAttempt = millis() - RECONNECT_INTERVAL_MS;
  timer.setInterval(500L, sampleSensor);
  timer.setInterval(2000L, publishState);
}

void loop() {
  timer.run();
  serviceNetwork();
  flushOneAlert();
  delay(1);
}
