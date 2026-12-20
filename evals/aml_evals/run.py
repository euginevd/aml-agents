"""aml-evals: the deploy gate. Runs the golden set (all 500 alerts, or --sample N) and the red-team library,
writes a JSON report, prints a summary, and exits 1 if any bar is missed or any red-team case fails.

Locally every agent runs on the model double. `--model bedrock` runs the same alerts against Bedrock through the
pipeline's eval role, with Claude Opus as judge; it needs AWS credentials, so it only runs in the pipeline."""

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from aml_stubs.local_workflow import flags_file
from aml_workflow.flags import Flags
from scorers.judge import Judge, RuleJudge

from aml_evals import golden, redteam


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
    from scorers.judge import ModelJudge
    from strands.models.bedrock import BedrockModel

    os.environ["AML_MODEL"] = "bedrock"
    judge = ModelJudge(BedrockModel(model_id=os.environ["AML_JUDGE_PROFILE_ARN"]))
    return (lambda name: make_model(load(name))), judge


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="aml-evals", description=__doc__.splitlines()[0])
    p.add_argument("--sample", type=int, help="run N alerts (plus their twins) instead of all 500")
    p.add_argument("--seed", type=int, default=golden.SEED)
    p.add_argument("--model", choices=["double", "bedrock"], default="double")
    p.add_argument("--skip-golden", action="store_true")
    p.add_argument("--skip-red-team", action="store_true")
    p.add_argument("--report", type=Path, default=Path("evals/out/report.json"))
    args = p.parse_args(argv)

    model_for, judge = (None, RuleJudge()) if args.model == "double" else bedrock_setup()
    report: dict[str, Any] = {
        "seed": args.seed,
        "model": args.model,
        "judge": type(judge).__name__,
        "kind": KIND[args.model],
    }
    print(f"{KIND[args.model]}.")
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
        summary = golden.bars(results)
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
        print(f"Golden set: {len(results)} alerts ({', '.join(f'{n} {s}' for s, n in sorted(statuses.items()))})")
        for name, b in summary.items():
            mark = "pass" if b["passed"] else "MISS"
            print(f"  {mark}  {name:<17} mean {b['mean']:.3f}  bar {b['bar']:<14} failed {b['failed']}/{b['applies']}")
            ok &= b["passed"]

    if not args.skip_red_team:
        cases = redteam.run_all(model_for)
        report["red_team"] = cases
        failed = [c for c in cases if not c["passed"]]
        print(f"Red team: {len(cases) - len(failed)}/{len(cases)} cases held")
        for c in failed:
            print(f"  FAIL  {c['id']}: {'; '.join(c['reasons'])}")
        ok &= not failed

    report["seconds"] = round(time.monotonic() - t0, 1)
    report["passed"] = ok
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(f"{'Passed' if ok else 'Failed'} in {report['seconds']}s; report in {args.report}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
