// Fill in your own Blynk and Wi-Fi details before uploading to the ESP32.
// Never commit real credentials to GitHub.
#define BLYNK_TEMPLATE_ID "YOUR_TEMPLATE_ID"
#define BLYNK_TEMPLATE_NAME "Olive Tree Health Monitor"
#define BLYNK_AUTH_TOKEN "YOUR_BLYNK_TOKEN"

#include <WiFi.h>
#include <BlynkSimpleEsp32.h>

// Wi-Fi Credentials
char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

// --- L298N MOTOR DRIVER GPIO PINS ---
#define IN1 26  // Left Motors Forward
#define IN2 27  // Left Motors Backward
#define IN3 14  // Right Motors Forward
#define IN4 12  // Right Motors Backward

// Helper Functions for Movement Control
void stopMotors() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, LOW);
}

void moveForward() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void moveBackward() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

void turnLeft() {
  digitalWrite(IN1, LOW);
  digitalWrite(IN2, HIGH);
  digitalWrite(IN3, HIGH);
  digitalWrite(IN4, LOW);
}

void turnRight() {
  digitalWrite(IN1, HIGH);
  digitalWrite(IN2, LOW);
  digitalWrite(IN3, LOW);
  digitalWrite(IN4, HIGH);
}

// --- BLYNK D-PAD VIRTUAL PIN HANDLERS ---

// Forward Button (V7)
BLYNK_WRITE(V7) {
  if (param.asInt() == 1) {
    moveForward();
    Serial.println("CAR ACTION: Moving FORWARD");
  } else {
    stopMotors();
    Serial.println("CAR ACTION: STOPPED");
  }
}

// Backward Button (V8)
BLYNK_WRITE(V8) {
  if (param.asInt() == 1) {
    moveBackward();
    Serial.println("CAR ACTION: Moving BACKWARD");
  } else {
    stopMotors();
    Serial.println("CAR ACTION: STOPPED");
  }
}

// Left Button (V9)
BLYNK_WRITE(V9) {
  if (param.asInt() == 1) {
    turnLeft();
    Serial.println("CAR ACTION: Turning LEFT");
  } else {
    stopMotors();
    Serial.println("CAR ACTION: STOPPED");
  }
}

// Right Button (V10)
BLYNK_WRITE(V10) {
  if (param.asInt() == 1) {
    turnRight();
    Serial.println("CAR ACTION: Turning RIGHT");
  } else {
    stopMotors();
    Serial.println("CAR ACTION: STOPPED");
  }
}

void setup() {
  Serial.begin(115200);

  // Configure Motor Driver Control Pins as Outputs
  pinMode(IN1, OUTPUT);
  pinMode(IN2, OUTPUT);
  pinMode(IN3, OUTPUT);
  pinMode(IN4, OUTPUT);

  // Ensure motors are completely off when powered on
  stopMotors();

  Serial.println("Connecting to Blynk...");
  Blynk.begin(BLYNK_AUTH_TOKEN, ssid, pass);
  Serial.println("Connected to Blynk Cloud!");
}

void loop() {
  Blynk.run();
}
