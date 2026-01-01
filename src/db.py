import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor


def get_db_connection():
    return psycopg2.connect(
        host="localhost",        # or container name if using Docker
        port="5432",
        user="postgres",
        password="Akshit@27",
        dbname="trading_db"
    )


def load_trades_from_db():
    """
    Load raw trade blotter data from PostgreSQL
    Returns: pandas DataFrame
    """

    query = """
        SELECT
            trade_id,
            trade_date,
            commodity,
            quantity,
            unit,
            price,
            counterparty,
            country,
            currency
        FROM trades_blotter;
    """

    conn = get_db_connection()

    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    return df


def load_confirmations_from_db():
    """
    Load raw trade confirmation data from PostgreSQL
    Returns: pandas DataFrame
    """

    query = """
        SELECT
            trade_id,
            trade_date,
            commodity,
            quantity,
            unit,
            price,
            counterparty,
            country,
            currency
        FROM trades_confirmation;
    """

    conn = get_db_connection()

    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    return df
