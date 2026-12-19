"""Canonical hashing. The analyst's approval is bound to the alert ID and the draft's hash."""

import hashlib
import json
from typing import Any


def canonical(doc: Any) -> bytes:
    return json.dumps(doc, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha256(doc: Any) -> str:
    return hashlib.sha256(canonical(doc)).hexdigest()
