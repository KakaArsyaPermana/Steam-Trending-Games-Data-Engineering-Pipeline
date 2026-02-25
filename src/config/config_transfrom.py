PANDAS_TRANSFORM = {

    "rename_columns": {
        "appid": "app_id",
        "name": "game_name",
        "player":"concurrent_players"
    },
    "astype": {
        "app_id": "string",
        "game_name": "string",
        "concurrent_players":"int"
    },
    "drop_duplicates": ["app_id","game_name","concurrent_players"]
}