# S2 — Kafka managé Aiven (rien d'installé en local)

## 1. Préparer (une seule fois)
1. Console Aiven > service **Apache Kafka** > *Overview* > *Connection information* :
   télécharger **CA certificate**, **Access certificate**, **Access key** et les enregistrer dans
   `.secrets/ca.pem`, `.secrets/service.cert`, `.secrets/service.key`.
2. Lancer `./setup.sh` (crée `.venv` en Python 3.11+, installe confluent-kafka, crée `.env`).
3. Compléter `.env` : `KAFKA_BOOTSTRAP` = *Service URI* ; `PARTITIONS=2` sur l'offre gratuite.

## 2. Parcours du livret (dans chaque terminal : `source infra/env.sh`)
```bash
"$PY" -m examples.admin status                 # = kafka-metadata-quorum.sh describe --status
"$PY" -m examples.admin create                 # = kafka-topics.sh --create
"$PY" -m examples.admin describe               # = kafka-topics.sh --describe
"$PY" -m examples.console produce '{"message":"terminal-1"}' '{"message":"terminal-2"}'
"$PY" -m examples.console read 2               # = console-consumer --from-beginning
"$PY" -m examples.producer                     # 3 x ENVOYÉ
GROUP_ID=s2-groupe-a "$PY" -m examples.consumer   # 5
GROUP_ID=s2-groupe-a "$PY" -m examples.consumer   # 0
GROUP_ID=s2-groupe-b "$PY" -m examples.consumer   # 5
"$PY" -m examples.admin group s2-groupe-a      # = kafka-consumer-groups.sh --describe
```
Remplir `docs/S2.md` au fur et à mesure. `.env` et `.secrets/` ne doivent jamais être partagés ni commités.
