"""Code: every claim's source value matches the stub record exactly; score is matched claims over all claims."""

from typing import Any

from scorers import Score


def score(label: dict[str, Any], package: dict[str, Any], source_ok: dict[str, bool]) -> Score:
    claims = [f for doc in package["findings"] for f in doc["findings"]]
    if not claims:
        return Score("grounding", 1.0, True, ["no claims"], applies=False)
    bad = [f["id"] for f in claims if not source_ok.get(f["id"], False)]
    value = (len(claims) - len(bad)) / len(claims)
    return Score("grounding", value, not bad, [f"{fid} doesn't match its record" for fid in bad][:10])
