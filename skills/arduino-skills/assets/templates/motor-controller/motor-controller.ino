/*
 * Motor + Servo Controller Template — AccelStepper & Servo with Safety
 * =====================================================================
 * Target boards:  Uno / ESP32
 * Dependencies:   AccelStepper by Mike McCauley
 *                 Servo library (built-in)
 *
 * Template placeholders are marked with {{UPPER_CASE}} markers.
 *
 * Wiring (example — adjust to your driver):
 *   Stepper STEP → GPIO {{STEP_PIN}},  DIR → GPIO {{DIR_PIN}}
 *   Servo  SIG   → GPIO {{SERVO_PIN}}
 *   Limit switch → GPIO {{LIMIT_PIN}}  (active LOW with INPUT_PULLUP)
 *   Sensor input → GPIO {{SENSOR_PIN}}
 */

#include <AccelStepper.h>
#include <Servo.h>

// ── Template Parameters ─────────────────────────────────────────────────────
#define STEP_PIN          {{STEP_PIN}}      // stepper step pin
#define DIR_PIN           {{DIR_PIN}}       // stepper direction pin
#define SERVO_PIN         {{SERVO_PIN}}     // servo signal pin
#define LIMIT_PIN         {{LIMIT_PIN}}     // limit / endstop (INPUT_PULLUP)
#define SENSOR_PIN        {{SENSOR_PIN}}    // feedback sensor (analog)

// ── Safety limits ────────────────────────────────────────────────────────────
#define STEPPER_MAX_SPEED   {{STEPPER_MAX_SPEED}}   // steps/sec  (e.g. 1000)
#define STEPPER_ACCEL       {{STEPPER_ACCEL}}        // steps/sec² (e.g. 500)
#define SERVO_MIN_US        500                      // min pulse width (µs)
#define SERVO_MAX_US        2400                     // max pulse width (µs)
#define SERVO_MIN_DEG       0                        // min angle
#define SERVO_MAX_DEG       180                      // max angle
#define SENSOR_THRESHOLD    {{SENSOR_THRESHOLD}}     // force / current limit

// ── Globals ──────────────────────────────────────────────────────────────────
AccelStepper stepper(AccelStepper::DRIVER, STEP_PIN, DIR_PIN);
Servo        servo;
long         target_position = 0;

// ── Safety check: are we past a limit? ───────────────────────────────────────
bool safetyOK() {
  // Limit switch — active LOW with pullup, so HIGH = not triggered
  if (digitalRead(LIMIT_PIN) == LOW) {
    Serial.println(F("SAFETY: limit switch triggered — stopping"));
    return false;
  }

  // Sensor feedback threshold
  int feedback = analogRead(SENSOR_PIN);
  if (feedback > SENSOR_THRESHOLD) {
    Serial.print(F("SAFETY: sensor over threshold (")); Serial.print(feedback);
    Serial.println(F(") — stopping"));
    return false;
  }
  return true;
}

// ── Emergency stop ───────────────────────────────────────────────────────────
void emergencyStop() {
  stepper.stop();              // stop immediately (no deceleration)
  stepper.disableOutputs();    // cut power to coils
  servo.write(90);             // centre servo (neutral position)
  Serial.println(F("EMERGENCY STOP engaged"));
}

// ── Set servo angle with bounds clamping ─────────────────────────────────────
void setServo(int angle) {
  angle = constrain(angle, SERVO_MIN_DEG, SERVO_MAX_DEG);
  int us = map(angle, 0, 180, SERVO_MIN_US, SERVO_MAX_US);
  servo.writeMicroseconds(us);
}

// ── Setup ────────────────────────────────────────────────────────────────────
void setup() {
  Serial.begin(115200);
  Serial.println(F("\n── Motor Controller starting ──"));

  pinMode(LIMIT_PIN, INPUT_PULLUP);
  pinMode(SENSOR_PIN, INPUT);

  // Stepper configuration
  stepper.setMaxSpeed(STEPPER_MAX_SPEED);
  stepper.setAcceleration(STEPPER_ACCEL);
  stepper.setCurrentPosition(0);

  // Servo — start at centre
  servo.attach(SERVO_PIN, SERVO_MIN_US, SERVO_MAX_US);
  setServo(90);

  Serial.println(F("Ready. Commands: 'm <steps>'  's <angle>'  'e' (stop)"));
}

// ── Loop ─────────────────────────────────────────────────────────────────────
void loop() {
  // Check safety before moving
  if (!safetyOK()) {
    emergencyStop();
    delay(1000);
    return;
  }

  // ── Stepper: non-blocking run ──────────────────────────────────────────
  if (stepper.distanceToGo() != 0) {
    stepper.run();
  }

  // ── Serial command interface ────────────────────────────────────────────
  if (Serial.available()) {
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();

    if (cmd.startsWith("m ")) {               // move stepper
      long steps = cmd.substring(2).toInt();
      stepper.move(steps);
      Serial.print(F("Moving ")); Serial.print(steps); Serial.println(F(" steps"));
    }
    else if (cmd.startsWith("s ")) {          // servo angle
      int angle = cmd.substring(2).toInt();
      setServo(angle);
      Serial.print(F("Servo → ")); Serial.println(angle);
    }
    else if (cmd == "e") {                    // emergency stop
      emergencyStop();
    }
    else {
      Serial.println(F("Unknown command"));
    }
  }
}
