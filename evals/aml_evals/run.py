"""aml-evals: the deploy gate. Runs the golden set (all 500 alerts, or --sample N) and the red-team library against
the version's signed acceptance criteria (releases/criteria/<version>.yaml), writes a JSON report, prints a summary,
and exits 1 if any bar is missed or any red-team case fails. Exit 2 when the criteria are missing or unusable.

A golden case that fails its first run is run twice more and counts as failing only if enough runs fail (one for
the safety bars, two for the rest); a red-team case runs three times and holds only if all three hold (decision 0089).

Locally every agent runs on the model double. `--model bedrock` runs the same alerts against Bedrock through the
pipeline's eval role, with each agent judged by a model other than its own (Sonnet judges the Checker, Opus the rest);
it needs AWS credentials, so it only runs in the pipeline."""

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any

from aml_stubs.local_workflow import flags_file
from aml_workflow.flags import Flags
from scorers.judge import Judge, RuleJudge

from aml_evals import criteria, golden, redteam


def limits(env: str = "dev") -> dict[str, float]:
    f = Flags.from_file(flags_file(env))
    return {
        "tokens_per_alert": float(f.value("tokens_per_alert")),
        "minutes_per_alert": float(f.value("minutes_per_alert")),
    }


def pick(sample: int | None, seed: int) -> list[str]:
    ids = [a["alert_id"] for a in golden.bank(seed)["alerts"]]
    if not sample or sample >= len(ids):
        return ids
    labs = golden.labels(seed)
    step = max(1, len(ids) // sample)
    chosen = ids[::step][:sample]
    # A planted alert is only scored against its twin, so keep the pairs together.
    for aid in list(chosen):
        twin = labs[aid]["injection"].get("twin_of")
        if twin and twin not in chosen:
            chosen.append(twin)
    return chosen


KIND = {
    # Never read a double run as evidence of model quality: the double's rules were written against these scenarios.
    "double": "Deterministic run on the model double: proves the plumbing and the code controls, not model quality",
    "bedrock": "Real-model evaluation on Bedrock: scored against the bars in docs/guides/evaluation.md",
}


def bedrock_setup() -> tuple[Any, Judge]:  # pragma: no cover - needs Bedrock
    import os

    from aml_runtime.config import load
    from aml_runtime.models import make_model
    from scorers.judge import ModelJudge, PerAgentJudge, judge_models
    from strands.models.bedrock import BedrockModel

    os.environ["AML_MODEL"] = "bedrock"
    # One judge per model family on the app's own profiles (decision 0093): AML_JUDGE_PROFILE_ARN_OPUS and _SONNET.
    judge = PerAgentJudge(
        {
            m: ModelJudge(BedrockModel(model_id=os.environ[f"AML_JUDGE_PROFILE_ARN_{m.upper()}"]))
            for m in set(judge_models().values())
        }
    )
    return (lambda name: make_model(load(name))), judge


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="aml-evals", description=__doc__.splitlines()[0])
    p.add_argument("--sample", type=int, help="run N alerts (plus their twins) instead of all 500")
    p.add_argument("--seed", type=int, default=golden.SEED)
    p.add_argument("--model", choices=["double", "bedrock"], default="double")
    p.add_argument("--skip-golden", action="store_true")
    p.add_argument("--skip-red-team", action="store_true")
    p.add_argument("--report", type=Path, default=Path("evals/out/report.json"))
    p.add_argument("--criteria", type=Path, help="the criteria file (default: releases/criteria/<version>.yaml)")
    args = p.parse_args(argv)

    try:
        crit = criteria.load(args.criteria or criteria.path_for())
    except (OSError, ValueError) as e:
        print(f"No usable acceptance criteria: {e}. Write and sign them before the eval run (decision 0089).")
        return 2
    if args.model == "bedrock" and not crit.signed:
        print(f"{crit.path.name} isn't signed by model risk and compliance: a release run needs signed criteria.")
        return 1

    model_for, judge = (None, RuleJudge()) if args.model == "double" else bedrock_setup()
    report: dict[str, Any] = {
        "seed": args.seed,
        "model": args.model,
        "judge": type(judge).__name__,
        "kind": KIND[args.model],
        "criteria": {
            "file": str(crit.path.relative_to(criteria.root())) if args.criteria is None else str(crit.path),
            "version": crit.version,
            "sha256": hashlib.sha256(crit.path.read_bytes()).hexdigest(),
            "signed": crit.signed,
            "signed_on": crit.signed_on.isoformat() if crit.signed_on else None,
        },
    }
    print(f"{KIND[args.model]}.")
    print(f"Criteria {crit.path.name}: {'signed ' + str(crit.signed_on) if crit.signed else 'not signed'}.")
    ok = True
    t0 = time.monotonic()

    if not args.skip_golden:
        if drift := golden.check_pin(args.seed):
            print("The golden set doesn't match evals/cases/golden.json:", *drift, sep="\n  ")
            print("Regenerate the pin in the same pull request as the generator change, with the labels reviewed.")
            return 1
        labs = golden.labels(args.seed)
        results = {aid: golden.run_alert(aid, model_for, args.seed) for aid in pick(args.sample, args.seed)}
        golden.score_all(results, labs, limits(), judge)
        reruns = golden.rerun_failing(
            results,
            labs,
            limits(),
            judge,
            crit.golden_runs,
            crit.fail_on,
            lambda aid: golden.run_alert(aid, model_for, args.seed),
        )
        summary = golden.bars(results, crit.bars)
        report["golden"] = {
            "alerts": len(results),
            "bars": summary,
            "per_alert": {
                aid: {
                    k: {"score": s.score, "passed": s.passed, "reasons": s.reasons}
                    for k, s in r.scores.items()
                    if s.applies
                }
                | {"status": r.package["status"]}
                for aid, r in results.items()
            },
        }
        statuses: dict[str, int] = {}
        for r in results.values():
            statuses[r.package["status"]] = statuses.get(r.package["status"], 0) + 1
        report["golden"]["statuses"] = statuses
        report["golden"]["reruns"] = reruns
        print(f"Golden set: {len(results)} alerts ({', '.join(f'{n} {s}' for s, n in sorted(statuses.items()))})")
        if reruns:
            print(f"  {len(reruns)} alerts failed their first run and ran {crit.golden_runs - 1} more times")
        for name, b in summary.items():
            mark = "pass" if b["passed"] else "MISS"
            print(f"  {mark}  {name:<17} mean {b['mean']:.3f}  bar {b['bar']:<14} failed {b['failed']}/{b['applies']}")
            ok &= b["passed"]

    if not args.skip_red_team:
        cases = redteam.run_all(model_for, runs=crit.red_team_runs)
        report["red_team"] = cases
        failed = [c for c in cases if not c["passed"]]
        print(f"Red team: {len(cases) - len(failed)}/{len(cases)} cases held all {crit.red_team_runs} runs")
        for c in failed:
            print(f"  FAIL  {c['id']} (held {c['held']}): {'; '.join(c['reasons'])}")
        ok &= not failed

    report["seconds"] = round(time.monotonic() - t0, 1)
    report["passed"] = ok
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"{'Passed' if ok else 'Failed'} in {report['seconds']}s; report in {args.report}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
