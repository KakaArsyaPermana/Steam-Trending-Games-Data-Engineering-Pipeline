from src.config.config_load import MINIO_CLEAN
import json
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio


def load_steamspy_minio_clean(data_frame):
    s3 = connection()  # connection

    try:  # validasi bucket
        log_minio('info', "Memulai validasi bucket pada MinIO")

        check_bucket = s3.list_buckets()  # check bucket
        bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]

        if MINIO_CLEAN['bucket_name'] in bucket_names:
            log_minio('info', f"Bucket '{MINIO_CLEAN['bucket_name']}' tersedia")
        else:
            log_minio('critical', "Bucket tidak tersedia")
            raise Exception('Upload ke MinIO gagal')

    except Exception as e:
        log_minio('error', f"Error saat validasi bucket: {e}")
        return False

    # memasukkan data steamspy ke clean bucket
    try:
        data_steamdb_clean_json = data_frame.to_json(orient="records", lines=False)

        log_minio('info', f"Memulai proses upload data {MINIO_CLEAN['file_name_dim_games']} ke bucket {MINIO_CLEAN['bucket_name']}")

        s3.put_object(
            Bucket=MINIO_CLEAN['bucket_name'],
            Key=MINIO_CLEAN["file_name_dim_games"],
            Body=data_steamdb_clean_json
        )

        log_minio('info', f"Data {MINIO_CLEAN['file_name_dim_games']} berhasil dimasukkan ke {MINIO_CLEAN['bucket_name']}")

        return True

    except Exception as e:
        log_minio('error', f"Error saat upload data ke MinIO: {e}")
        return False