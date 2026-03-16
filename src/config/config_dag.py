from datetime import datetime,timedelta
from zoneinfo import ZoneInfo

DAG_STEAMDB = {
    "dag_id": "etl_steamdb_hourly",
    "start_date": datetime(2026, 1, 1, 6, 20, tzinfo=ZoneInfo("Asia/Jakarta")),
    "schedule": "15 * * * *",
    "default_args": {
        "retries": 2,
        "retry_delay": timedelta(minutes=1)
    },

    "tasks": {
        "extract": "extract_steamdb",
        "transform": "transform_data_steamdb",
        "load": "load_data_fact_player"
    }
}

DAG_STEAMSPY = {
    "dag_id": "etl_steamspy_monthly",
    "start_date": datetime(2026, 1, 1, 6, 20, tzinfo=ZoneInfo("Asia/Jakarta")),
    "schedule": "@monthly",
    "default_args": {
        "retries": 2,
        "retry_delay": timedelta(minutes=1)
    },

    "tasks": {
        "extract": "extract_steamspy",
        "transform": "transform_data_steamspy",
        "load": "load_data_dim_games"
    }
}