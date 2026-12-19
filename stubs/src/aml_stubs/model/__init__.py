"""A deterministic stand-in for Bedrock, for local tests and evals (decision 0039).

It's a Strands model provider, so the agents run their real code: the same prompts, tool loop, limits and output
checks. It reads only what a real model would see (the system prompt, the messages and the tool results), never
the labels, and answers with the same event stream Bedrock's ConverseStream sends. Its judgement is simple rules
per agent, which is enough to exercise the plumbing and the code-side controls, not to measure model quality.
"""

import json
import re
from collections.abc import AsyncGenerator, AsyncIterable
from typing import Any

from strands.models.model import Model

from aml_stubs.model import checker, drafter, investigators, triage
from aml_stubs.model.common import Turn

MODEL_ID = "local.model-double-v1"
POLICIES = {
    "triage": triage.decide,
    "diligence": investigators.diligence,
    "transactions": investigators.transactions,
    "screening": investigators.screening,
    "drafter": drafter.decide,
    "checker": checker.decide,
}
AGENT_RE = re.compile(r"^# (\w+) agent", re.MULTILINE)


def _tokens(x: Any) -> int:
    return max(1, len(json.dumps(x, default=str)) // 4)


class ModelDouble(Model):
    def __init__(self, **config: Any) -> None:
        self.config = {"model_id": MODEL_ID} | config
        self.turns = 0

    def update_config(self, **model_config: Any) -> None:
        self.config.update(model_config)

    def get_config(self) -> Any:
        return self.config

    def structured_output(
        self, output_model: Any, prompt: Any, system_prompt: str | None = None, **kwargs: Any
    ) -> AsyncGenerator[dict[str, Any], None]:
        raise NotImplementedError("the agents parse JSON from text; structured output isn't used")

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kwargs: Any
    ) -> AsyncIterable[Any]:
        m = AGENT_RE.search(system_prompt or "")
        if not m or m.group(1).lower() not in POLICIES:
            raise ValueError("the model double doesn't know this agent")
        turn: Turn = POLICIES[m.group(1).lower()](list(messages), [t["name"] for t in tool_specs or []])
        self.turns += 1
        yield {"messageStart": {"role": "assistant"}}
        out_chars = 0
        if turn.text is not None:
            yield {"contentBlockDelta": {"delta": {"text": turn.text}}}
            yield {"contentBlockStop": {}}
            out_chars += len(turn.text)
        for i, (name, args) in enumerate(turn.calls):
            tool_id = f"tooluse_{self.turns:04d}_{i:02d}"
            yield {"contentBlockStart": {"start": {"toolUse": {"toolUseId": tool_id, "name": name}}}}
            yield {"contentBlockDelta": {"delta": {"toolUse": {"input": json.dumps(args)}}}}
            yield {"contentBlockStop": {}}
            out_chars += len(json.dumps(args))
        yield {"messageStop": {"stopReason": "tool_use" if turn.calls else "end_turn"}}
        inp = _tokens(messages) + _tokens(system_prompt)
        out = max(1, out_chars // 4)
        yield {
            "metadata": {
                "usage": {"inputTokens": inp, "outputTokens": out, "totalTokens": inp + out},
                "metrics": {"latencyMs": 1},
            }
        }
