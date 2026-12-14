"""Remplace kafka-console-producer/consumer.sh.

python -m examples.console produce '{"message":"terminal-1"}' '{"message":"terminal-2"}'
python -m examples.console read [max_messages]   # --from-beginning, sans commit
"""
import sys
import time
import uuid
from confluent_kafka import Consumer, Producer
from examples.config import TOPIC, kafka_config

if sys.argv[1] == "produce":
    p = Producer(kafka_config())
    for v in sys.argv[2:]:
        p.produce(TOPIC, value=v.encode())
    if p.flush(15):
        raise SystemExit("Publication non confirmée")
    print("PUBLIÉ", len(sys.argv) - 2)
else:
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    c = Consumer(kafka_config(**{"group.id": f"console-{uuid.uuid4()}", "auto.offset.reset": "earliest",
                                 "enable.auto.commit": False}))
    c.subscribe([TOPIC])
    got, end = 0, time.monotonic() + 20
    while got < n and time.monotonic() < end:
        m = c.poll(0.5)
        if m is None or m.error():
            continue
        print(f"Partition:{m.partition()}\tOffset:{m.offset()}\t{m.value().decode()}")
        got += 1
    c.close()
    print("Processed a total of", got, "messages")
