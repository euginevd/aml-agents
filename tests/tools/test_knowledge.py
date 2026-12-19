from typing import Any

from aml_stubs.knowledge import LocalKnowledgeBase
from aml_tools.knowledge import BedrockKnowledgeBase


def test_local_search_finds_the_right_guide() -> None:
    kb = LocalKnowledgeBase()
    assert kb.search("cash deposits under the $10,000 threshold", 3)[0]["doc"] == "typologies/structuring.md"
    assert kb.search("tipping off tell the customer", 3)[0]["doc"] == "tipping-off.md"
    assert kb.search("zzz qqq", 3) == []


def test_bedrock_adapter_shapes_results() -> None:
    class Client:
        def retrieve(self, **kw: Any) -> dict[str, Any]:
            assert kw["knowledgeBaseId"] == "KB123"
            assert kw["retrievalConfiguration"]["vectorSearchConfiguration"]["numberOfResults"] == 2
            return {
                "retrievalResults": [
                    {
                        "content": {"text": "Several cash deposits"},
                        "score": 0.81234,
                        "location": {"s3Location": {"uri": "s3://bucket/knowledge/typologies/structuring.md"}},
                        "metadata": {"section": "Indicators"},
                    }
                ]
            }

    got = BedrockKnowledgeBase("KB123", Client()).search("cash", 2)
    assert got == [
        {"doc": "typologies/structuring.md", "section": "Indicators", "text": "Several cash deposits", "score": 0.812}
    ]
