#include <SPI.h>
#include <LoRa.h>

// Pin definitions for LilyGo LoRa32 V2.1
#define SCK     5
#define MISO    19
#define MOSI    27
#define SS      18
#define RST     23
#define DIO0    26
#define BAND    915E6 // Change to 868E6 for Europe or 433E6 for Asia

void setup() {
  Serial.begin(115200);
  while (!Serial);

  SPI.begin(SCK, MISO, MOSI, SS);
  LoRa.setPins(SS, RST, DIO0);

  if (!LoRa.begin(BAND)) {
    Serial.println("LoRa Init Failed");
    while (1);
  }
}

void loop() {
  // 1. PC -> LoRa (Sending)
  if (Serial.available()) {
    LoRa.beginPacket();
    while (Serial.available()) {
      LoRa.print((char)Serial.read());
    }
    LoRa.endPacket();
  }

  // 2. LoRa -> PC (Receiving)
  int packetSize = LoRa.parsePacket();
  if (packetSize) {
    while (LoRa.available()) {
      Serial.print((char)LoRa.read());
    }
  }
}