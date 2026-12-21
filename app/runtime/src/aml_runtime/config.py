"""agent.yaml and prompt.md for one agent. The prompt's hash is pinned in agent.yaml, so a prompt change that
doesn't bump the prompt version fails the tests (spec Application 5: a prompt change is a pull request)."""

import hashlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

AGENTS = ["triage", "diligence", "transactions", "screening", "drafter", "checker"]


@dataclass(frozen=True)
class AgentConfig:
    name: str
    version: str
    root: Path
    model_id: str
    temperature: float
    max_tokens: int
    prompt_version: str
    prompt_sha256: str
    tools: tuple[str, ...]
    tool_calls_per_round: int
    tokens_per_alert: int
    guardrail: str
    output_schema: str
    raw: dict[str, Any]

    @classmethod
    def load(cls, root: Path) -> "AgentConfig":
        doc: dict[str, Any] = yaml.safe_load((root / "agent.yaml").read_text())
        return cls(
            name=doc["name"],
            version=doc["version"],
            root=root,
            model_id=doc["model"]["id"],
            temperature=float(doc["model"]["temperature"]),
            max_tokens=int(doc["model"]["max_tokens"]),
            prompt_version=str(doc["prompt"]["version"]),
            prompt_sha256=doc["prompt"]["sha256"],
            tools=tuple(doc.get("tools") or ()),
            tool_calls_per_round=int(doc["limits"].get("tool_calls_per_round", 0)),
            tokens_per_alert=int(doc["limits"]["tokens_per_alert"]),
            guardrail=doc["guardrail"],
            output_schema=doc["output_schema"],
            raw=doc,
        )

    @property
    def prompt(self) -> str:
        return (self.root / str(self.raw["prompt"]["file"])).read_text()

    def prompt_hash(self) -> str:
        return hashlib.sha256(self.prompt.encode()).hexdigest()

    @property
    def closure_model(self) -> dict[str, Any] | None:
        """The Drafter's second model, for closures of likely false positives (decision 0095); None for the rest."""
        block: dict[str, Any] | None = self.raw.get("closure_model")
        return block

    def produced_by(self, model_id: str | None = None) -> dict[str, str]:
        return {
            "agent": self.name,
            "agent_version": self.version,
            "prompt_version": self.prompt_version,
            "model_id": model_id or self.model_id,
        }


def agents_dir() -> Path:
    """app/agents in the repo; in a container, AML_AGENTS_DIR points at the copied agent folders."""
    if env := os.environ.get("AML_AGENTS_DIR"):
        return Path(env)
    for parent in Path(__file__).resolve().parents:
        if (parent / "app" / "agents").is_dir():
            return parent / "app" / "agents"
    raise FileNotFoundError("app/agents not found")


def load(name: str, root: Path | None = None) -> AgentConfig:
    return AgentConfig.load(root or agents_dir() / name)
