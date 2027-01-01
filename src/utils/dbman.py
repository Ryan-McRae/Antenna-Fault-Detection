"""Functions for talking to the PostgreSQL database.

The login details come from the .env file, so nothing private is in the code.
"""

import os

import pandas as pd
import psycopg2
from dotenv import load_dotenv

load_dotenv()
# Database connection parameters

db_params = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "database": os.getenv("DB_NAME", "fault_detection"),
    "user": os.environ["DB_USER"],
    "password": os.environ["DB_PASSWORD"],
}

def extract(query:str):
    """Run a query and get the result back as a DataFrame.

    Args:
        query: The SQL query to run, usually a select.

    Returns:
        A pandas DataFrame, or None if something went wrong.
    """
    conn = None
    try:
        conn = psycopg2.connect(**db_params)
        df = pd.read_sql_query(query, conn)
        return df

    except Exception as e:
        print(f"Error connecting to PostgreSQL: {e}")
    finally:
        if conn is not None:
            conn.close()

def create(query: str):
    """Run a single query that changes the database.

    Use this when we don't need any data back, like creating or dropping a table.

    Args:
        query: The SQL query to run.

    Returns:
        True if it worked, or None if something went wrong.
    """
    try:
        with psycopg2.connect(**db_params) as conn:
            with conn.cursor() as cur:
                cur.execute(query)
                return True

    except Exception as e:
        print(f"Error while executing query {e}")

def n_create(queries:list):
    """Same as create, but for a list of queries.

    They all run together, so if one fails then none of them are saved.

    Args:
        queries: The SQL queries to run, in order.

    Returns:
        True if they all worked, or None if something went wrong.
    """
    try:
        with psycopg2.connect(**db_params) as conn:
            with conn.cursor() as cur:
                for query in queries:
                    cur.execute(query)
                return True

    except Exception as e:
        print(f"Error while executing query {e}")
