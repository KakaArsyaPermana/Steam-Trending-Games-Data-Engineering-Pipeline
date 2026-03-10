SELECT name
FROM system.databases
WHERE name == 'steam_trends'
SETTINGS query_cache_system_table_handling='ignore';