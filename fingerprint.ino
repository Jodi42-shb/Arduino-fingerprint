#include <Adafruit_Fingerprint.h>
#include <SoftwareSerial.h>

SoftwareSerial mySerial(2, 3); // RX (D2), TX (D3)
Adafruit_Fingerprint finger = Adafruit_Fingerprint(&mySerial);

void setup() {
  Serial.begin(115200); 
  while (!Serial); 
  finger.begin(57600);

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
    if (cmd == 'b') captureBoth();
  }
}

void captureBoth() {
  Serial.println("PROMPT_PLACEMENT");
  // 1. Wait for finger and capture image into sensor buffer
  while (finger.getImage() != FINGERPRINT_OK) { delay(100); }

  // 2. Extract Template (from the image currently in buffer)
  if (finger.image2Tz(1) == FINGERPRINT_OK) {
    if (finger.getModel() == FINGERPRINT_OK) {
      Serial.println("START_TEMPLATE");
      transferData(534); // Send 512 bytes + headers
    }
  }

  // --- CRITICAL FIX: Small pause for serial buffers to clear ---
  delay(500);

  // 3. Request Image Upload
  // We don't call getImage() again because that would overwrite the buffer.
  // We just send the "UpImage" command.
  uint8_t upImagePacket[] = {0xEF, 0x01, 0xFF, 0xFF, 0xFF, 0xFF, 0x01, 0x00, 0x03, 0x0A, 0x00, 0x0E};
  for (int i=0; i<12; i++) mySerial.write(upImagePacket[i]);

  Serial.println("START_IMAGE");
  // We expect 12 bytes (ACK) + ~40032 bytes (Data)
  transferData(40100); 
  
  Serial.println("BATCH_DONE");
}

void transferData(long expected) {
  long count = 0;
  unsigned long timeout = millis();
  // Reset timeout whenever we get a byte
  while (count < expected && (millis() - timeout < 5000)) {
    if (mySerial.available()) {
      Serial.write(mySerial.read());
      count++;
      timeout = millis();
    }
  }
}