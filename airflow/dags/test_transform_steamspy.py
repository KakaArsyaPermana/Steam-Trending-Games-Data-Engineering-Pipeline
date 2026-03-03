from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from tests.test_transform_steamspy import test_transform_data_steamspy
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_transform_steamspy",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="test_transform_steamspy",
        python_callable=test_transform_data_steamspy,
    )