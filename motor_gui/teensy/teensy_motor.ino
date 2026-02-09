#include <TeensyStep.h>

// ---------------- Pins ----------------
#define STEP_PIN 2
#define DIR_PIN  3
#define EN_PIN   4
#define LED_PIN  13

// ---------------- Motion ----------------
#define STEPS_PER_DEG 1600.0
#define MAX_SPEED     12000     // steps/sec
#define ACCELERATION  30000

Stepper motor(STEP_PIN, DIR_PIN);
StepControl controller;

// ---------------- State ----------------
float currentDeg = 0.0;
float targetDeg  = 0.0;
bool moving = false;

long moveSteps = 0;
unsigned long moveStartTime = 0;
float moveDurationSec = 0;

// ---------------- Setup ----------------
void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(EN_PIN, OUTPUT);
  digitalWrite(EN_PIN, LOW);   // enable driver

  Serial.begin(115200);
  delay(2000);

  motor
    .setMaxSpeed(MAX_SPEED)
    .setAcceleration(ACCELERATION);

  digitalWrite(LED_PIN, HIGH);
  Serial.println("READY");
}

// ---------------- Loop ----------------
void loop() {
  handleSerial();
  streamPosition();

  if (moving && !controller.isRunning()) {
    currentDeg = targetDeg;
    moving = false;
    sendStatus("IDLE");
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
    emergencyStop();
  }
  else if (cmd == "STATUS") {
    sendStatus(moving ? "MOVING" : "IDLE");
  }
}

// ---------------- Motion ----------------
void moveRelative(float deg) {
  if (moving) emergencyStop();

  moveSteps = deg * STEPS_PER_DEG;
  targetDeg = wrapDeg(currentDeg + deg);

  motor.setTargetRel(moveSteps);
  controller.moveAsync(motor);

  moveStartTime = millis();
  moveDurationSec = abs(moveSteps) / MAX_SPEED;
  moving = true;

  sendStatus("MOVING");
}

void moveAbsolute(float deg) {
  deg = wrapDeg(deg);

  float delta = deg - currentDeg;
  if (delta > 180) delta -= 360;
  if (delta < -180) delta += 360;

  moveRelative(delta);
}

// ---------------- Emergency Stop ----------------
void emergencyStop() {
  controller.stop();
  moving = false;
  sendStatus("STOPPED");
}

// ---------------- Live Position ----------------
void streamPosition() {
  if (!moving) return;

  float elapsed = (millis() - moveStartTime) / 1000.0;
  float progress = constrain(elapsed / moveDurationSec, 0.0, 1.0);

  float liveDeg = currentDeg +
                  (targetDeg - currentDeg) * progress;

  Serial.print("STATUS ");
  Serial.print(wrapDeg(liveDeg), 2);
  Serial.println(" MOVING");
}

// ---------------- Helpers ----------------
float wrapDeg(float d) {
  while (d < 0) d += 360;
  while (d >= 360) d -= 360;
  return d;
}

void sendStatus(const char* state) {
  Serial.print("STATUS ");
  Serial.print(currentDeg, 2);
  Serial.print(" ");
  Serial.println(state);
}
