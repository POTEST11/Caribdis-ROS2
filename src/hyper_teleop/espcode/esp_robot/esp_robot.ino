#include <Wire.h>
#include <QMC5883LCompass.h>
#include <SPI.h>
#include <nRF24L01.h>
#include <RF24.h>

// Pines NRF24L01 según tu conexión
#define CE_PIN 17
#define CSN_PIN 5
#define MOSI_PIN 23
#define MISO_PIN 19
#define SCK_PIN 18

// Pines I2C magnetómetro
#define SDA_PIN 21
#define SCL_PIN 22

RF24 radio(CE_PIN, CSN_PIN);
QMC5883LCompass compass;

const byte address[6] = "00001";

// Pines del puente H
#define MOTOR_IZ_1 21
#define MOTOR_IZ_2 16
#define MOTOR_DER_1 0
#define MOTOR_DER_2 4

const int PWM_MAX = 255;

void setup() {
  SPI.begin(SCK_PIN, MISO_PIN, MOSI_PIN, CSN_PIN);
  Wire.begin(SDA_PIN, SCL_PIN);
  compass.init();

  Serial.begin(115200);
  while (!Serial) delay(10);

  if (!radio.begin()) while (1);
  radio.openReadingPipe(1, address);
  radio.setPALevel(RF24_PA_LOW);
  radio.setDataRate(RF24_250KBPS);
  radio.startListening();

  pinMode(MOTOR_IZ_1, OUTPUT);
  pinMode(MOTOR_IZ_2, OUTPUT);
  pinMode(MOTOR_DER_1, OUTPUT);
  pinMode(MOTOR_DER_2, OUTPUT);
}

void loop() {
  if (radio.available()) {
    char buffer[32] = {0};
    radio.read(&buffer, sizeof(buffer));
    String command = String(buffer);
    command.trim();

    float rpm_left = 0.0, rpm_right = 0.0;
    sscanf(buffer, "L:%f,R:%f", &rpm_left, &rpm_right);

    controlarMotor(rpm_left, MOTOR_IZ_1, MOTOR_IZ_2);
    controlarMotor(rpm_right, MOTOR_DER_1, MOTOR_DER_2);

    // Leer rumbo del magnetómetro
    compass.read();
    int headingDeg = compass.getAzimuth();

    // Enviar rumbo por NRF24L01 (como respuesta)
    radio.stopListening();
    char heading_msg[32];
    snprintf(heading_msg, sizeof(heading_msg), "H:%d", headingDeg);
    radio.write(&heading_msg, sizeof(heading_msg));
    radio.startListening();
  }
}

void controlarMotor(float rpm, int pin1, int pin2) {
  int pwm_value = min(abs(rpm) * PWM_MAX / 255.0, static_cast<double>(PWM_MAX));
  if (rpm > 0) {
    analogWrite(pin1, pwm_value);
    analogWrite(pin2, 0);
  } else if (rpm < 0) {
    analogWrite(pin1, 0);
    analogWrite(pin2, pwm_value);
  } else {
    analogWrite(pin1, 0);
    analogWrite(pin2, 0);
  }
}
