SELECT name
FROM system.tables
WHERE database = 'steam_trends' 
AND name = 'dim_games'
SETTINGS query_cache_system_table_handling = 'ignore';