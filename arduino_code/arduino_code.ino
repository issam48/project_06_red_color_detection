/*
 * Project 6: Red Color Detection Fan Control
 * 
 * This Arduino code receives serial commands from Python:
 * - '1' = Turn ON DC fan (red color detected)
 * - '0' = Turn OFF DC fan (no red color)
 * 
 * Note: Fan is controlled via transistor on pin 6
 * Make sure to use appropriate transistor (e.g., 2N2222) and diode
 */

const int FAN_PIN = 6;  // Fan control pin (via transistor)

void setup() {
  // Initialize serial communication at 9600 baud
  Serial.begin(9600);
  
  // Set fan pin as output
  pinMode(FAN_PIN, OUTPUT);
  
  // Initialize fan as OFF
  digitalWrite(FAN_PIN, LOW);
  
  // Wait for serial connection
  while (!Serial) {
    ; // Wait for serial port to connect
  }
  
  Serial.println("Arduino ready for red color detection!");
}

void loop() {
  // Check if data is available from Python
  if (Serial.available() > 0) {
    char command = Serial.read();
    
    if (command == '1') {
      // Turn ON fan when red color is detected
      digitalWrite(FAN_PIN, HIGH);
      Serial.println("Fan ON - Red color detected!");
    }
    else if (command == '0') {
      // Turn OFF fan when no red color
      digitalWrite(FAN_PIN, LOW);
      Serial.println("Fan OFF - No red color");
    }
    
    // Clear any remaining bytes in buffer
    while (Serial.available() > 0) {
      Serial.read();
    }
  }
  
  // Small delay
  delay(10);
}

