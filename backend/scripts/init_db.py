#!/usr/bin/env python3
"""Initialize PostgreSQL database and execute schema + seed SQL files using psycopg2.

Runs without requiring the `psql` CLI to be on PATH. Reads DB URL from app.config.settings.
Usage (from backend folder, with venv active):
  .\.venv\Scripts\python.exe scripts\init_db.py
"""
import sys
from pathlib import Path
from urllib.parse import urlparse

import psycopg2

from app.config import settings


def parse_db_url(url: str):
    p = urlparse(url)
    dbname = p.path.lstrip("/") or "postgres"
    return {
        "user": p.username or "postgres",
        "password": p.password or "",
        "host": p.hostname or "localhost",
        "port": p.port or 5432,
        "dbname": dbname,
    }


def create_database_if_missing(pg_conn_info: dict, target_db: str):
    conn = None
    try:
        conn = psycopg2.connect(
            dbname="postgres",
            user=pg_conn_info["user"],
            password=pg_conn_info["password"],
            host=pg_conn_info["host"],
            port=pg_conn_info["port"],
        )
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (target_db,))
        if cur.fetchone():
            print(f"Database '{target_db}' already exists — skipping creation.")
            return
        print(f"Creating database '{target_db}'...")
        cur.execute(f'CREATE DATABASE "{target_db}"')
        print("Database created.")
    finally:
        if conn:
            conn.close()


def split_sql_statements(sql: str):
    """Split on top-level semicolons, without splitting inside dollar-quoted
    blocks (e.g. `$$ ... $$` PL/pgSQL function bodies), which themselves
    contain semicolons."""
    statements = []
    buffer = []
    dollar_tag = None
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if dollar_tag is None and ch == "$":
            j = sql.find("$", i + 1)
            if j != -1 and all(c.isalnum() or c == "_" for c in sql[i + 1:j]):
                dollar_tag = sql[i:j + 1]
                buffer.append(dollar_tag)
                i = j + 1
                continue
        elif dollar_tag is not None and sql.startswith(dollar_tag, i):
            buffer.append(dollar_tag)
            i += len(dollar_tag)
            dollar_tag = None
            continue

        if dollar_tag is None and ch == ";":
            stmt = "".join(buffer).strip()
            if stmt:
                statements.append(stmt)
            buffer = []
            i += 1
            continue

        buffer.append(ch)
        i += 1

    tail = "".join(buffer).strip()
    if tail:
        statements.append(tail)
    return statements


def run_sql_file(pg_conn_info: dict, db: str, path: Path):
    print(f"Applying {path} to database {db}...")
    sql = path.read_text(encoding="utf-8")
    statements = split_sql_statements(sql)
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=db,
            user=pg_conn_info["user"],
            password=pg_conn_info["password"],
            host=pg_conn_info["host"],
            port=pg_conn_info["port"],
        )
        cur = conn.cursor()
        for stmt in statements:
            try:
                cur.execute(stmt)
            except Exception as e:
                # print and continue — some scripts intentionally DROP/CREATE and may error if already present
                print(f"WARNING executing statement (continuing): {e}")
        conn.commit()
        print(f"Applied {path}.")
    finally:
        if conn:
            conn.close()


def main():
    repo_root = Path(__file__).resolve().parent.parent
    info = parse_db_url(settings.database_url)
    target_db = info["dbname"]

    try:
        create_database_if_missing(info, target_db)
    except Exception as e:
        print("Failed to create database:", e)
        sys.exit(1)

    try:
        run_sql_file(info, target_db, repo_root / "01_schema.sql")
        run_sql_file(info, target_db, repo_root / "02_seed_data.sql")
    except Exception as e:
        print("Failed to apply SQL files:", e)
        sys.exit(1)

    print("DB initialization complete.")


if __name__ == "__main__":
    main()
