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