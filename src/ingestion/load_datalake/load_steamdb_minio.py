from src.config.config_load import MINIO_RAW
from botocore.exceptions import  ClientError
import json
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio

def load_steamdb_minio(body_data_games:str,body_data_appid:str):
    s3 = connection() # connection
    try: # validasi bucket 
        log_minio('info',"Memulai validasi bucket pada MinIO")
        check_bucket = s3.list_buckets() # check buecket
        bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]
        if MINIO_RAW['bucket_name'] in bucket_names: 
                log_minio('info',f"Bucket '{MINIO_RAW['bucket_name']}' tersedia")
        else:
            log_minio('warning',"Bucket tidak tersedia")
            log_minio('info',"Membuat bucket baru pada MinIO")
            s3.create_bucket(Bucket = MINIO_RAW['bucket_name'])
            check_bucket = s3.list_buckets()
            bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]
            if MINIO_RAW['bucket_name'] in bucket_names: 
                log_minio('info',f"Bucket '{MINIO_RAW['bucket_name']}' berhasil dibuat")
    except ClientError as e:
        log_minio('error',f'Error saat validasi bucket: {e}')
    
    # data steam db games
    try:
        # menubah data games ke dalam string of dict 
        body_data_games_json = json.dumps(body_data_games)
        # memasukan data extract steam db games ke dalam minio(data lake)
        log_minio('info','Memulai proses upload data steamdb games ke bucket MinIO')
        s3.put_object(
            Bucket = MINIO_RAW['bucket_name'],
            Key = MINIO_RAW['file_name_games'],
            Body =  body_data_games_json
        )
        log_minio('info','Data SteamDB games berhasil dimasukkan ke MinIO')
    except Exception as e:
        log_minio('error',f'Error saat upload data ke MinIO: {e}')
    
    # data app id
    try:
        # mengubah data app id ke dalam string of dict 
        body_data_appid_json = json.dumps(body_data_appid)
        # memasukan data extract steamdb appid ke dalam minio(data lake)
        log_minio('info','Memulai proses upload data staeamdb appid ke bucket MinIO')
        s3.put_object(
            Bucket = MINIO_RAW['bucket_name'],
            Key = MINIO_RAW['file_name_appid'],
            Body =  body_data_appid_json
        )
        log_minio('info','Data appid berhasil dimasukkan ke MinIO')
    except Exception as e:
        log_minio('error',f'Error saat upload data ke MinIO: {e}')