"""Simula 10 pulseiras ClinSense; P527 entra em anomalia após 120 s."""
import json, random, time
from datetime import datetime, timezone
import paho.mqtt.client as mqtt

BROKER = "127.0.0.1"
PORT = 1883
PATIENTS = [f"P{i:03d}" for i in range(520, 530)]
ABNORMAL = "P527"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="clinsense-simulator")
client.connect(BROKER, PORT, 60)
client.loop_start()
start = time.time()
print(f"Simulador ativo: {len(PATIENTS)} pulseiras; anomalia programada: {ABNORMAL}")

try:
    while True:
        elapsed = time.time() - start
        for patient in PATIENTS:
            bpm = max(50, min(110, round(random.gauss(75, 8))))
            spo2 = max(90, min(100, round(random.gauss(97, 2))))
            # A partir de 120 s, P527 envia BPM alto E SpO2 baixa por 180 s.
            if patient == ABNORMAL and 120 <= elapsed < 300:
                bpm, spo2 = 132, 89
            payload = {
                "patient_id": patient,
                "ts": datetime.now(timezone.utc).isoformat(),
                "bpm": bpm,
                "spo2": spo2
            }
            topic = f"clinsense/pacientes/{patient}/telemetria"
            client.publish(topic, json.dumps(payload), qos=1)
            print(f"{topic} -> {payload}")
        time.sleep(5)
except KeyboardInterrupt:
    print("Simulador encerrado.")
finally:
    client.loop_stop()
    client.disconnect()
