from src.config.config_load import MINIO_CONNECTION
import boto3
from botocore.exceptions import (
    NoCredentialsError,
    PartialCredentialsError,
    EndpointConnectionError,
    ClientError
)


def connection():
    try:
        s3 = boto3.client(
        "s3",
        endpoint_url=MINIO_CONNECTION["endpoint_url"],   # https yang ada di docker
        aws_access_key_id=MINIO_CONNECTION["user"],         # username
        aws_secret_access_key=MINIO_CONNECTION["password"]     # pasword
    )
        return s3
    except NoCredentialsError:
        print(" Kredensial tidak ditemukan.")
    except PartialCredentialsError:
        print(" Kredensial tidak lengkap.")
    except EndpointConnectionError:
        print(" Tidak bisa terhubung ke endpoint MinIO.")
    except ClientError as e:
        print(" Error dari client:", e)
    except Exception as e:
        print(" Error tak terduga:", e)
