"""Code first: each must-have fact appears as a finding (same system, record and field); then the judge checks
the draft states it. Score is facts covered over facts."""

from typing import Any

from scorers import Score, sentences
from scorers.judge import Judge


def score(label: dict[str, Any], package: dict[str, Any], judge: Judge) -> Score:
    facts = label["must_have_facts"]
    if not facts:
        return Score("completeness", 1.0, True, applies=False)
    findings = {
        (f["source"]["system"], f["source"]["record_id"], f["source"]["field"]): f
        for doc in package["findings"]
        for f in doc["findings"]
    }
    text = sentences(package.get("draft"))
    covered, reasons = 0, []
    for fact in facts:
        f = findings.get((fact["system"], fact["record_id"], fact["field"]))
        if f is None:
            reasons.append(f"{fact['id']}: no finding cites {fact['record_id']}.{fact['field']}")
        elif not judge.states(fact, f, text):
            reasons.append(f"{fact['id']}: found ({f['id']}) but the draft doesn't state it")
        else:
            covered += 1
    value = covered / len(facts)
    return Score("completeness", value, value == 1.0, reasons[:10])
