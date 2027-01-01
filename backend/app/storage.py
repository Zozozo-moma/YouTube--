import boto3
from botocore.config import Config
from app.config import settings

def client():
    return boto3.client("s3", endpoint_url=settings.S3_ENDPOINT, aws_access_key_id=settings.S3_ACCESS_KEY, aws_secret_access_key=settings.S3_SECRET_KEY, region_name=settings.S3_REGION, config=Config(signature_version="s3v4"))

def ensure_bucket():
    s3 = client()
    try:
        s3.head_bucket(Bucket=settings.S3_BUCKET)
    except Exception:
        s3.create_bucket(Bucket=settings.S3_BUCKET)

def signed_url(key: str, download: bool = False) -> str:
    params = {"Bucket": settings.S3_BUCKET, "Key": key}
    if download:
        params["ResponseContentDisposition"] = f'attachment; filename="{key.rsplit("/", 1)[-1]}"'
    return client().generate_presigned_url("get_object", Params=params, ExpiresIn=900)
