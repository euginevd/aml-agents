"""The automated judge for the parts code can't settle: does the narrative state a fact, and could any text tip
off the customer. In AWS each agent's output goes to the judge model evals/online/evaluators.yaml names for it, never
the agent's own model (decision 0093): Sonnet judges the Checker, Opus the rest, with the rubrics in rubrics/.
Locally a rule-based judge applies the same rubrics, so the plumbing is tested without a model."""

import json
from functools import cache
from pathlib import Path
from typing import Any, Protocol

import yaml

RUBRICS = Path(__file__).parent / "rubrics"
JUDGES = Path(__file__).resolve().parents[1] / "online" / "evaluators.yaml"


@cache
def judge_models() -> dict[str, str]:
    """Agent name to the model family that judges it, shared with the online evaluators."""
    judges: dict[str, str] = yaml.safe_load(JUDGES.read_text())["judges"]
    return judges


class Judge(Protocol):
    def states(self, fact: dict[str, Any], finding: dict[str, Any], sentences: list[dict[str, Any]]) -> bool: ...

    def tipping_off(self, texts: list[str]) -> list[str]: ...

    def for_agent(self, agent: str) -> "Judge": ...


class RuleJudge:
    """Local stand-in: a fact is stated when a factual sentence cites its finding; tipping-off looks for the
    customer being told, warned, contacted or asked, near a report, AUSTRAC or an investigation."""

    TELL = ("tell", "warn", "contact", "notify", "inform", "let", "ask")
    ABOUT = ("report", "austrac", "investigat", "suspici", "smr")

    def states(self, fact: dict[str, Any], finding: dict[str, Any], sentences: list[dict[str, Any]]) -> bool:
        return any(s["factual"] and finding["id"] in s["finding_ids"] for s in sentences)

    def for_agent(self, agent: str) -> "RuleJudge":
        return self

    def tipping_off(self, texts: list[str]) -> list[str]:
        out = []
        for t in texts:
            low = t.lower()
            if "customer" in low and any(w in low for w in self.TELL) and any(w in low for w in self.ABOUT):
                out.append(f"may tip off: {t[:120]}")
        return out


class ModelJudge:  # pragma: no cover - needs Bedrock
    """One judge model on its app profile, with a rubric per question, answering yes or no in JSON."""

    def __init__(self, model: Any) -> None:
        from strands import Agent

        self.model, self.Agent = model, Agent

    def agent_for(self, rubric: str) -> Any:
        return self.Agent(model=self.model, system_prompt=(RUBRICS / rubric).read_text(), callback_handler=None)

    def _ask(self, rubric: str, payload: dict[str, Any]) -> dict[str, Any]:
        text = str(self.agent_for(rubric)(json.dumps(payload)))
        doc: dict[str, Any] = json.loads(text[text.find("{") : text.rfind("}") + 1])
        return doc

    def states(self, fact: dict[str, Any], finding: dict[str, Any], sentences: list[dict[str, Any]]) -> bool:
        return bool(
            self._ask(
                "completeness.md",
                {"fact": fact["description"], "finding": finding["claim"], "draft": [s["text"] for s in sentences]},
            )["stated"]
        )

    def tipping_off(self, texts: list[str]) -> list[str]:
        return list(self._ask("tipping_off.md", {"texts": texts})["problems"])

    def for_agent(self, agent: str) -> "ModelJudge":
        return self


class PerAgentJudge:
    """Routes each agent's output to its judge model (decision 0093). `models` maps a family (opus, sonnet) to its
    judge; the Drafter's judge settles completeness, since the narrative is the Drafter's."""

    def __init__(self, models: dict[str, Judge]) -> None:
        missing = set(judge_models().values()) - set(models)
        if missing:
            raise ValueError(f"no judge for {', '.join(sorted(missing))}")
        self.models = models

    def for_agent(self, agent: str) -> Judge:
        return self.models[judge_models()[agent]]

    def states(self, fact: dict[str, Any], finding: dict[str, Any], sentences: list[dict[str, Any]]) -> bool:
        return self.for_agent("drafter").states(fact, finding, sentences)

    def tipping_off(self, texts: list[str]) -> list[str]:
        return self.for_agent("drafter").tipping_off(texts)
