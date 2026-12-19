"""Policy and typology search. In AWS this is a Bedrock Knowledge Base loaded from knowledge/ by the pipeline and
read only at run time (spec Security 1, poisoned policy). Locally, aml_stubs.knowledge searches the same files."""

import os
from typing import Any


class BedrockKnowledgeBase:
    """Retrieves passages with the Bedrock Agent Runtime Retrieve API. The ID comes from AML_KNOWLEDGE_BASE_ID."""

    def __init__(self, knowledge_base_id: str | None = None, client: Any = None) -> None:
        self.id = knowledge_base_id or os.environ["AML_KNOWLEDGE_BASE_ID"]
        if client is None:
            import boto3  # in the Lambda runtime, not a local dependency

            client = boto3.client("bedrock-agent-runtime")
        self.client = client

    def search(self, query: str, k: int) -> list[dict[str, Any]]:
        res = self.client.retrieve(
            knowledgeBaseId=self.id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": k}},
        )
        out = []
        for r in res.get("retrievalResults", []):
            uri = (r.get("location", {}).get("s3Location") or {}).get("uri", "")
            out.append(
                {
                    "doc": uri.rsplit("/knowledge/", 1)[-1],
                    "section": (r.get("metadata") or {}).get("section", ""),
                    "text": r["content"]["text"],
                    "score": round(float(r.get("score", 0.0)), 3),
                }
            )
        return out
