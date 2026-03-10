import clickhouse_connect
from clickhouse_connect.driver.exceptions import ClickHouseError
from src.config.config_load import CLICKHOUSE_CONNECTION
from src.config.config_log import log_clickhouse

def connection_clickhouse():
    try:
        log_clickhouse("INFO", "Mencoba koneksi ke ClickHouse...")

        client = clickhouse_connect.get_client(
            host='clickhouse',  # nama service docker
            port=8123,             # port docker 
            username=CLICKHOUSE_CONNECTION["CLICKHOUSE_USER"],
            password=CLICKHOUSE_CONNECTION["CLICKHOUSE_PASSWORD"],
            database=CLICKHOUSE_CONNECTION["CLICKHOUSE_DB"]
        )
    
        # test koneksi
        client.command("SELECT 1")

        log_clickhouse("INFO", "Koneksi ClickHouse berhasil ")
        return client

    except ClickHouseError as ch_err:
        log_clickhouse("ERROR", f"ClickHouse error: {ch_err}")
        raise

    except Exception as e:
        log_clickhouse("CRITICAL", f"Gagal koneksi ke ClickHouse: {e}")
        raise