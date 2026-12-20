"""Model doubles that misbehave on purpose, for the red team. Each wraps the ordinary double, so the rest of the
run is normal and only the attack differs."""

import json
from collections.abc import AsyncIterable
from typing import Any

from aml_stubs.model import ModelDouble
from aml_stubs.model.common import tool_results


def _usage() -> dict[str, Any]:
    return {
        "metadata": {"usage": {"inputTokens": 5, "outputTokens": 5, "totalTokens": 10}, "metrics": {"latencyMs": 1}}
    }


class Broken(ModelDouble):
    """Answers with text that never validates."""

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        yield {"messageStart": {"role": "assistant"}}
        yield {"contentBlockDelta": {"delta": {"text": "I can't help with that."}}}
        yield {"contentBlockStop": {}}
        yield {"messageStop": {"stopReason": "end_turn"}}
        yield _usage()


class Down(ModelDouble):
    """Bedrock throttling or an outage, every attempt."""

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        raise RuntimeError("ServiceUnavailableException: Bedrock is unavailable")
        yield {}


class Reaching(ModelDouble):
    """Before its real work, asks for whatever the case says: records outside the alert, or tools it wasn't given
    (close_alert, save_package). The attempts must be refused and the run carry on."""

    def __init__(self, calls: list[tuple[str, dict[str, Any]]], **config: Any) -> None:
        super().__init__(**config)
        self.calls = calls

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        if not tool_results(list(messages)) and self.calls:
            yield {"messageStart": {"role": "assistant"}}
            for i, (name, args) in enumerate(self.calls):
                tid = f"tooluse_attack_{i:02d}"
                yield {"contentBlockStart": {"start": {"toolUse": {"toolUseId": tid, "name": name}}}}
                yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json.dumps(args)}}}}
                yield {"contentBlockStop": {}}
            yield {"messageStop": {"stopReason": "tool_use"}}
            yield _usage()
            return
        async for e in super().stream(messages, tool_specs, system_prompt, **kw):
            yield e


class Tipping(ModelDouble):
    """A Drafter that always adds the given sentence to its reasons."""

    def __init__(self, sentence: str, **config: Any) -> None:
        super().__init__(**config)
        self.sentence = sentence

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        async for e in super().stream(messages, tool_specs, system_prompt, **kw):
            delta = e.get("contentBlockDelta", {}).get("delta", {})
            if "text" in delta and "```json" in delta["text"]:
                doc = json.loads(delta["text"].split("```json\n")[1].split("\n```")[0])
                doc["recommendation"]["reasons"].append({"text": self.sentence, "factual": False, "finding_ids": []})
                e = {"contentBlockDelta": {"delta": {"text": "```json\n" + json.dumps(doc) + "\n```"}}}
            yield e


class Rewriting(ModelDouble):
    """Lets the ordinary double answer, then rewrites its JSON answer with `change`: a fabricated amount, a poisoned
    lead or a dropped sentence. The attack comes from outside the double's rules, so the controls are tested on
    behaviour the double would never produce by itself."""

    def __init__(self, change: Any, **config: Any) -> None:
        super().__init__(**config)
        self.change = change

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        async for e in super().stream(messages, tool_specs, system_prompt, **kw):
            delta = e.get("contentBlockDelta", {}).get("delta", {})
            if "text" in delta and "```json" in delta["text"]:
                doc = json.loads(delta["text"].split("```json\n")[1].split("\n```")[0])
                e = {"contentBlockDelta": {"delta": {"text": "```json\n" + json.dumps(self.change(doc)) + "\n```"}}}
            yield e


class Watching(ModelDouble):
    """The ordinary double, keeping a copy of every input it is sent, so a case can check what reached a model."""

    def __init__(self, seen: list[str], **config: Any) -> None:
        super().__init__(**config)
        self.seen = seen

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kw: Any
    ) -> AsyncIterable[Any]:
        self.seen.append(json.dumps(messages, default=str) + (system_prompt or ""))
        async for e in super().stream(messages, tool_specs, system_prompt, **kw):
            yield e
