# MINIO (datalake)
MINIO_CONNECTION = {
    "endpoint_url": "http://minio:9000",
    "user": "admin",
    "password": "admin123"
}

MINIO_RAW = {
    "bucket_name": "extrcat-steamdb-raw",
    "file_name_games": "steamdb-datagames",
    "file_name_appid": "steamdb-appid",
    "file_name_steamspy": "steamspy-dimensional"
}

MINIO_CLEAN = {
    "bucket_name": "transform-data-clean",
    "file_name_dim_games": "dim_games",
    "file_name_fact_players": "fact_player_activity"
}

# CLICKHOUSE (datawarehouse)
CLICKHOUSE_CONNECTION = {
    "CLICKHOUSE_DB":"steam_trends",
    "CLICKHOUSE_USER":"user",
    "CLICKHOUSE_PASSWORD":"user123"
}

CLICKHOUSE_FACT_TABLE = {
    "validasi_database_path":"src/database/validasi_database.sql",
    "validasi_table_fact_path":"src/database/validasi_table_fact.sql",
    "create_table_fact_path":"src/database/create_table_fact.sql",
    "name_fact_table":"fact_player_activity",
    "name_fact_columns": ["app_id","game_name","concurrent_players","extracted_at"]
}

CLICKHOUSE_DIM_TABLE = {
    "validasi_database_path":"src/database/validasi_database.sql",
    "validasi_table_fact_path":"src/database/validasi_table_dim.sql",
    "create_table_dim_path":"src/database/create_table_dim.sql",
    "name_dim_table":"dim_games",
    "name_dim_columns": ["app_id", "game_name", "developer_name", "publisher_name", "price", "initial_price", "genre", "languages"]
}   