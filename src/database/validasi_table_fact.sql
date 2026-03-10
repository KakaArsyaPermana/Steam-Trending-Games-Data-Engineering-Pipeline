SELECT name
FROM system.tables
WHERE database = 'steam_trends' 
AND name = 'fact_player_activity'
SETTINGS query_cache_system_table_handling = 'ignore';