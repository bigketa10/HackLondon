#include <Arduino_RouterBridge.h>
#include <Arduino_LED_Matrix.h>

Arduino_LED_Matrix matrix;

// Software servo — no library needed, works on any platform
const int SERVO_PIN = 6;
void servoWrite(int angle) {
  int pulseUs = map(angle, 0, 180, 544, 2400);
  // Pulse 25 times (~500ms) to hold position reliably
  for (int i = 0; i < 25; i++) {
    digitalWrite(SERVO_PIN, HIGH);
    delayMicroseconds(pulseUs);
    digitalWrite(SERVO_PIN, LOW);
    delay(20);
  }
}

// Define Pins
const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const int BUZZER_PIN = 3;

// Global State (updated by Linux via Bridge)
// Mode 0 = WORK       (you are at desk, phone docked)
// Mode 1 = SENTRY_BT  (you left WITH phone, BT dropped, servo patrols)
// Mode 2 = SENTRY_CAM (phone left at dock, camera detects intruder)
int currentMode = 0;
int threatLevel = 0;   // 0 = SAFE, 1 = INTRUDER

// LED Matrix faces — 12x8 grid, 3x uint32_t = 96 bits, row-major MSB-first
//
// Happy face:
//   Row1: ..OO....OO..   (eyes)
//   Row2: ..OO....OO..   (eyes)
//   Row4: .O........O.   (smile edges)
//   Row5: ..O......O..   (smile curve)
//   Row6: ...OOOOOO...   (smile bottom)
const uint32_t happy[] = { 0x00030630, 0x60004022, 0x041F8000 };

// Angry face:
//   Row1: .OO......OO.   (angry brows slanted inward)
//   Row2: ...O....O...   (eyes)
//   Row4: ...OOOOOO...   (flat mouth top)
//   Row5: ..O......O..   (frown sides)
const uint32_t angry[] = { 0x00060610, 0x80001F82, 0x04000000 };

// Scan face: two solid rows across the middle (rows 2 & 3)
const uint32_t scan[]  = { 0x000000FF, 0xFFFF0000, 0x00000000 };

void setup() {
  Serial.begin(9600);
  Bridge.begin();
  matrix.begin();
  pinMode(SERVO_PIN, OUTPUT);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);

  // Allow Linux (Python) to write these variables to the MCU
  Bridge.provide("mode",   [](int m) { currentMode  = m; });
  Bridge.provide("threat", [](int t) { threatLevel  = t; });
}

void loop() {
  Bridge.update(); // Sync with Linux side

  if (currentMode == 0) {
    // WORK MODE: you are at desk, phone should be docked
    servoWrite(90);
    matrix.loadFrame(happy);
    if (getDistance() > 10) triggerDistractionAlarm();
  }
  else if (currentMode == 1) {
    // SENTRY_BT: you left WITH your phone — servo patrols as deterrent
    patrol();
  }
  else if (currentMode == 2) {
    // SENTRY_CAM: phone left at dock, camera watching — intruder detected
    servoWrite(90); // face the door/room
    if (threatLevel == 1) triggerIntruderAlarm();
    else matrix.loadFrame(scan); // scanning expression while watching
  }
}

long getDistance() {
  digitalWrite(TRIG_PIN, LOW); delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH); delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  return pulseIn(ECHO_PIN, HIGH) * 0.034 / 2;
}

void patrol() {
  static int angle = 45;
  static int step = 2;
  angle += step;
  if (angle <= 45 || angle >= 135) step *= -1;
  servoWrite(angle);
  matrix.loadFrame(scan);
  delay(20);
}

// Passive buzzer: tone() drives the frequency the buzzer needs to vibrate
void triggerDistractionAlarm() {
  matrix.loadFrame(angry);
  for (int i = 0; i < 3; i++) {
    tone(BUZZER_PIN, 1000); // 1kHz beep
    delay(200);
    noTone(BUZZER_PIN);
    delay(200);
  }
}

void triggerIntruderAlarm() {
  matrix.loadFrame(angry);
  for (int i = 0; i < 6; i++) {
    tone(BUZZER_PIN, 2500); // Higher pitch for intruder alert
    delay(100);
    noTone(BUZZER_PIN);
    delay(100);
  }
}