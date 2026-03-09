
from src.config.config_load import MINIO_RAW
from src.config.config_transfrom import PANDAS_TRANSFORM_STEAMSPY
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio
from src.config.config_log import log_pandas
from datetime import datetime
import pandas as pd
import json
from src.Ingestion.load_datalake.load_steamspy_clean import load_steamspy_minio_clean


def transform_data_steamspy():
    s3 = connection()
    
    try:
        log_minio('info','Mengambil data games dari bucket steamspy')

        response = s3.get_object(
            Bucket=MINIO_RAW['bucket_name'],
            Key=MINIO_RAW['file_name_steamspy']
        )

        data = response['Body'].read().decode("utf-8")

        if data:
            log_minio('info','data berhasil di ambil')

            # proses transformasi
            data_json = json.loads(data)
            df = data_transform(data=data_json)
            log_minio('info',f'transform data selesai')
             # proses memasukan data clean ke minio 
            load_steamspy_minio_clean(data_parquet_clean=df)
            return df
        else:
            log_minio('critical','error')
            raise Exception("Data kosong dari MinIO")

    except Exception as e:
        log_minio('exception', f"Transform steamspy error: {str(e)}")
        raise Exception('silahkan periksa steamspy proses')
    
def data_transform(data):
    try:
        # 1. jadikan dataframe
        log_pandas("INFO", "Step 1 - Membuat DataFrame dari data steamspy")
        log_pandas("INFO", "memulai transform data steamspy")
        df = pd.DataFrame(data)
        log_pandas("DEBUG", f"total data : {len(df)}")

        # 2 . replace empty string jadi NaN
        log_pandas("INFO", "Step 2 - Replace empty string menjadi n/a")
        df = df.replace(r'^\s*$', "n/a", regex=True)

        # 3. memilih column yang digunakan 
        log_pandas("INFO", "Step 3 - Selecting columns sesuai config")
        df = df[PANDAS_TRANSFORM_STEAMSPY['columns']]

        # 4 transformasi nama column
        log_pandas("INFO", "Step 4 - Rename columns")
        df = df.rename(columns=PANDAS_TRANSFORM_STEAMSPY['rename_columns'])

        # 5. mengubah tipe data 
        log_pandas("INFO", "Step 5 - Convert dtype pandas")
        df = df.astype(PANDAS_TRANSFORM_STEAMSPY['astype'])

        # 6. check duplicated
        log_pandas("INFO", "Step 6 - Validasi duplicated rows")
        duplicated_count = df.duplicated(
            subset=PANDAS_TRANSFORM_STEAMSPY["clean_columns"]
        ).sum()

        if duplicated_count > 0:
            log_pandas("WARNING", f"Duplicated rows ditemukan: {duplicated_count}")
            df = df.drop_duplicates(
                subset=PANDAS_TRANSFORM_STEAMSPY["clean_columns"]
            )
            log_pandas("INFO", "Duplicated rows berhasil dihapus")
        else:
            log_pandas("INFO", "Tidak ada duplicated data")

        # 7. Check null
        log_pandas("INFO", "Step 7 - Validasi null values")
        null_count = df.isnull().sum().sum()

        if null_count > 0:
            log_pandas("WARNING", f"Total null values: {null_count}")
            for col in df.columns:
                if df[col].dtype == "string":
                    df[col] = df[col].fillna("n/a")
            log_pandas("INFO", "Null values berhasil ditangani")
        else:
            log_pandas("INFO", "Tidak ada null values")

        # 7. ubah menjadi parquet 
        df = df.to_parquet(index=False)
        log_pandas("INFO", f"Data berhasil di transform ke Parquet")
        log_minio('info',f'transform data selesai')
        return df
    
    except Exception as e:
        log_pandas("CRITICAL", f"Transform steamspy gagal: {e}")
        raise Exception ('gagal')