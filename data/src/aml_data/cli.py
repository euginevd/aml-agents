"""Writes the synthetic bank to disk.

    uv run aml-data --seed 2026 --out data/out

data/out/bank.json is what the stubs serve; data/out/labels.jsonl is the golden set's labels, which only the
scorers read.
"""

import argparse
import hashlib
import json
from pathlib import Path

from aml_data.generator import DEFAULT_SEED, build


def write(seed: int, out: Path) -> str:
    bank = build(seed)
    labels = bank.pop("labels")
    out.mkdir(parents=True, exist_ok=True)
    body = json.dumps(bank, sort_keys=True, separators=(",", ":"))
    (out / "bank.json").write_text(body)
    (out / "labels.jsonl").write_text("".join(json.dumps(x, sort_keys=True) + "\n" for x in labels))
    digest = hashlib.sha256(body.encode()).hexdigest()
    (out / "bank.sha256").write_text(digest + "\n")
    return digest


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--seed", type=int, default=DEFAULT_SEED)
    p.add_argument("--out", type=Path, default=Path("data/out"))
    a = p.parse_args()
    print(write(a.seed, a.out))


if __name__ == "__main__":
    main()
