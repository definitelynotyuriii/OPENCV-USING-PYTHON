int ledPins[] = {9, 10, 11, 12, 13};  // Thumb, Index, Middle, Ring, Pinky

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 5; i++) {
    pinMode(ledPins[i], OUTPUT);
  }
}

void loop() {
  if (Serial.available() >= 5) {  // Wait for 5 bytes (5 fingers)
    for (int i = 0; i < 5; i++) {
      int fingerState = Serial.read();  // Read each finger
      digitalWrite(ledPins[i], fingerState == 1 ? HIGH : LOW);
    }
  }
}