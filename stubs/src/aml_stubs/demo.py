"""Runs one synthetic alert through the real workflow, agents and tools on this machine, and prints what the analyst
would see. No AWS: the agents run on the model double (decision 0039).

    uv run aml-demo                      # the money mule proof case
    uv run aml-demo --scenario rpt_fp_business --decision close
"""

import argparse
from typing import Any

from aml_data.generator import build

from aml_stubs.local_workflow import LocalSystem
from aml_stubs.store import Store


def _system(seed: int) -> tuple[LocalSystem, list[dict[str, Any]]]:
    bank = dict(build(seed))
    bank.pop("labels")  # the agents never see the golden-set labels
    return LocalSystem(store=Store.from_bank(bank)), bank["alerts"]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--scenario", default="mule_proof_case", help="a scenario from the synthetic bank")
    p.add_argument("--decision", default="approve", choices=["approve", "close", "escalate"])
    p.add_argument("--seed", type=int, default=2026)
    args = p.parse_args(argv)

    system, alerts = _system(args.seed)
    alert = next((a for a in alerts if a["scenario"] == args.scenario), None)
    if alert is None:
        p.error(f"no alert with scenario {args.scenario!r}; try one of {sorted({a['scenario'] for a in alerts})[:8]}")
    alert_id = alert["alert_id"]
    run = system.assign(alert_id)
    path = [h["state"] for h in run.history]
    pkg = system.package(alert_id)

    print(f"Alert {alert_id} ({alert['alert_type']}, rule {alert['rule_id']}), assigned to ANL-0001")
    print(f"Path: {' > '.join(dict.fromkeys(path))} (investigation rounds: {path.count('Investigate')})")
    print(f"Package: {pkg['status']}, {len(pkg['findings'])} findings, checker {pkg['verdict']['result']}")
    rec = pkg["draft"]["recommendation"]
    print(f"Recommendation: {rec['outcome']}")
    print(f"Run status: {run.status}, waiting for the analyst")

    res = system.decide(alert_id, args.decision, reason="Reviewed the evidence.")
    print(f"Analyst: {args.decision} ({res.status})")
    print(f"Run status: {run.status}, outcome {run.output['outcome'] if run.output else '-'}")
    if alert_id in system.bank.case_system.state.smrs:
        print("SMR file ready for the analyst to lodge with AUSTRAC by hand")
    print(f"Tool calls audited: {len(system.audit)}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
