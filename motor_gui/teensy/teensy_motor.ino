#include <TeensyStep.h>

// ---------------- Pins ----------------
#define STEP_PIN 2
#define DIR_PIN  3
#define EN_PIN   4
#define LED_PIN  13

// ---------------- Motion ----------------
#define STEPS_PER_DEG 3200.0   // adjust once and NEVER touch again
#define MAX_SPEED     30000
#define ACCELERATION  60000

Stepper motor(STEP_PIN, DIR_PIN);
StepControl controller;

// ---------------- State ----------------
bool moving = false;

// ---------------- Setup ----------------
void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(EN_PIN, OUTPUT);
  digitalWrite(EN_PIN, LOW);

  Serial.begin(115200);
  delay(1500);

  motor
    .setMaxSpeed(MAX_SPEED)
    .setAcceleration(ACCELERATION);

  motor.setPosition(0);   // HOME = 0°
  digitalWrite(LED_PIN, HIGH);

  Serial.println("READY");
}

// ---------------- Loop ----------------
void loop() {
  handleSerial();

  if (moving && !controller.isRunning()) {
    moving = false;
    sendStatus();
  }
}

// ---------------- Serial ----------------
void handleSerial() {
  if (!Serial.available()) return;

  String cmd = Serial.readStringUntil('\n');
  cmd.trim();

  if (cmd.startsWith("MOVE")) {
    moveRelative(cmd.substring(5).toFloat());
  }
  else if (cmd.startsWith("GOTO")) {
    moveAbsolute(cmd.substring(5).toFloat());
  }
  else if (cmd == "HOME") {
    moveAbsolute(0.0);
  }
  else if (cmd == "STOP") {
    controller.stop();
    moving = false;
    sendStatus();
  }
  else if (cmd == "STATUS") {
    sendStatus();
  }
}

// ---------------- Motion ----------------
void moveRelative(float deg) {
  long steps = lround(deg * STEPS_PER_DEG);

  motor.setTargetRel(steps);
  controller.moveAsync(motor);
  moving = true;
}

void moveAbsolute(float deg) {
  deg = wrapDeg(deg);

  float currentDeg = motor.getPosition() / STEPS_PER_DEG;
  float delta = deg - currentDeg;

  if (delta > 180) delta -= 360;
  if (delta < -180) delta += 360;

  moveRelative(delta);
}

// ---------------- Status ----------------
void sendStatus() {
  float deg = motor.getPosition() / STEPS_PER_DEG;

  Serial.print("STATUS ");
  Serial.print(wrapDeg(deg), 2);
  Serial.print(" ");
  Serial.println(moving ? "MOVING" : "IDLE");
}

// ---------------- Helpers ----------------
float wrapDeg(float d) {
  while (d < 0) d += 360;
  while (d >= 360) d -= 360;
  return d;
}
