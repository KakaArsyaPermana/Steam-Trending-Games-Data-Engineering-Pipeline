PANDAS_TRANSFORM_STEAMDB = {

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

PANDAS_TRANSFORM_STEAMSPY = {
    "columns" : ["appid", "name", "developer", "publisher", "price", "initialprice", "genre", "languages"],

    "rename_columns":{
    "appid": "app_id",
    "name": "game_name",
    "developer": "developer_name",
    "publisher": "publisher_name",
    "initialprice": "initial_price"
    },

    "astype": {
        "app_id": "string",
        "game_name": "string",
        "developer_name": "string",
        "publisher_name": "string",
        "price": "Int64",
        "initial_price": "Int64",
        "genre": "string",
        "languages": "string"
    },
    "clean_columns" : ["app_id", "game_name", "developer_name", "publisher_name", "initial_price","genre","languages"]
}