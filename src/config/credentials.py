"""
credentials.py
──────────────
Retrieves SRM credentials from AWS Secrets Manager.

Used in CI pipelines where injecting env vars is less practical than
storing secrets in AWS.  Falls back gracefully — env.py catches any
ImportError or runtime exception and uses environment variables instead.

Setup (one-time, done by DevOps):
    aws secretsmanager create-secret \
        --name srm/qa/credentials \
        --secret-string '{"username":"user@example.com","password":"s3cr3t"}'

IAM requirement:
    The Jenkins / Bitbucket agent's IAM role must have
    secretsmanager:GetSecretValue on the secret ARN.
"""

import json
import os

import boto3
from botocore.exceptions import ClientError


_SECRET_NAME = os.getenv("AWS_SECRET_NAME", "srm/qa/credentials")
_AWS_REGION = os.getenv("AWS_DEFAULT_REGION", "us-east-1")


def _get_secret() -> dict:
    client = boto3.client("secretsmanager", region_name=_AWS_REGION)
    response = client.get_secret_value(SecretId=_SECRET_NAME)
    return json.loads(response["SecretString"])


_secret = _get_secret()

USER: str = _secret["username"]
PASSWORD: str = _secret["password"]
