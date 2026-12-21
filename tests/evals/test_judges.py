"""No agent is judged by its own model (decision 0093): Sonnet judges the Checker, Opus the rest, offline and online."""

from pathlib import Path
from typing import Any

import yaml
from aml_evals import golden
from scorers import tipping_off
from scorers.judge import PerAgentJudge, RuleJudge, judge_models

ROOT = Path(__file__).resolve().parents[2]
AGENTS = sorted(p.name for p in (ROOT / "app" / "agents").iterdir() if (p / "agent.yaml").exists())


def family(agent: str) -> str:
    cfg: dict[str, Any] = yaml.safe_load((ROOT / "app" / "agents" / agent / "agent.yaml").read_text())
    return str(cfg["model"]["family"])


def test_every_agent_has_a_judge_on_another_model() -> None:
    judges = judge_models()
    assert set(judges) == set(AGENTS)
    for agent in AGENTS:
        assert judges[agent] != family(agent), f"{agent} is judged by its own model, {family(agent)}"


def test_sonnet_judges_the_checker_and_opus_the_rest() -> None:
    assert judge_models() == {a: ("sonnet" if a == "checker" else "opus") for a in AGENTS}


class Recording(RuleJudge):
    def __init__(self, name: str) -> None:
        self.name, self.seen = name, []  # type: ignore[var-annotated]

    def tipping_off(self, texts: list[str]) -> list[str]:
        self.seen.append(texts)
        return []


def test_tipping_off_sends_each_agents_text_to_its_judge() -> None:
    aid = next(a["alert_id"] for a in golden.bank()["alerts"] if a["scenario"] == "mule_proof_case")
    r = golden.run_alert(aid)
    opus, sonnet = Recording("opus"), Recording("sonnet")
    judge = PerAgentJudge({"opus": opus, "sonnet": sonnet})
    tipping_off.score(golden.labels()[aid], r.package, judge)
    checker_reasons = [c["reason"] for c in r.package["verdict"]["checks"] if c.get("reason")]
    assert sonnet.seen == [checker_reasons]
    drafted = [s for texts in opus.seen for s in texts]
    assert drafted and not set(drafted) & set(checker_reasons)


def test_a_judge_set_must_cover_every_judge_model() -> None:
    try:
        PerAgentJudge({"opus": RuleJudge()})
    except ValueError as e:
        assert "sonnet" in str(e)
    else:
        raise AssertionError("a missing Sonnet judge must be refused")
