#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>

// Pines NRF24L01 según tu conexión
#define CE_PIN 17
#define CSN_PIN 5
#define MOSI_PIN 23
#define MISO_PIN 19
#define SCK_PIN 18

RF24 radio(CE_PIN, CSN_PIN);

// Dirección de canal (puedes cambiarla si quieres)
const byte address[6] = "00001";

void setup() {
  // Configura SPI con tus pines
  SPI.begin(SCK_PIN, MISO_PIN, MOSI_PIN, CSN_PIN);

  Serial.begin(115200);
  while (!Serial) {
    delay(10);
  }
  Serial.println("ESP32 Serial to NRF24L01 Bridge");

  if (!radio.begin()) {
    Serial.println("NRF24L01 no detectado. Verifica la conexión.");
    while (1);
  }
  radio.openWritingPipe(address);
  radio.setPALevel(RF24_PA_LOW);
  radio.setDataRate(RF24_250KBPS);
  radio.stopListening();

  Serial.println("NRF24L01 configurado correctamente.");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    command.trim();

    char buffer[32] = {0};
    command.toCharArray(buffer, 32);

    bool success = radio.write(&buffer, sizeof(buffer));
    if (success) {
      Serial.println("Comando enviado por NRF24L01.");

      // Espera respuesta del robot (rumbo)
      radio.startListening();
      unsigned long start = millis();
      while (!radio.available() && millis() - start < 100) {
        delay(5);
      }
      if (radio.available()) {
        char heading_msg[32] = {0};
        radio.read(&heading_msg, sizeof(heading_msg));
        Serial.print("Magnetometro: ");
        Serial.println(heading_msg); // Ejemplo: "H:123"
      }
      radio.stopListening();
    } else {
      Serial.println("Error al enviar el comando por NRF24L01.");
    }
  }
}