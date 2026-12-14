"""Remplace psql (rien d'installé en local : Psycopg embarque sa propre libpq).

python -m novamarket.sql "SELECT ..."              # rôle applicatif nova_app (variables PG* de env.sh)
python -m novamarket.sql -t "SELECT COUNT(*) ..."  # sortie brute, comme psql -XAt
python -m novamarket.sql -f infra/schema.sql       # exécute un fichier
python -m novamarket.sql <<'SQL' ... SQL           # lit l'entrée standard
python -m novamarket.sql --admin -d defaultdb -f infra/roles.sql   # compte avnadmin d'Aiven

Comme psql -v ON_ERROR_STOP=1 : arrêt à la première erreur, code de sortie 3.
Comprend \\getenv VAR ENV et :'VAR' (utilisés par infra/roles.sql).
"""
import argparse
import os
import re
import sys

import psycopg
from psycopg import sql


def instructions(texte):
    variables, lignes = {}, []
    for ligne in texte.splitlines():
        m = re.match(r"\s*\\getenv\s+(\w+)\s+(\w+)\s*$", ligne)
        if m:
            variables[m[1]] = os.environ[m[2]]
        elif not ligne.lstrip().startswith("--"):
            lignes.append(ligne)
    for instr in "\n".join(lignes).split(";"):
        if instr.strip():
            yield instr.strip(), variables


def afficher(cur, brut):
    if cur.description is None:
        if not brut:
            print(cur.statusmessage)
        return
    rows = cur.fetchall()
    if brut:
        for r in rows:
            print("|".join("" if v is None else str(v) for v in r))
        return
    noms = [c.name for c in cur.description]
    cells = [["" if v is None else str(v) for v in r] for r in rows]
    larg = [max([len(n)] + [len(r[i]) for r in cells]) for i, n in enumerate(noms)]
    print(" " + " | ".join(n.center(w) for n, w in zip(noms, larg)))
    print("-" + "-+-".join("-" * w for w in larg) + "-")
    for r in cells:
        print(" " + " | ".join(v.ljust(w) for v, w in zip(r, larg)))
    print(f"({len(rows)} row{'s' if len(rows) != 1 else ''})\n")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("requete", nargs="?")
    p.add_argument("-f", "--fichier")
    p.add_argument("-d", "--base")
    p.add_argument("-t", "--brut", action="store_true")
    p.add_argument("--admin", action="store_true")
    a = p.parse_args()
    texte = open(a.fichier).read() if a.fichier else (a.requete or sys.stdin.read())

    params = {"autocommit": True}
    if a.admin:
        params.update(user=os.environ["AIVEN_PG_ADMIN_USER"],
                      password=os.environ["AIVEN_PG_ADMIN_PASSWORD"],
                      dbname=a.base or "defaultdb")
    elif a.base:
        params["dbname"] = a.base
    try:
        with psycopg.connect(**params) as conn:
            for instr, variables in instructions(texte):
                instr = re.sub(r":'(\w+)'",
                               lambda m: sql.Literal(variables[m[1]]).as_string(conn), instr)
                afficher(conn.execute(instr), a.brut)
    except psycopg.Error as e:
        print(f"ERROR:  {str(e).strip()}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
