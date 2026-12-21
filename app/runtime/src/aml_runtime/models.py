"""The model an agent talks to, wrapped so the token cap and step limit hold whatever the model does."""

import os
from collections.abc import AsyncGenerator, AsyncIterable, Mapping
from typing import Any

from strands.models.model import Model

from aml_runtime.config import AgentConfig


class LimitReached(Exception):
    """The agent hit its token cap or step limit. The runner keeps what it has and marks the step incomplete."""


class CappedModel(Model):
    """Counts tokens and model calls across one agent's whole alert, and refuses to go past either limit.

    `allow_final` lets the runner make one last call, without tools, to collect findings after a limit stops the
    loop (spec Application 9: keep what it found so far).
    """

    def __init__(self, inner: Model, *, token_cap: int, max_calls: int) -> None:
        self.inner = inner
        self.token_cap = token_cap
        self.max_calls = max_calls
        self.tokens = 0
        self.calls = 0
        self.allow_final = False

    def update_config(self, **model_config: Any) -> None:
        self.inner.update_config(**model_config)

    def get_config(self) -> Any:
        return self.inner.get_config()

    def structured_output(
        self, output_model: Any, prompt: Any, system_prompt: str | None = None, **kwargs: Any
    ) -> AsyncGenerator[dict[str, Any], None]:
        return self.inner.structured_output(output_model, prompt, system_prompt, **kwargs)

    async def stream(
        self, messages: Any, tool_specs: Any = None, system_prompt: str | None = None, **kwargs: Any
    ) -> AsyncIterable[Any]:
        over = self.tokens >= self.token_cap or self.calls >= self.max_calls
        if over and not self.allow_final:
            raise LimitReached(f"{self.calls} model calls, {self.tokens} tokens")
        if over:
            self.allow_final = False
        self.calls += 1
        async for event in self.inner.stream(messages, tool_specs, system_prompt, **kwargs):
            if isinstance(event, Mapping) and "metadata" in event:
                self.tokens += int(event["metadata"].get("usage", {}).get("totalTokens", 0))
            yield event


def bedrock_model(cfg: AgentConfig, env: Mapping[str, str] = os.environ, closure: bool = False) -> Model:
    """Bedrock Converse on the app's own inference profile for the agent's model, with its guardrail (Technology 11).

    Profile and guardrail IDs come from the environment, set by Terraform per agent: AML_MODEL_PROFILE_ARN_<AGENT> is
    the profile this repo built for the agent's model (decision 0092). There's no shared fallback. With `closure`,
    the Drafter runs on its closure model instead, through AML_MODEL_PROFILE_ARN_<AGENT>_CLOSURE (decision 0095).
    """
    from strands.models.bedrock import BedrockModel

    key = cfg.name.upper()
    settings = {"temperature": cfg.temperature, "max_tokens": cfg.max_tokens}
    profile = env[f"AML_MODEL_PROFILE_ARN_{key}"]
    if closure:
        block = cfg.closure_model
        if block is None:
            raise ValueError(f"{cfg.name} has no closure model")
        settings = {"temperature": float(block["temperature"]), "max_tokens": int(block["max_tokens"])}
        profile = env[f"AML_MODEL_PROFILE_ARN_{key}_CLOSURE"]
    return BedrockModel(
        model_id=profile,
        temperature=settings["temperature"],
        max_tokens=int(settings["max_tokens"]),
        guardrail_id=env[f"AML_GUARDRAIL_ID_{key}"],
        # A pinned version, never DRAFT: the agent's role only lets a call through with this exact version (0081).
        guardrail_version=env[f"AML_GUARDRAIL_VERSION_{key}"],
        guardrail_trace="enabled",
        guardrail_redact_input=True,
        guardrail_redact_output=True,
    )


def make_model(cfg: AgentConfig, env: Mapping[str, str] = os.environ, closure: bool = False) -> Model:
    """The model double is for local runs and the sandbox only; prod refuses it. `closure` picks the Drafter's closure
    model (decision 0095)."""
    if env.get("AML_MODEL") == "double":
        if env.get("AML_ENVIRONMENT") == "prod":
            raise RuntimeError("the model double never runs in prod")
        from aml_stubs.model import ModelDouble

        return ModelDouble()
    return bedrock_model(cfg, env, closure)
