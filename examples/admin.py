"""Remplace kafka-topics.sh / kafka-consumer-groups.sh / kafka-metadata-quorum.sh (pas de Java en local).

Usage : python -m examples.admin status | create | describe | group <group.id>
"""
import os
import sys
from typing import Any, cast
from confluent_kafka import ConsumerGroupTopicPartitions, TopicPartition
from confluent_kafka.admin import AdminClient, NewTopic
from confluent_kafka import Consumer
from examples.config import TOPIC, kafka_config

# The confluent-kafka stubs can trigger an internal Pylance protocol-checking
# error. Keep these third-party interfaces dynamically typed at this boundary.
_AdminClient: Any = cast(Any, AdminClient)
_NewTopic: Any = cast(Any, NewTopic)
_ConsumerGroupTopicPartitions: Any = cast(Any, ConsumerGroupTopicPartitions)
_TopicPartition: Any = cast(Any, TopicPartition)
_Consumer: Any = cast(Any, Consumer)

admin: Any = _AdminClient(kafka_config())


def status():
    md = admin.list_topics(timeout=15)
    print("CLUSTER", md.cluster_id, "CONTROLLER", md.controller_id)
    for b in md.brokers.values():
        print("BROKER", b.id, f"{b.host}:{b.port}")


def create():
    fut = admin.create_topics([_NewTopic(TOPIC, num_partitions=int(os.environ.get("PARTITIONS", "3")), replication_factor=-1)])
    for t, f in fut.items():
        try:
            f.result()
            print("CRÉÉ", t)
        except Exception as e:
            print("INFO", t, e)


def describe():
    t = admin.list_topics(TOPIC, timeout=15).topics[TOPIC]
    if t.error:
        raise SystemExit(f"ERREUR {t.error}")
    for p in sorted(t.partitions.values(), key=lambda p: p.id):
        print(f"Topic: {TOPIC} Partition: {p.id} Leader: {p.leader} Replicas: {p.replicas} Isr: {p.isrs}")


def group(gid):
    parts = admin.list_topics(TOPIC, timeout=15).topics[TOPIC].partitions
    tps = [_TopicPartition(TOPIC, p) for p in sorted(parts)]
    res = admin.list_consumer_group_offsets([_ConsumerGroupTopicPartitions(gid, tps)])
    committed = {tp.partition: tp.offset for tp in res[gid].result().topic_partitions}
    probe: Any = _Consumer(kafka_config(**{"group.id": "s2-probe", "enable.auto.commit": False}))
    print(f"{'GROUP':<14}{'TOPIC':<9}{'PARTITION':>10}{'CURRENT-OFFSET':>16}{'LOG-END-OFFSET':>16}{'LAG':>6}")
    for tp in tps:
        _, high = probe.get_watermark_offsets(tp, timeout=15)
        cur = committed.get(tp.partition, -1)
        lag = high - cur if cur >= 0 else "-"
        print(f"{gid:<14}{TOPIC:<9}{tp.partition:>10}{cur if cur >= 0 else '-':>16}{high:>16}{lag:>6}")
    probe.close()


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    {"status": status, "create": create, "describe": describe}.get(cmd, lambda: group(sys.argv[2]))()
