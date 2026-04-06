"""Insert/update/delete rows to generate CDC events (run against the OLTP Postgres)."""

from __future__ import annotations

import argparse
import os

import psycopg2


def connect_dsn() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql://app:appsecret@127.0.0.1:5434/cdc_demo",
    )


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument(
        "--dsn",
        default=connect_dsn(),
        help="Postgres connection URI (default: local port 5434 from docker-compose).",
    )
    args = p.parse_args()

    conn = psycopg2.connect(args.dsn)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO customers (name, email)
                VALUES ('CDC Demo', 'cdc-demo@example.com')
                RETURNING id
                """
            )
            new_id = cur.fetchone()[0]
            print(f"INSERT customers id={new_id}")

            cur.execute(
                """
                INSERT INTO orders (customer_id, order_total, status)
                VALUES (%s, %s, %s)
                RETURNING id
                """,
                (new_id, 123.45, "paid"),
            )
            oid = cur.fetchone()[0]
            print(f"INSERT orders id={oid}")

            cur.execute(
                "UPDATE orders SET status = %s, order_total = order_total + 1 WHERE id = %s",
                ("shipped", oid),
            )
            print(f"UPDATE orders id={oid}")

            cur.execute("DELETE FROM orders WHERE id = %s", (oid,))
            print(f"DELETE orders id={oid}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
