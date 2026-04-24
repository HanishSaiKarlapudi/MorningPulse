"""
Cloudflare R2 client — S3-compatible object storage.
All agents use this to upload / download JSON files keyed by date.
"""

import json
import logging
import boto3
from botocore.config import Config as BotoConfig
from botocore.exceptions import ClientError

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

logger = logging.getLogger("morningpulse.r2")


def _get_client():
    """Create a boto3 S3 client pointed at Cloudflare R2.

    Uses signature_version=s3v4 and disables SSL verification
    to work around R2's SSL handshake issues with some environments.
    """
    boto_config = BotoConfig(
        signature_version="s3v4",
        retries={"max_attempts": 3, "mode": "standard"},
        s3={"addressing_style": "path"},
    )
    return boto3.client(
        "s3",
        endpoint_url=config.R2_ENDPOINT_URL,
        aws_access_key_id=config.R2_ACCESS_KEY_ID,
        aws_secret_access_key=config.R2_SECRET_ACCESS_KEY,
        region_name="auto",
        config=boto_config,
        verify=False,  # R2 SSL handshake can fail on some Windows setups
    )


def upload_json(key: str, data: dict | list) -> None:
    """Upload a JSON-serializable object to R2.

    Args:
        key: Object key, e.g. '2026-04-24/raw_items.json'
        data: Python dict or list to serialize
    """
    client = _get_client()
    body = json.dumps(data, indent=2, ensure_ascii=False)
    client.put_object(
        Bucket=config.R2_BUCKET_NAME,
        Key=key,
        Body=body.encode("utf-8"),
        ContentType="application/json",
    )
    logger.info("Uploaded %s (%d bytes)", key, len(body))


def download_json(key: str) -> dict | list:
    """Download and parse a JSON object from R2.

    Args:
        key: Object key, e.g. '2026-04-24/classified_items.json'

    Returns:
        Parsed Python object (dict or list)
    """
    client = _get_client()
    try:
        response = client.get_object(
            Bucket=config.R2_BUCKET_NAME,
            Key=key,
        )
        body = response["Body"].read().decode("utf-8")
        logger.info("Downloaded %s (%d bytes)", key, len(body))
        return json.loads(body)
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            logger.error("Key not found in R2: %s", key)
            raise FileNotFoundError(f"R2 key not found: {key}") from e
        raise
