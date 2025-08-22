from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os
sys.path.append("/opt/airflow/scripts")

from fetch_data import fetch_stock_data, transform_stock_data, store_in_db

default_args = {
    "owner": "airflow",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}
stocks = os.getenv("STOCKS","").split(',')

with DAG(
    dag_id="stock_data_pipeline",
    default_args=default_args,
    schedule_interval="@daily", 
    start_date=datetime(2025, 1, 1),
    catchup=False,
) as dag:
    
    for stock in stocks:
        fetch_task = PythonOperator(
            task_id=f"fetch_stock_data_{stock}",
            python_callable=fetch_stock_data,
            op_kwargs={"symbol": stock},
        )

        transform_task = PythonOperator(
            task_id=f"transform_stock_data_{stock}",
            python_callable=transform_stock_data,
            op_kwargs={"symbol": stock},
        )

        load_task = PythonOperator(
            task_id=f"load_stock_data_{stock}",
            python_callable=store_in_db,
            op_kwargs={"symbol": stock},
        )

    fetch_task >> transform_task >> load_task
