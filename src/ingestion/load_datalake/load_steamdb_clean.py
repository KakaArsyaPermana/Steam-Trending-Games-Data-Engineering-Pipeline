from src.config.config_load import MINIO_CLEAN
from botocore.exceptions import  ClientError
import json
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio

def load_steamdb_minio_clean(data_frame):
    s3 = connection()
    try:  # validasi bucket
        log_minio('info', "Memulai validasi bucket pada MinIO")

        check_bucket = s3.list_buckets()  # cek bucket
        bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]

        if MINIO_CLEAN['bucket_name'] in bucket_names:
            log_minio('info', f"Bucket '{MINIO_CLEAN['bucket_name']}' tersedia")
        else:
            log_minio('warning', "Bucket tidak tersedia")
            log_minio('info', "Membuat bucket baru pada MinIO")

            s3.create_bucket(Bucket=MINIO_CLEAN['bucket_name'])

            # validasi ulang setelah membuat bucket
            check_bucket = s3.list_buckets()
            bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]

            if MINIO_CLEAN['bucket_name'] in bucket_names:
                log_minio('info', f"Bucket '{MINIO_CLEAN['bucket_name']}' berhasil dibuat")

    except ClientError as e:
        log_minio('error', f'Error saat validasi bucket: {e}')

    #data steam db clean
    try:
        log_minio('info',f"Memulai proses upload {MINIO_CLEAN["file_name_fact_players"]} games clean ke bucket {MINIO_CLEAN["bucket_name"]}")
        # mengubah data frame menjadi 
        data_steamdb_clean_json = data_frame.to_json(orient="records", lines=False,date_format="iso")
        log_minio('info',f"Memulai proses upload data staeamdb clean ke bucket {MINIO_CLEAN["bucket_name"]}")
        s3.put_object(
            Bucket = MINIO_CLEAN['bucket_name'],
            Key = MINIO_CLEAN["file_name_fact_players"],
            Body =  data_steamdb_clean_json
        )
        log_minio('info',f'Data {MINIO_CLEAN["file_name_fact_players"]} berhasil dimasukkan ke MinIO')
    except Exception as e:
        log_minio('error',f'Error saat upload data ke MinIO: {e}')
    except:
        pass
