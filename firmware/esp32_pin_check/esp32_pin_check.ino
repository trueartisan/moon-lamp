// ESP32 PIN CHECK for lamp board v2
// Why: the old amp burned while it was connected to pins 47, 48 and 21. This finds out if the ESP32's pins survived.
// Before you start: NOTHING is connected to the ESP32 except the USB cable (port marked COM).
// Upload, open the Serial Monitor at 115200, and read the last line. The check repeats every 5 seconds.

#include "driver/gpio.h"

struct Pin { uint8_t gpio; const char *job; };

// every ESP32 pin that lamp board v2 uses
const Pin PINS[] = {
  {47, "amp BCLK    (was on the burned amp)"},
  {21, "amp DIN     (was on the burned amp)"},
  {48, "amp mute    (was on the burned amp)"},
  {38, "amp LRC"},
  { 4, "LED strip data"},
  { 5, "screen DIN"}, { 6, "screen CLK"}, { 7, "screen CS"}, {15, "screen DC"}, {16, "screen RST"}, {17, "screen BL"},
  {10, "SD card CS"}, {11, "SD card MOSI"}, {12, "SD card CLK"}, {13, "SD card MISO"},
  { 9, "motion sensor"},
  { 8, "5 V sensor"},
  {42, "mic SCK"}, {41, "mic WS"}, {40, "mic SD"},
  { 1, "spare BCK"}, { 2, "spare LRC"}, {39, "spare DIN"},
};
const int N = sizeof(PINS) / sizeof(PINS[0]);

// read a pin a moment after it was set, so it has time to settle
int settled(uint8_t gpio) { delay(2); return digitalRead(gpio); }

void setup() {
  Serial.begin(115200);
  delay(1500);
}

void loop() {
  int bad = 0;
  Serial.println();
  Serial.println("=== ESP32 pin check, only the USB cable may be connected ===");

  for (int i = 0; i < N; i++) {
    uint8_t p = PINS[i].gpio;
    String fault = "";

    // 1) Does the pin rise and fall by itself? A burned pin is often stuck at one side.
    pinMode(p, INPUT_PULLUP);    if (settled(p) != HIGH) fault += " stuck low;";
    pinMode(p, INPUT_PULLDOWN);  if (settled(p) != LOW)  fault += " stuck high;";

    // 2) Can the pin push high and pull low? It has to win against the chip's own weak resistor pulling the other way.
    //    Without that resistor a burned, dead output could look fine.
    pinMode(p, OUTPUT);
    gpio_pullup_dis((gpio_num_t)p);   gpio_pulldown_en((gpio_num_t)p);
    digitalWrite(p, HIGH);       if (settled(p) != HIGH) fault += " cannot go high;";
    gpio_pulldown_dis((gpio_num_t)p); gpio_pullup_en((gpio_num_t)p);
    digitalWrite(p, LOW);        if (settled(p) != LOW)  fault += " cannot go low;";
    gpio_pullup_dis((gpio_num_t)p);

    // 3) Is it joined to another pin, for example by left-over solder? First all pins rest high.
    //    Then only this one goes low. A pin that drops together with it is joined to it.
    for (int k = 0; k < N; k++) pinMode(PINS[k].gpio, INPUT_PULLUP);
    delay(2);
    bool wasHigh[N];
    for (int k = 0; k < N; k++) wasHigh[k] = digitalRead(PINS[k].gpio) == HIGH;
    pinMode(p, OUTPUT); digitalWrite(p, LOW); delay(2);
    for (int k = 0; k < N; k++) if (k != i && wasHigh[k] && digitalRead(PINS[k].gpio) == LOW) fault += " joined with pin " + String(PINS[k].gpio) + ";";
    pinMode(p, INPUT);           // let go again
    if (fault.length()) bad++;
    Serial.printf("pin %2d  %-38s %s\n", p, PINS[i].job, fault.length() ? ("BAD:" + fault).c_str() : "ok");
  }
  for (int k = 0; k < N; k++) pinMode(PINS[k].gpio, INPUT);

  Serial.printf("chip %.0f C, PSRAM %u MB, flash %u MB\n", temperatureRead(), (unsigned)(ESP.getPsramSize() / 1048576), (unsigned)(ESP.getFlashChipSize() / 1048576));
  if (bad == 0) Serial.println("RESULT: ALL PINS GOOD");
  else          Serial.printf("RESULT: %d BAD PIN(S), do not use the bad pins on the lamp board\n", bad);
  delay(5000);
}
