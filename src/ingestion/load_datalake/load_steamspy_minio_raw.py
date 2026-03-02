from src.config.config_load import MINIO_RAW
from botocore.exceptions import  ClientError
import json
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio

def load_steamspy_minio(body_data_steamspy):
    s3 = connection() # connection
    try: # validasi bucket 
        log_minio('info',"Memulai validasi bucket pada MinIO")
        check_bucket = s3.list_buckets() # check buecket
        bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]

        if MINIO_RAW['bucket_name'] in bucket_names: 
            log_minio('info',f"Bucket '{MINIO_RAW['bucket_name']}' tersedia")
        else:
            log_minio('crtical',"Bucket tidak tersedia")
            raise Exception ('Upload ke MinIO gagal')

    except Exception as e:
        log_minio('error', f'Error saat validasi bucket: {e}')
        return False

    # memasukan data steam spy
    try:
        body_data_steamspy_json = json.dumps(body_data_steamspy)
        log_minio('info','Memulai proses upload data steamspy ke bucket MinIO')
        s3.put_object(
            Bucket = MINIO_RAW['bucket_name'],
            Key = MINIO_RAW['file_name_steamspy'],
            Body = body_data_steamspy_json.encode("utf-8")
        )
        log_minio('info','Data Steamspy berhasil dimasukkan ke MinIO')
        return True

    except Exception as e:
        log_minio('error',f'Error saat upload data ke MinIO: {e}')
        return False
