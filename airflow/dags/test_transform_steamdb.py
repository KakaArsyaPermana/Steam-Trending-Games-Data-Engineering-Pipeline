from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from tests.test_transform_steamdb import test_transform_data_steamdb
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_transform_steamdb",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="test_transform_steamdb",
        python_callable=test_transform_data_steamdb,
    )