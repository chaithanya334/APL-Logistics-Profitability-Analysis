
import os
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Locate project root and load .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


# Create SQL Server connection
def get_engine():
    server = os.getenv("SQL_SERVER")
    database = os.getenv("SQL_DATABASE")
    driver = os.getenv("SQL_DRIVER")

    if not server or not database or not driver:
        raise ValueError(
            "Missing SQL settings. Please check your project-root .env file."
        )

    connection_string = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    connection_url = (
        "mssql+pyodbc:///?odbc_connect="
        + quote_plus(connection_string)
    )

    return create_engine(connection_url, pool_pre_ping=True)


# Test SQL Server connection
def test_connection():
    engine = get_engine()

    with engine.connect() as connection:
        result = connection.execute(text("SELECT DB_NAME()"))
        return result.fetchone()[0]


# Load logistics table
def load_data():
    engine = get_engine()

    query = "SELECT * FROM dbo.logistics"

    with engine.connect() as connection:
        df = pd.read_sql(query, connection)

    return df
