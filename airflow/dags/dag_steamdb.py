from airflow import DAG
from airflow.providers.standard.operators.python import PythonOperator
from src.config.config_dag import DAG_STEAMDB
from src.Ingestion.extract.extract_steamdb import extrcat_steamdb
from src.transfrom.transform_steamdb import transform_data_steamdb 
from src.load.load_fact_player_activity import load_fact_player_activity
from zoneinfo import ZoneInfo


with DAG(
    dag_id=DAG_STEAMDB["dag_id"],
    start_date=DAG_STEAMDB["start_date"],
    schedule=DAG_STEAMDB["schedule"],
    default_args=DAG_STEAMDB["default_args"],
    catchup=False
) as dag:

    extract = PythonOperator(
        task_id=DAG_STEAMDB["tasks"]["extract"],
        python_callable=extrcat_steamdb,
        do_xcom_push=False
    )

    transform = PythonOperator(
        task_id=DAG_STEAMDB["tasks"]["transform"],
        python_callable=transform_data_steamdb,
        do_xcom_push=False
    )

    load = PythonOperator(
        task_id=DAG_STEAMDB["tasks"]["load"],
        python_callable=load_fact_player_activity,
        do_xcom_push=False
    )

    extract >> transform >> load
