from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from tests.test_load_fact import test_fact_player_activity
from zoneinfo import ZoneInfo

with DAG(
    dag_id = "test_fact_player_activity",
    catchup=False,
    schedule=None
    ) as dag:

    task1 = PythonOperator(
        task_id="test_fact_player_activity",
        python_callable=test_fact_player_activity,
    )
