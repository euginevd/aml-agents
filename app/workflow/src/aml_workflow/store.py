"""Where a run keeps its documents. Step Functions state is capped at 256 KB, so plans, findings, drafts and
verdicts live here and the state carries only IDs. In AWS it's the run bucket (KMS-encrypted, replicated to
Melbourne); the audit record goes to the audit bucket under object lock."""

import json
import os
from typing import Any, Protocol


class RunStore(Protocol):
    def put(self, key: str, doc: Any) -> None: ...

    def get(self, key: str) -> Any: ...

    def keys(self, prefix: str) -> list[str]: ...


class MemoryStore:
    def __init__(self) -> None:
        self.docs: dict[str, str] = {}

    def put(self, key: str, doc: Any) -> None:
        self.docs[key] = json.dumps(doc)

    def get(self, key: str) -> Any:
        return json.loads(self.docs[key])

    def keys(self, prefix: str) -> list[str]:
        return sorted(k for k in self.docs if k.startswith(prefix))


class S3Store:  # pragma: no cover - exercised in the deployed environments
    def __init__(self, bucket: str | None = None, client: Any = None) -> None:
        import boto3

        self.bucket = bucket or os.environ["AML_RUN_BUCKET"]
        self.client = client or boto3.client("s3")

    def put(self, key: str, doc: Any) -> None:
        self.client.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=json.dumps(doc).encode(),
            ContentType="application/json",
            ServerSideEncryption="aws:kms",
        )

    def get(self, key: str) -> Any:
        return json.loads(self.client.get_object(Bucket=self.bucket, Key=key)["Body"].read())

    def keys(self, prefix: str) -> list[str]:
        pages = self.client.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=prefix)
        return sorted(o["Key"] for p in pages for o in p.get("Contents", []))


def run_prefix(alert_id: str, trace_id: str) -> str:
    return f"runs/{alert_id}/{trace_id}/"
