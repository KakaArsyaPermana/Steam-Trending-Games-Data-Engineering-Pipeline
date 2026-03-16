from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from src.config.config_dag import DAG_STEAMSPY
from src.Ingestion.extract.extract_steamspy import extrcat_steamspy
from src.transfrom.transform_steamspy import transform_data_steamspy
from src.load.load_dim_games import load_dim_games
from zoneinfo import ZoneInfo

with DAG(
    dag_id=DAG_STEAMSPY["dag_id"],
    start_date=DAG_STEAMSPY["start_date"],
    schedule=DAG_STEAMSPY["schedule"],
    default_args=DAG_STEAMSPY["default_args"],
    catchup=False
) as dag:

    extract = PythonOperator(
        task_id=DAG_STEAMSPY["tasks"]["extract"],
        python_callable=extrcat_steamspy,
        do_xcom_push=False
    )

    transform = PythonOperator(
        task_id=DAG_STEAMSPY["tasks"]["transform"],
        python_callable=transform_data_steamspy,
        do_xcom_push=False
    )

    load = PythonOperator(
        task_id=DAG_STEAMSPY["tasks"]["load"],
        python_callable=load_dim_games,
        do_xcom_push=False
    )

    extract >> transform >> load