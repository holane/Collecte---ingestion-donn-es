"""Configuration client commune pour Kafka managé Aiven (remplace 127.0.0.1:9092)."""
import os

TOPIC = os.environ.get("TOPIC", "s2.demo")


def kafka_config(**extra):
    conf = {"bootstrap.servers": os.environ["KAFKA_BOOTSTRAP"]}
    auth = os.environ.get("AIVEN_AUTH", "ssl")
    if auth == "ssl":
        conf.update({
            "security.protocol": "SSL",
            "ssl.ca.location": os.environ.get("AIVEN_CA", ".secrets/ca.pem"),
            "ssl.certificate.location": os.environ.get("AIVEN_CERT", ".secrets/service.cert"),
            "ssl.key.location": os.environ.get("AIVEN_KEY", ".secrets/service.key"),
        })
    elif auth == "sasl":
        conf.update({
            "security.protocol": "SASL_SSL",
            "sasl.mechanism": "SCRAM-SHA-256",
            "sasl.username": os.environ["AIVEN_USER"],
            "sasl.password": os.environ["AIVEN_PASSWORD"],
            "ssl.ca.location": os.environ.get("AIVEN_CA", ".secrets/ca.pem"),
        })
    else:
        raise ValueError(f"AIVEN_AUTH inconnu : {auth}")
    conf.update(extra)
    return conf
