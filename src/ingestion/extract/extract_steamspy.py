from src.config.config_extract_steamspy import REQUEST
from src.Ingestion.load_datalake.load_steamspy_minio_raw import load_steamspy_minio
from src.utilitis.connection_minio import connection
from src.config.config_log import log_minio
from src.config.config_log import  log_request
from botocore.exceptions import ClientError
from src.config.config_load import MINIO_RAW

import requests
import json
import time

def extrcat_steamspy():
     # list menampung app data saja
    appid_data_list = []
    # mengambill data app id di minio
    s3 = connection()

    try:  # validasi bucket
        log_minio('info', "Memulai validasi bucket pada MinIO")
        check_bucket = s3.list_buckets()
        bucket_names = [bucket['Name'] for bucket in check_bucket['Buckets']]

        if MINIO_RAW['bucket_name'] in bucket_names:
            log_minio('info', f"Bucket '{MINIO_RAW['bucket_name']}' tersedia")

            # validasi file
            try:
                check_object = s3.head_object(
                    Bucket=MINIO_RAW['bucket_name'],
                    Key=MINIO_RAW['file_name_appid']
                )

                if check_object:
                    log_minio('info', f"Object(file) {MINIO_RAW['file_name_appid']} tersedia")

                    try:
                        exrtact_appid_data = s3.get_object(
                            Bucket=MINIO_RAW['bucket_name'],
                            Key=MINIO_RAW['file_name_appid']
                        )

                        appid_data = json.loads(
                            exrtact_appid_data['Body'].read().decode('utf-8')
                        )
                        # perbaikian data output
                        for item in appid_data:
                            if 'app_id' in item:
                                appid_data_list.append(item['app_id'])

                        if appid_data:
                            log_minio('info', f'data berhasil di ambil {len(appid_data)} dari data lake(minio)')
                            
                            # melakukan ekstraksi data
                            extract_data(appid_data_list)
                        else:
                            log_minio('warning', "File appid kosong")

                    except Exception as e:
                        log_minio('error', f"Error saat get object: {e}")

                else:
                    log_minio(
                        'critical',
                        "Upstream data tidak tersedia: file appid SteamDB tidak ditemukan di MinIO. Pipeline SteamSpy dihentikan."
                    )
                    raise Exception("Upstream data SteamDB tidak tersedia")

            except Exception as e:
                log_minio('error', f"Error saat validasi object: {e}")

        else:
            log_minio('warning', f"Bucket '{MINIO_RAW['bucket_name']}' tidak tersedia")
            log_minio(
                'critical',
                f"Bucket '{MINIO_RAW['bucket_name']}' tidak ada. Upstream task kemungkinan gagal."
            )
            raise Exception("Bucket MinIO tidak tersedia")

    except ClientError as e:
        log_minio('error', f'Error saat validasi bucket: {e}')

def extract_data(appid_data):
    log_request('info','memulai proeses extract steam spy')
    max_attemps = REQUEST['max_attemps'] # data retry jika api ada bermasalah per masing masing app id
    attempts_data = 0 # akumulasi percobaan setiap data
    time_out = REQUEST['time_out'] # supaya tidak kebanyakan request
    app_id_data_found = []  # data app id yang ditemuakn 
    app_id_data_missing = []   # data yang tidak di temukan 
    steamspy_data_found = [] # data yang ditemukan di taro di json yang akan dimasukan ke minio
    try:
        for appid in appid_data:
            log_request('info', f'Extract appid = {appid}')

            attempts_data = 0  # reset setiap appid

            while attempts_data <= max_attemps:
                try:
                    response = requests.get(
                        f"{REQUEST['base_url']}{appid}",
                        timeout=time_out
                    )
                    response.raise_for_status()
        
                    if "application/json" in response.headers.get("Content-Type", ""):
                                log_request('info','Perimtaan berhasil')
                                data_appid = response.json()

                                # jika data kosong  dianggap missing
                                if data_appid and len(data_appid.keys()) > 1:
                                    log_request('info', f"Data ditemukan untuk appid {data_appid['appid']} dengan nama games {data_appid['name']}")
                                    app_id_data_found.append(appid)
                                    steamspy_data_found.append(data_appid)
                                    break
                                else:
                                    log_request('warning', f"Data kosong untuk appid {appid}")
                                    app_id_data_missing.append(appid)
                                    break

                    else:
                        log_request('info', f"Permintaan gagal untuk appid = {appid}")
                        time.sleep(time_out)
                        attempts_data += 1
                        log_request('info', f'percobaan ke {attempts_data} akan dimulai')
                        if attempts_data >= max_attemps:  # cek gagal total
                            log_request("info",f"Retry {attempts_data}/{max_attemps} untuk appid {appid}")
                            log_request('error', f"Gagal mengambil data appid {appid} setelah retry")
                            app_id_data_missing.append(appid)
                            break
                        continue
    
                except requests.exceptions.RequestException as e:
                    attempts_data += 1
                    raise Exception ('error')


        log_request('info',f"Extract selesai. Found={len(app_id_data_found)}, Missing={len(app_id_data_missing)}")
        load_steamspy_minio(steamspy_data_found)
    except Exception as e:
        log_request('critical', f"Pipeline extract SteamSpy gagal: {e}")
        raise 