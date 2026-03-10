from src.utilitis.connection_clickhouse import connection_clickhouse
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio,log_clickhouse
from src.config.config_load import MINIO_CLEAN , CLICKHOUSE_DIM_TABLE , CLICKHOUSE_CONNECTION
import pandas as pd
from io import BytesIO

def load_dim_games():
    # membuat connection ke 
    client = connection_clickhouse()

    # mengambil data dim untuk dimasukan ke dalam clickhouse
    data_dim_datalake = load_dim_data()

    # validasi database dan table
    validasi(client)

    try:
        # mengambil data app_id yang berada di clckhouse
        data_dim_datawarehouse = client.query(f"SELECT app_id FROM {CLICKHOUSE_DIM_TABLE["name_dim_table"]}").result_set
        data_dim_datawarehouse_list = [data[0] for data in data_dim_datawarehouse]

        # logic = membandingkan 2 app id yang ada di clichouse dan yang akan dimasukan , supaya tidak terjadi duplicated ambil nya hanya yang tidak ada di datawarehouse
        data_dim_datalake_filter = data_dim_datalake[~data_dim_datalake["app_id"].isin(data_dim_datawarehouse_list)]
       
        count_data = len(data_dim_datalake_filter)

        if not count_data:
            log_clickhouse("info","tidak ada data terbaru dalam dim_games")
        else:
            log_clickhouse("info",f"terdapat data baru dengan jumlah = {count_data}")
            # memasukan data yang sudah di filter ke dalam table 
            client.insert_df(
                CLICKHOUSE_DIM_TABLE["name_dim_table"],
                data_dim_datalake_filter
                ) 
            log_clickhouse("info","data berhasil dimasukan")
    except Exception as e:
        raise ValueError(f"Terjadi error: {e}")



def load_dim_data():
    # membuat connection  minio
    s3 = connection()
    try:
        # melakukan validasi bucket 
        log_minio('info',f'validasi bucket {MINIO_CLEAN["bucket_name"]}')

        check_bucket =  s3.list_buckets()
        validasi_bucket = [bucket['Name'] for bucket in check_bucket["Buckets"]]
        if MINIO_CLEAN["bucket_name"] in validasi_bucket:
            log_minio("info",f'bucket {MINIO_CLEAN["bucket_name"]} tersedia')
            
            try:
                log_minio('info',f'melakukan proses pengambilan data {MINIO_CLEAN["file_name_dim_games"]}')
                response = s3.get_object(
                    Bucket = MINIO_CLEAN["bucket_name"],# nama bucket
                    Key =  MINIO_CLEAN["file_name_dim_games"]# nama object 
                )
                data_dim = response["Body"].read()
                # data dim yang akan dimasukan 
                data_dim_df = pd.read_parquet(BytesIO(data_dim))

                if len(data_dim_df) > 0 :
                    log_minio("info","data berhasil di ambil")
                    return data_dim_df
                else:
                    raise ValueError("data tidak ada")
            except Exception as e:
                raise ValueError(f"gagal melakukan proses pengambilan data = {e}")
        else:
            raise ValueError(f"Bucket {MINIO_CLEAN['bucket_name']} tidak ditemukan")
        
    except Exception as e:
     raise ValueError(f"gagal dalam melakukan proses: {e}")
    
def validasi(client):
    log_clickhouse("info", "melakukan validasi database dan table")

    try:
        # cek database
        with open(CLICKHOUSE_DIM_TABLE["validasi_database_path"], "r") as file:
            database = file.read()
            cek_database = client.query(database)

        if cek_database.result_set:
            log_clickhouse("info", f"database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tersedia")

            # cek table
            with open(CLICKHOUSE_DIM_TABLE["validasi_table_fact_path"], "r") as file:
                table = file.read()
                cek_table = client.query(table)

            if cek_table.result_set:
                log_clickhouse("info", f"table {CLICKHOUSE_DIM_TABLE['name_dim_table']} pada database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tersedia")
                return True
            else:
                log_clickhouse("info", f"table {CLICKHOUSE_DIM_TABLE['name_dim_table']} tidak tersedia, membuat table")
                with open(f"{CLICKHOUSE_DIM_TABLE['create_table_dim_path']}",'r') as file:
                    create_table = file.read()
                client.command(create_table)
                return True
        else:
            log_clickhouse("info", f"database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']} tidak tersedia")
            log_clickhouse("info", f"membuat database {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']}")
            client.command(f"CREATE DATABASE {CLICKHOUSE_CONNECTION['CLICKHOUSE_DB']}")
            return True

    except Exception as e:
        log_clickhouse("error", f"gagal validasi clickhouse: {e}")
        return False