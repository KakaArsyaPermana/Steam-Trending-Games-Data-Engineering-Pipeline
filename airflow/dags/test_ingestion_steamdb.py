from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from src.Ingestion.extract.extract_steamdb import extrcat_steamdb
from tests.test_extract_steamdb import test_extrcat_steamdb
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_ingestion_steamdb",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="ingestion_data_steamdb",
        python_callable=test_extrcat_steamdb,
    )
