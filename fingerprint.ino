#include <Adafruit_Fingerprint.h>
#include <SoftwareSerial.h>

SoftwareSerial mySerial(2, 3); // RX (D2), TX (D3)
Adafruit_Fingerprint finger = Adafruit_Fingerprint(&mySerial);

void setup() {
  Serial.begin(115200); // PC Serial - High speed for stability
  while (!Serial); 
  finger.begin(57600); // Sensor Serial

  if (finger.verifyPassword()) {
    Serial.println("SENSOR_OK");
  } else {
    Serial.println("SENSOR_FAIL");
    while (1);
  }
  Serial.println("READY");
}

void loop() {
  if (Serial.available() > 0) {
    char cmd = Serial.read();
    if (cmd == 't') captureTemplate();
    if (cmd == 'i') captureImage();
  }
}

void captureTemplate() {
  Serial.println("PROMPT_PLACEMENT");
  // LOOP UNTIL FINGER IS DETECTED - This keeps the LED ON
  while (finger.getImage() != FINGERPRINT_OK) { delay(100); }
  
  if (finger.image2Tz(1) != FINGERPRINT_OK) { Serial.println("ERR_TZ"); return; }
  if (finger.getModel() != FINGERPRINT_OK) { Serial.println("ERR_GET"); return; }

  Serial.println("START_TEMPLATE");
  transferData(534); 
}

void captureImage() {
  Serial.println("PROMPT_PLACEMENT");
  while (finger.getImage() != FINGERPRINT_OK) { delay(100); }
  
  // Manual UpImage Command
  uint8_t upImagePacket[] = {0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x0A, 0x00, 0x0E};
  for (int i=0; i<12; i++) mySerial.write(upImagePacket[i]);

  Serial.println("START_IMAGE");
  // Image data is approx 73,728 bytes + packet overhead
  transferData(78000); 
}

void transferData(long expected) {
  long count = 0;
  unsigned long timeout = millis();
  while (count < expected && (millis() - timeout < 10000)) {
    if (mySerial.available()) {
      Serial.write(mySerial.read());
      count++;
      timeout = millis();
    }
  }
  Serial.println("\nEND_TRANSFER");
}