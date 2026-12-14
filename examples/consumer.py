import json
import os
import time
from confluent_kafka import Consumer, KafkaException
from examples.config import TOPIC, kafka_config

consumer = Consumer(kafka_config(**{
    "group.id": os.environ.get("GROUP_ID", "s2-groupe-a"),
    "auto.offset.reset": "earliest",
    "enable.auto.commit": False,
}))
consumer.subscribe([TOPIC])
deadline = time.monotonic() + int(os.environ.get("CONSUMER_WAIT_SECONDS", "20"))
count = 0
try:
    while time.monotonic() < deadline:
        msg = consumer.poll(0.5)
        if msg is None:
            continue
        if msg.error():
            raise KafkaException(msg.error())
        try:
            data = json.loads(msg.value() or b"")
        except ValueError:
            # Message non JSON (ex. vide) : on le signale, on le committe et on passe au suivant.
            print("IGNORÉ", msg.partition(), msg.offset(), repr(msg.value()))
            consumer.commit(message=msg, asynchronous=False)
            continue
        print("LU", msg.partition(), msg.offset(), data)
        consumer.commit(message=msg, asynchronous=False)
        count += 1
finally:
    consumer.close()
print("TOTAL", count)
