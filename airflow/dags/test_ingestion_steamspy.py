from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from src.Ingestion.extract.extract_steamspy import extrcat_steamspy
from tests.test_extract_steamspy import test_extrcat_steamspy
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_ingestion_steamspy",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="ingestion_data_steamspy",
        python_callable=extrcat_steamspy,
    )