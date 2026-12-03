"""Consome MQTT, persiste histórico no MinIO e tenta gravar camada quente/alertas no LocalStack."""
import json, os, time, uuid
from datetime import datetime, timezone, timedelta
from io import BytesIO
import boto3
import paho.mqtt.client as mqtt

MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "http://127.0.0.1:9000")
LOCALSTACK_ENDPOINT = os.getenv("LOCALSTACK_ENDPOINT", "http://127.0.0.1:4566")
ACCESS = os.getenv("AWS_ACCESS_KEY_ID", "test")
SECRET = os.getenv("AWS_SECRET_ACCESS_KEY", "test")
REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")
BUCKET = "clinsense-raw"
HOT_TABLE = "clinsense_quente"
ALERT_TABLE = "clinsense_alertas"
TOPIC_NAME = "clinsense-alertas"

def wait_for_services():
    for _ in range(30):
        try:
            s3.head_bucket(Bucket=BUCKET)
            break
        except Exception:
            try: s3.create_bucket(Bucket=BUCKET)
            except Exception: pass
        time.sleep(2)
    for table in (HOT_TABLE, ALERT_TABLE):
        try:
            dynamodb.describe_table(TableName=table)
        except Exception:
            dynamodb.create_table(
                TableName=table,
                KeySchema=[{"AttributeName":"event_id","KeyType":"HASH"}],
                AttributeDefinitions=[{"AttributeName":"event_id","AttributeType":"S"}],
                BillingMode="PAY_PER_REQUEST"
            )
    try:
        topic_arn = sns.create_topic(Name=TOPIC_NAME)["TopicArn"]
    except Exception:
        topic_arn = None
    return topic_arn

s3 = boto3.client("s3", endpoint_url=MINIO_ENDPOINT, aws_access_key_id=os.getenv("MINIO_ROOT_USER","clinsenseadmin"),
                  aws_secret_access_key=os.getenv("MINIO_ROOT_PASSWORD","CHANGE_THIS_LONG_RANDOM_PASSWORD"),
                  region_name=REGION)
dynamodb = boto3.resource("dynamodb", endpoint_url=LOCALSTACK_ENDPOINT, aws_access_key_id=ACCESS,
                          aws_secret_access_key=SECRET, region_name=REGION)
sns = boto3.client("sns", endpoint_url=LOCALSTACK_ENDPOINT, aws_access_key_id=ACCESS,
                   aws_secret_access_key=SECRET, region_name=REGION)
hot = dynamodb.Table(HOT_TABLE)
alerts = dynamodb.Table(ALERT_TABLE)
topic_arn = None

def process(payload):
    global topic_arn
    patient = str(payload.get("patient_id", "UNKNOWN"))
    ts = payload.get("ts", datetime.now(timezone.utc).isoformat())
    bpm, spo2 = int(payload["bpm"]), int(payload["spo2"])
    now = datetime.now(timezone.utc)
    event_id = str(uuid.uuid4())
    dt = now.strftime("%Y/%m/%d/%H")
    key = f"year={now:%Y}/month={now:%m}/day={now:%d}/hour={now:%H}/{event_id}.json"
    body = json.dumps(payload).encode()
    s3.put_object(Bucket=BUCKET, Key=key, Body=body, ContentType="application/json")
    hot.put_item(Item={"event_id":event_id, "patient_id":patient, "ts":ts, "bpm":bpm,
                       "spo2":spo2, "expires_at":int((now+timedelta(hours=24)).timestamp())})
    if bpm > 120 or bpm < 50 or spo2 < 92:
        item = {"event_id":event_id, "patient_id":patient, "ts":ts, "bpm":bpm, "spo2":spo2,
                "expires_at":int((now+timedelta(days=30)).timestamp())}
        alerts.put_item(Item=item)
        msg = f"ALERTA ClinSense: paciente={patient}, BPM={bpm}, SpO2={spo2}, ts={ts}"
        print(msg, flush=True)
        if topic_arn:
            try: sns.publish(TopicArn=topic_arn, Message=msg, Subject="ClinSense alerta")
            except Exception as e: print(f"Falha ao publicar SNS: {e}", flush=True)
    print(f"processado patient_id={patient} bpm={bpm} spo2={spo2} s3_key={key}", flush=True)

def on_connect(client, userdata, flags, reason_code, properties):
    print(f"MQTT conectado: {reason_code}", flush=True)
    client.subscribe("clinsense/pacientes/+/telemetria", qos=1)

def on_message(client, userdata, msg):
    try: process(json.loads(msg.payload.decode()))
    except Exception as e: print(f"ERRO processando mensagem: {e}", flush=True)

if __name__ == "__main__":
    print("Aguardando serviços...", flush=True)
    topic_arn = wait_for_services()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="clinsense-processor")
    client.on_connect, client.on_message = on_connect, on_message
    while True:
        try:
            client.connect(MQTT_HOST, MQTT_PORT, 60)
            client.loop_forever()
        except Exception as e:
            print(f"MQTT indisponível: {e}; nova tentativa em 5s", flush=True)
            time.sleep(5)
