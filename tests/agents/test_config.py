"""Each agent's config and prompt: pinned model, pinned prompt hash, tools matching the Cedar policy."""

import hashlib

import pytest
import yaml
from aml_runtime.config import AGENTS, agents_dir, load
from aml_tools.tools import AGENT_TOOLS

FAMILY = {
    "triage": "haiku",
    "diligence": "sonnet",
    "transactions": "sonnet",
    "screening": "sonnet",
    "drafter": "sonnet",
    "checker": "opus",
}


def test_six_agents() -> None:
    assert sorted(p.name for p in agents_dir().iterdir() if p.is_dir()) == sorted(AGENTS)


@pytest.mark.parametrize("name", AGENTS)
def test_agent_config(name: str) -> None:
    cfg = load(name)
    assert cfg.name == name and cfg.guardrail == f"aml-agents-{name}"
    assert cfg.model_id.startswith("au.anthropic.claude-") and cfg.raw["model"]["family"] == FAMILY[name]
    assert cfg.model_id.split("-")[1] == FAMILY[name] or FAMILY[name] in cfg.model_id
    assert list(cfg.tools) == AGENT_TOOLS[name]
    assert (cfg.tool_calls_per_round == 15) is bool(cfg.tools)
    assert cfg.tokens_per_alert == 60000
    for f in ["prompt.md", "agent.yaml", "pyproject.toml", f"src/aml_agent_{name}/__init__.py"]:
        assert (cfg.root / f).is_file(), f


@pytest.mark.parametrize("name", AGENTS)
def test_prompt_hash_pinned(name: str) -> None:
    """Changing prompt.md means bumping prompt.version and updating prompt.sha256 in the same pull request."""
    cfg = load(name)
    assert cfg.prompt_hash() == cfg.prompt_sha256, f"update prompt.sha256 and bump prompt.version in {name}"
    assert cfg.prompt.startswith(f"# {name.capitalize()} agent\n")


def test_checker_differs_from_drafter() -> None:
    assert load("checker").model_id != load("drafter").model_id


@pytest.mark.parametrize("name", AGENTS)
def test_prompts_carry_the_rules(name: str) -> None:
    text = load(name).prompt.lower()
    assert "untrusted_text" in text or name in ("drafter", "checker")
    assert "```json" in text
    if name in ("drafter", "checker"):
        assert "tipping" in text


def test_agent_yaml_is_plain_yaml() -> None:
    for name in AGENTS:
        doc = yaml.safe_load((agents_dir() / name / "agent.yaml").read_text())
        assert (
            hashlib.sha256((agents_dir() / name / doc["prompt"]["file"]).read_bytes()).hexdigest()
            == (doc["prompt"]["sha256"])
        )
