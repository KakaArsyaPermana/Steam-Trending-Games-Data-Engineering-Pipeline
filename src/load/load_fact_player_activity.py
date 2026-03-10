from src.utilitis.connection_clickhouse import connection_clickhouse
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio,log_clickhouse
from src.config.config_load import MINIO_CLEAN , CLICKHOUSE_FACT_TABLE , CLICKHOUSE_CONNECTION
from datetime import datetime
import json 
import pandas as pd
import pytz
from io import BytesIO

def load_fact_player_activity():
    # membuat connection ke 
    client = connection_clickhouse()

    # mengambil data fact dataframe untuk dimasukan ke clickhouse
    data_fact_datalake, data_fact_metadata = load_data_fact()

    # mengambil kolom extracted_at dari metadata untuk proses validasi / pembandingan data untuk logic 
    data_fact_datalake_banding = data_fact_metadata["extracted_at"]

    # valdiasi database dan table
    validasi(client)

    # mengubah data menjadi list 
    try:
        # memasukan data ke dalam data warehouse dengan logic
        data_fact_datawarehouse = client.query(f"SELECT max(extracted_at) from {CLICKHOUSE_FACT_TABLE["name_fact_table"]} LIMIT 1 ")
        if data_fact_datalake_banding == data_fact_datawarehouse.result_set[0][0]:
            log_clickhouse("info","data sudah di masukan")
        else:
            client.insert_df(
                            CLICKHOUSE_FACT_TABLE["name_fact_table"],
                            data_fact_datalake
                        )    
            log_clickhouse('info',f'berhasil data memasukan dengan jumlah {len(data_fact_datalake)}')
    except Exception as e:
        raise ValueError(f"error, gagal load data {e}")



# fungsi mengambil data dari data lake fact 
def load_data_fact():
    s3 = connection()

    try:
        log_minio('info',f'validasi bucket {MINIO_CLEAN["bucket_name"]}')

        check_bucket =  s3.list_buckets()
        validasi_bucket = [bucket['Name'] for bucket in check_bucket["Buckets"]]
        if MINIO_CLEAN["bucket_name"] in validasi_bucket:
            log_minio("info",f'bucket {MINIO_CLEAN["bucket_name"]} tersedia')
            ## ambil data 
            try:
                log_minio('info',f'melakukan proses pengambilan data {MINIO_CLEAN["file_name_fact_players"]}')
                reponse = s3.get_object(
                    Bucket = MINIO_CLEAN["bucket_name"],# nama bucket
                    Key =  MINIO_CLEAN["file_name_fact_players"]# nama object 
                )
                data_fact = reponse["Body"].read()
                # data fact yang akan dimasukan 
                data_fact_df = pd.read_parquet(BytesIO(data_fact))

                # untuk perbandingan logic pada saat mau insert
                data_fact_dict = data_fact_df.iloc[0].to_dict()
                if data_fact_dict:
                    log_minio("info","data berhasil di ambil")
                    return data_fact_df,data_fact_dict
                else:
                    raise ValueError("data tidak ada")
            except:
                raise ValueError("gagal melakukan proses pengambilan data")
        else:
            raise ValueError(f"Bucket {MINIO_CLEAN['bucket_name']} tidak ditemukan")
    except:
        raise ValueError('gagal_1')
    
def validasi(client):
    log_clickhouse('info',"melakukan validasi database dan table")
    try:
        # cek database
        with open(f"{CLICKHOUSE_FACT_TABLE["validasi_database_path"]}","r") as file:
            database = file.read()
            cek_database = client.query(database)
        if cek_database.result_set:
            log_clickhouse("info", f"database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tersedia")

            # cek table
            with open(f"{CLICKHOUSE_FACT_TABLE["validasi_table_fact_path"]}","r") as file:
                table = file.read()
                cek_table = client.query(table)
                
            if cek_table.result_set:
                log_clickhouse("info", f"table {CLICKHOUSE_FACT_TABLE["name_fact_table"]} pada database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tersedia")
                return True
            else:
                log_clickhouse("info", f"table {CLICKHOUSE_FACT_TABLE["name_fact_table"]}  tidak tersedia, membuat table {CLICKHOUSE_FACT_TABLE["name_fact_table"]} dengan nama column = {CLICKHOUSE_FACT_TABLE["name_fact_columns"]}")
                with open(f"{CLICKHOUSE_FACT_TABLE["create_table_fact_path"]}",'r') as file:
                    create_table = file.read()
                client.command(create_table)
                return True
        else:
            log_clickhouse("info", f"database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tidak tersedia")
            log_clickhouse("info", f"membuat database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']}")
            client.command(f"CREATE DATABASE {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']}")
    except Exception as e:
        log_clickhouse("error", f"gagal validasi clickhouse: {e}")
        return False
    
