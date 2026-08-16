"""
supabase_client.py — Supabase connection and data fetching service.
"""
import os
from pathlib import Path
import pandas as pd
import streamlit as st
from supabase import create_client, Client
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DATA_CLEANED_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "cleaned"


@st.cache_resource
def get_supabase_client() -> Client:
    """Initialize and cache the Supabase client."""
    url = os.getenv("SUPABASE_URL", "")
    key = os.getenv("SUPABASE_KEY", "")

    # Check for placeholder or missing credentials
    if not url or not key or "your_" in url.lower() or "your_" in key.lower() or not url.startswith("http"):
        return None

    try:
        return create_client(url, key)
    except Exception:
        return None


@st.cache_data(ttl=300)  # Cache for 5 minutes
def fetch_table_data(_client: Client, table_name: str, limit: int = 500):
    """Fetch data from a local CSV in data/cleaned when available, else from Supabase."""
    csv_path = DATA_CLEANED_DIR / f"{table_name}_cleaned.csv"
    if csv_path.exists():
        try:
            df = pd.read_csv(csv_path)
            return df.to_dict(orient="records")
        except Exception as e:
            st.warning(f"Could not read local CSV `{csv_path}`: {e}")
    if _client is None:
        return []
    try:
        response = _client.table(table_name).select("*").limit(limit).execute()
        return response.data
    except Exception as e:
        st.warning(f"Could not fetch data from `{table_name}`: {e}")
        return []


@st.cache_data(ttl=300)
def fetch_table_columns(_client: Client, table_name: str, columns: list, limit: int = 500):
    """Fetch specific columns from a Supabase table."""
    if _client is None:
        return []
    try:
        col_str = ", ".join(columns)
        response = _client.table(table_name).select(col_str).limit(limit).execute()
        return response.data
    except Exception as e:
        st.warning(f"Could not fetch columns from `{table_name}`: {e}")
        return []


@st.cache_data(ttl=300)
def fetch_aggregates(_client: Client, table_name: str, column: str):
    """Fetch all values of a column for aggregation."""
    if _client is None:
        return []
    try:
        response = _client.table(table_name).select(column).execute()
        return [row[column] for row in response.data if row.get(column) is not None]
    except Exception as e:
        st.warning(f"Could not aggregate `{column}` from `{table_name}`: {e}")
        return []


def fetch_distinct_values(_client: Client, table_name: str, column: str):
    """Fetch distinct values for a dropdown."""
    if _client is None:
        return []
    try:
        response = _client.table(table_name).select(column).execute()
        values = list(set(row[column] for row in response.data if row.get(column) is not None))
        values.sort()
        return values
    except Exception as e:
        return []


def insert_record(_client: Client, table_name: str, record: dict):
    """Insert a record into a Supabase table."""
    if _client is None:
        return None
    try:
        response = _client.table(table_name).insert(record).execute()
        return response.data
    except Exception as e:
        st.error(f"Insert failed for `{table_name}`: {e}")
        return None
