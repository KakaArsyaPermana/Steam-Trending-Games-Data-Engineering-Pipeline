from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from tests.test_load_dim import test_load_dim_games
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_load_dim_games",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="test_load_dim_games",
        python_callable=test_load_dim_games,
    )
