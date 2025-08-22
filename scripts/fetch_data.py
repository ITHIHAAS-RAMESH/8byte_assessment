import requests
import psycopg2
from psycopg2.extras import execute_values
import os

API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY","")
STOCKS = os.getenv("STOCKS","AAPL,TSLA").split(',')
DB_CONN = {
    "dbname": os.getenv("DB_NAME", "stocks"),
    "user": os.getenv("DB_USER", "airflow"),
    "password": os.getenv("DB_PASSWORD", "airflow"),
    "host": os.getenv("DB_HOST", "postgres"),
    "port": int(os.getenv("DB_PORT", 5432)),
}



def fetch_stock_data(symbol):
    if not symbol:
        print("Stock Symbol is Missing")
        return {}
    if not API_KEY:
        print("API KEY is Missing")
        return {}
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={symbol}&apikey={API_KEY}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return data
    except Exception as e:
        print("Error fetching data:", e)
        return {}

def transform_stock_data(symbol,**context):
    ti = context["ti"]
    raw_data = ti.xcom_pull(task_ids=f"fetch_stock_data_{symbol}")
    if not raw_data:
        return []

    time_series = raw_data.get("Time Series (Daily)", {})
    records = []
    for date, metrics in time_series.items():
        records.append((
            raw_data.get("Meta Data", {}).get("2. Symbol", "UNKNOWN"),
            date,
            float(metrics["1. open"]),
            float(metrics["2. high"]),
            float(metrics["3. low"]),
            float(metrics["4. close"]),
            int(float(metrics["5. volume"]))
        ))

    return records

def store_in_db(symbol,**context):
    ti = context["ti"]
    records = ti.xcom_pull(task_ids=f"transform_stock_data_{symbol}")
    if not records:
        print("No data to insert")
        return

    try:
        conn = psycopg2.connect(**DB_CONN)
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS stock_prices (
                symbol TEXT,
                date DATE,
                open NUMERIC,
                high NUMERIC,
                low NUMERIC,
                close NUMERIC,
                volume BIGINT,
                PRIMARY KEY (symbol, date)
            )
        """)
        insert_query = """
            INSERT INTO stock_prices (symbol, date, open, high, low, close, volume)
            VALUES %s
            ON CONFLICT (symbol, date) DO NOTHING
        """
        execute_values(cur, insert_query, records)
        conn.commit()
        cur.close()
        conn.close()
        print(f"Inserted {len(records)} records.")
    except Exception as e:
        print("DB error:", e)

if __name__ == "__main__":
    fetch_stock_data("AAPL")
    transform_stock_data("AAPL")
    store_in_db("AAPL")
