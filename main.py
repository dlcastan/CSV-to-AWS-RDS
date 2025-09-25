#!/usr/bin/env python3
import os, sys, csv
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv

def create_table_all_text(cur, schema, table, columns):
    safe_cols = []
    for c in columns:
        c2 = "".join(ch.lower() if (ch.isalnum() or ch == "_") else "_" for ch in c.strip())
        if c2 and c2[0].isdigit():
            c2 = f"c_{c2}"
        c2 = c2 or "col"
        safe_cols.append(c2)

    cur.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(schema)))
    cols_sql = [sql.SQL("{} TEXT").format(sql.Identifier(c)) for c in safe_cols]
    q = sql.SQL("CREATE TABLE IF NOT EXISTS {}.{} ({})").format(
        sql.Identifier(schema), sql.Identifier(table), sql.SQL(", ").join(cols_sql)
    )
    cur.execute(q)
    return safe_cols

def copy_csv(conn, schema, table, csv_path, sep=";"):
    with conn.cursor() as cur:
        with open(csv_path, "r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f, delimiter=sep)
            header = next(reader)
        dest_cols = create_table_all_text(cur, schema, table, header)
        conn.commit()

        with open(csv_path, "r", encoding="utf-8") as f:
            copy_sql = sql.SQL(
                "COPY {}.{} ({}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE, DELIMITER {}, NULL '')"
            ).format(
                sql.Identifier(schema),
                sql.Identifier(table),
                sql.SQL(", ").join([sql.Identifier(c) for c in dest_cols]),
                sql.Literal(sep),
            )
            cur.copy_expert(copy_sql.as_string(cur), f)
    conn.commit()

def main():
    if len(sys.argv) < 3:
        print("Uso: python main.py <ruta_csv> <nombre_tabla> [sep]", file=sys.stderr)
        print("Ej.: python main.py ./Dataset_Bank_Marketing.csv bank_marketing ';'", file=sys.stderr)
        sys.exit(1)

    csv_path = sys.argv[1]
    table = sys.argv[2]
    sep = sys.argv[3] if len(sys.argv) > 3 else ";"

    load_dotenv()
    host = os.getenv("PGHOST")
    port = int(os.getenv("PGPORT", "5432"))
    db   = os.getenv("PGDATABASE")
    user = os.getenv("PGUSER")
    pwd  = os.getenv("PGPASSWORD")
    schema = os.getenv("PGSCHEMA", "public")
    sslmode = os.getenv("PGSSLMODE") 

    if not all([host, port, db, user, pwd]):
        print("Faltan variables en .env (PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD).", file=sys.stderr)
        sys.exit(1)

    conn = psycopg2.connect(
        host=host, port=port, dbname=db, user=user, password=pwd,
        sslmode=sslmode
    )

    try:
        copy_csv(conn, schema, table, csv_path, sep=sep)
        print(f"✅ Cargado {csv_path} → {schema}.{table}")
    except Exception as e:
        conn.rollback()
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        conn.close()

if __name__ == "__main__":
    main()
