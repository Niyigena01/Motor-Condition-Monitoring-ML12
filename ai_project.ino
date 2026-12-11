#include <DHT.h>

const int DHT_PIN = 5;
const int TILT_PIN = 19;
const int OUTPUT_PIN = 2;

const unsigned long WINDOW_MS = 10000;
const unsigned long DEBOUNCE_MS = 20;   

DHT dht(DHT_PIN, DHT11);

int lastRawState;
int stableState;
unsigned int triggerCount = 0;

unsigned long lastChangeTime;
unsigned long windowStart;

void setup() {
  Serial.begin(9600);
  dht.begin();

  pinMode(TILT_PIN, INPUT_PULLDOWN);
  pinMode(OUTPUT_PIN, OUTPUT);


  stableState = digitalRead(TILT_PIN);
  lastRawState = stableState;
  digitalWrite(OUTPUT_PIN, stableState);

  windowStart = millis();
  lastChangeTime = windowStart;

  Serial.println("Counting tilt triggers in 10-second windows...");
}

void loop() {
  unsigned long now = millis();
  int rawState = digitalRead(TILT_PIN);

 
  if (rawState != lastRawState) {
    lastRawState = rawState;
    lastChangeTime = now;
  }

 
  if (rawState != stableState && now - lastChangeTime >= DEBOUNCE_MS) {
    stableState = rawState;
    digitalWrite(OUTPUT_PIN, stableState);

    if (stableState == HIGH) {
      triggerCount++;  
    }
  }


  if (now - windowStart >= WINDOW_MS) {
    windowStart += WINDOW_MS;

    Serial.print(String("Tilt triggers in ") + (WINDOW_MS / 1000) + " s = ");
    Serial.print(triggerCount);
    triggerCount = 0;

    float temperature = dht.readTemperature();
    Serial.print(" | Temperature = ");

    if (isnan(temperature)) {
      Serial.println("DHT11 read failed");
    } else {
      Serial.print(temperature, 1);
      Serial.println(" C");
    }
  }
}