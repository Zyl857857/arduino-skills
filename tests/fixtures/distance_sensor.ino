/*
 * Simple Ultrasonic Distance Sensor with LED indicator
 * Uses HC-SR04 + NeoPixel ring + Servo
 */

#include <NewPing.h>
#include <Servo.h>
#include <Adafruit_NeoPixel.h>

#define TRIGGER_PIN  9
#define ECHO_PIN     10
#define MAX_DISTANCE 200
#define SERVO_PIN    6
#define LED_PIN      7
#define NEOPIXEL_PIN 8
#define NUMPIXELS    12

NewPing sonar(TRIGGER_PIN, ECHO_PIN, MAX_DISTANCE);
Servo gateServo;
Adafruit_NeoPixel pixels(NUMPIXELS, NEOPIXEL_PIN, NEO_GRB + NEO_KHZ800);

const int THRESHOLD_CLOSE = 30;
const int THRESHOLD_MEDIUM = 100;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  gateServo.attach(SERVO_PIN);
  pixels.begin();
  pixels.show();
}

void loop() {
  delay(50);
  int distance = sonar.ping_cm();

  if (distance == 0) {
    Serial.println("Out of range");
    digitalWrite(LED_PIN, HIGH);
    delay(100);
    digitalWrite(LED_PIN, LOW);
    return;
  }

  Serial.print("Distance: ");
  Serial.print(distance);
  Serial.println(" cm");

  if (distance < THRESHOLD_CLOSE) {
    gateServo.write(90);
    for (int i = 0; i < NUMPIXELS; i++) {
      pixels.setPixelColor(i, pixels.Color(255, 0, 0));
    }
    digitalWrite(LED_PIN, HIGH);
  } else if (distance < THRESHOLD_MEDIUM) {
    gateServo.write(45);
    for (int i = 0; i < NUMPIXELS; i++) {
      pixels.setPixelColor(i, pixels.Color(255, 255, 0));
    }
    digitalWrite(LED_PIN, LOW);
  } else {
    gateServo.write(0);
    for (int i = 0; i < NUMPIXELS; i++) {
      pixels.setPixelColor(i, pixels.Color(0, 255, 0));
    }
    digitalWrite(LED_PIN, LOW);
  }

  pixels.show();
}
