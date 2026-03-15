import boto3
import os
from botocore.client import Config
from app.config import settings


def get_s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.s3_endpoint,
        aws_access_key_id=settings.s3_access_key,
        aws_secret_access_key=settings.s3_secret_key,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1",
    )


def upload_file(local_path: str, key: str, content_type: str = "video/mp4") -> str:
    """Upload a file to S3/MinIO. Returns the public URL."""
    client = get_s3_client()

    # Ensure bucket exists
    try:
        client.head_bucket(Bucket=settings.s3_bucket)
    except Exception:
        client.create_bucket(Bucket=settings.s3_bucket)

    client.upload_file(
        local_path,
        settings.s3_bucket,
        key,
        ExtraArgs={"ContentType": content_type},
    )

    return f"{settings.s3_endpoint}/{settings.s3_bucket}/{key}"


def download_file(key: str, local_path: str) -> None:
    """Download a file from S3/MinIO."""
    client = get_s3_client()
    client.download_file(settings.s3_bucket, key, local_path)


def delete_file(key: str) -> None:
    """Delete a file from S3/MinIO."""
    client = get_s3_client()
    client.delete_object(Bucket=settings.s3_bucket, Key=key)
