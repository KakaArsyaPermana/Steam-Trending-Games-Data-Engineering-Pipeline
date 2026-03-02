from src.config.config_load import MINIO_RAW
from src.config.config_transfrom import PANDAS_TRANSFORM_STEAMDB
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio
from src.config.config_log import log_pandas
from datetime import datetime
import pandas as pd
from src.Ingestion.load_datalake.load_steamdb_clean import load_steamdb_minio_clean

import json

def transform_data_steamdb():
    s3 = connection()
    
    try:
        log_minio('info','Mengambil data games dari bucket steam db')

        response = s3.get_object(
            Bucket=MINIO_RAW['bucket_name'],
            Key=MINIO_RAW['file_name_games']
        )

        data = response['Body'].read().decode("utf-8")

        if data:
            log_minio('info','data berhasil di ambil')

            # proses transofrmasi
            data_json = json.loads(data)
            df = data_transform(data=data_json)

            log_minio('info',f'transform data selesai\n{df.head()}')
            # proses memasukan data clean ke minio 
            load_steamdb_minio_clean(df)
        else:
            log_minio('critical','error')
            raise Exception("Data kosong dari MinIO")

    except Exception as e:
        log_minio('exception', f"Transform steamdb error: {str(e)}")
        raise Exception ('silahkan perika steam db proses')

def data_transform(data):
    try:
        log_pandas("INFO", "memulai transform data steamdb")

        # mengubah menjadi dataframe 
        df = pd.DataFrame(data)
        log_pandas("DEBUG", f"total data : {len(df)}")

        # 1. mengganti nama column
        df = df.rename(columns=PANDAS_TRANSFORM_STEAMDB['rename_columns'])
        log_pandas('info',f'column berhasil di rename menjadi : {PANDAS_TRANSFORM_STEAMDB['rename_columns']}')
        # 2. melakukan transformasi pada column ccu 
        if "concurrent_players" in df.columns:
            df["concurrent_players"] = (
                df["concurrent_players"]
                .astype(str)
                .str.replace(",", "", regex=False)
                .astype(int)
            )
            log_pandas("INFO", "Cleaning numeric concurrent_players selesai")

        # 3. transformasi nama column
        df = df.astype(PANDAS_TRANSFORM_STEAMDB['astype'])

        # 4. Check duplicated
        duplicated_count = df.duplicated().sum()

        if duplicated_count > 0:
            log_pandas("WARNING", f"Duplicated rows ditemukan: {duplicated_count}")
            df = df.drop_duplicates(subset={PANDAS_TRANSFORM_STEAMDB["drop_duplicates"]})
            log_pandas("INFO", "Duplicated rows berhasil dihapus")
        else:
            log_pandas("INFO", "Tidak ada duplicated data")

        # 5. Check null
        null_count = df.isnull().sum().sum()

        if null_count > 0:
            log_pandas("WARNING", f"Total null values: {null_count}")
        else:
            log_pandas("INFO", "Tidak ada null values")

        # 6. menambahkan column date time (asia/jakarta wib)  
        df["snapshot_at"] = pd.Timestamp.utcnow().tz_convert("Asia/Jakarta").floor("h").tz_localize(None)

        log_pandas("INFO", "Transform finished")

        return df

    except Exception as e:
        log_pandas("EXCEPTION", f"Transform error: {str(e)}")
        raise