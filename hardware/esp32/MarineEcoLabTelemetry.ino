// Read-only pulse telemetry. Configure documented sensor scaling before enabling.
// No connection to engine control/actuator outputs.
#include <Arduino.h>
const int RPM_PIN = 25, FLOW_PIN = 26;
// Replace zeros after bench calibration; zero disables that channel.
const float RPM_PULSES_PER_REV = 0.0f, FLOW_PULSES_PER_LITRE = 0.0f;
volatile uint32_t rpmPulses=0, flowPulses=0;
portMUX_TYPE mux=portMUX_INITIALIZER_UNLOCKED;
void IRAM_ATTR rpmISR(){portENTER_CRITICAL_ISR(&mux);rpmPulses++;portEXIT_CRITICAL_ISR(&mux);}
void IRAM_ATTR flowISR(){portENTER_CRITICAL_ISR(&mux);flowPulses++;portEXIT_CRITICAL_ISR(&mux);}
uint32_t lastMs;
void setup(){
 Serial.begin(115200);pinMode(RPM_PIN,INPUT_PULLUP);pinMode(FLOW_PIN,INPUT_PULLUP);
 attachInterrupt(digitalPinToInterrupt(RPM_PIN),rpmISR,RISING);
 attachInterrupt(digitalPinToInterrupt(FLOW_PIN),flowISR,RISING);lastMs=millis();
}
void loop(){
 uint32_t now=millis();uint32_t elapsed=now-lastMs;if(elapsed<1000)return;lastMs=now;
 portENTER_CRITICAL(&mux);uint32_t r=rpmPulses,f=flowPulses;rpmPulses=flowPulses=0;portEXIT_CRITICAL(&mux);
 Serial.printf("{\"schema\":\"marine-ecolab-esp32-v1\",\"device\":\"bench-esp32\",\"millis\":%lu,\"values\":{",(unsigned long)now);
 bool comma=false;
 if(RPM_PULSES_PER_REV>0){Serial.printf("\"rpm\":%.3f",r*60000.0/(elapsed*RPM_PULSES_PER_REV));comma=true;}
 if(FLOW_PULSES_PER_LITRE>0){Serial.printf("%s\"fuel_supply_lph\":%.4f",comma?",":"",f*3600000.0/(elapsed*FLOW_PULSES_PER_LITRE));}
 Serial.println("}}");
}
