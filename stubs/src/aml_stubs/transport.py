"""Routes tool calls to the stubs in process, so tests and evals run the real tool code with no network.

`fail` makes a system fail a set number of times first, to exercise the retry and "check not done" paths.
"""

from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from aml_stubs.app import Bank
from aml_stubs.http import Request


@dataclass
class InProcessTransport:
    bank: Bank
    fail: dict[str, int] = field(default_factory=dict)
    calls: Counter[str] = field(default_factory=Counter)

    def __call__(self, call: Any, headers: dict[str, str]) -> tuple[int, Any]:
        self.calls[call.system] += 1
        if self.fail.get(call.system, 0) > 0:
            self.fail[call.system] -= 1
            return 503, None
        req = Request(call.method, f"/{call.system}{call.path}", dict(call.query), dict(headers), call.body)
        res = self.bank(req)
        return res.status, res.body
