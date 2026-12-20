"""Runs a Step Functions definition in process, for tests and evals. It covers the parts this workflow uses:
Task (with Retry, Catch, ResultPath, Parameters and .waitForTaskToken), Choice, Parallel, Pass, Succeed and Fail,
with JSONPath of the `$.a.b` kind. It isn't Step Functions; the definition is also validated by Terraform's
provider and, once deployed, by Step Functions itself."""

import copy
import json
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

Resource = Callable[[dict[str, Any]], Any]


def _iso_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


WAIT_SUFFIX = ".waitForTaskToken"
END = "__end__"


class StatesError(Exception):
    def __init__(self, error: str, cause: str = "") -> None:
        super().__init__(f"{error}: {cause}")
        self.error = error
        self.cause = cause


class Paused(Exception):
    def __init__(self, token: str) -> None:
        super().__init__(token)
        self.token = token


def get_path(data: Any, path: str) -> Any:
    if path == "$":
        return data
    cur = data
    for part in path[2:].split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise StatesError("States.Runtime", f"no {path} in the state")
        cur = cur[part]
    return cur


def has_path(data: Any, path: str) -> bool:
    try:
        get_path(data, path)
        return True
    except StatesError:
        return False


def set_path(data: Any, path: str | None, value: Any) -> Any:
    if path is None:
        return data
    if path == "$":
        return value
    out = copy.deepcopy(data) if isinstance(data, dict) else {}
    cur = out
    parts = path[2:].split(".")
    for part in parts[:-1]:
        cur = cur.setdefault(part, {})
    cur[parts[-1]] = value
    return out


def render(params: Any, data: Any, context: dict[str, Any]) -> Any:
    if isinstance(params, dict):
        out = {}
        for k, v in params.items():
            if k.endswith(".$"):
                out[k[:-2]] = get_path(context, "$" + v[2:]) if v.startswith("$$.") else get_path(data, v)
            else:
                out[k] = render(v, data, context)
        return out
    if isinstance(params, list):
        return [render(v, data, context) for v in params]
    return params


def _matches(rule: dict[str, Any], data: Any) -> bool:
    if "And" in rule:
        return all(_matches(r, data) for r in rule["And"])
    if "Or" in rule:
        return any(_matches(r, data) for r in rule["Or"])
    if "Not" in rule:
        return not _matches(rule["Not"], data)
    var = rule["Variable"]
    if "IsPresent" in rule:
        return has_path(data, var) is rule["IsPresent"]
    if not has_path(data, var):
        return False
    value = get_path(data, var)
    tests: dict[str, Callable[[Any, Any], bool]] = {
        "BooleanEquals": lambda a, b: a is b,
        "StringEquals": lambda a, b: bool(a == b),
        "NumericEquals": lambda a, b: bool(a == b),
        "NumericLessThan": lambda a, b: bool(a < b),
        "NumericLessThanEquals": lambda a, b: bool(a <= b),
        "NumericGreaterThan": lambda a, b: bool(a > b),
    }
    for op, test in tests.items():
        if op in rule:
            return test(value, rule[op])
    raise StatesError("States.Runtime", f"unsupported rule {rule}")


def _error_matches(names: list[str], error: str) -> bool:
    return (
        "States.ALL" in names
        or error in names
        or (error.startswith("States.") and "States.TaskFailed" in names and error not in ("States.Timeout",))
    )


@dataclass
class Execution:
    definition: dict[str, Any]
    resources: dict[str, Resource]
    history: list[dict[str, Any]] = field(default_factory=list)
    paused: dict[str, tuple[str, Any, dict[str, Any]]] = field(default_factory=dict)
    output: Any = None
    status: str = "RUNNING"
    sleeps: list[float] = field(default_factory=list)
    name: str = field(default_factory=lambda: uuid.uuid4().hex)
    start_time: str = field(default_factory=lambda: _iso_now())

    def start(self, data: Any) -> "Execution":
        self._run(self.definition, self.definition["StartAt"], data, top=True)
        return self

    def resume(self, token: str, output: Any) -> "Execution":
        name, data, machine = self.paused.pop(token)
        state = machine["States"][name]
        nxt, data = self._after_task(state, data, output)
        if nxt == END:
            self._finish(data, True, "SUCCEEDED")
        else:
            self._run(machine, nxt, data, top=True)
        return self

    def timeout(self, token: str) -> "Execution":
        name, data, machine = self.paused.pop(token)
        state = machine["States"][name]
        caught = self._catch(state, data, StatesError("States.Timeout", "the analyst didn't act in time"))
        if caught is None:
            self.status = "FAILED"
            return self
        self._run(machine, caught[0], caught[1], top=True)
        return self

    # internals ------------------------------------------------------------------------------------------------
    def _run(self, machine: dict[str, Any], name: str, data: Any, top: bool) -> Any:
        while True:
            state = machine["States"][name]
            self.history.append({"state": name, "type": state["Type"]})
            kind = state["Type"]
            try:
                if kind == "Pass":
                    result = (
                        render(state["Parameters"], data, {}) if "Parameters" in state else state.get("Result", data)
                    )
                    data = set_path(data, state.get("ResultPath", "$"), result)
                elif kind == "Choice":
                    name = next((c["Next"] for c in state["Choices"] if _matches(c, data)), state.get("Default"))
                    if name is None:
                        raise StatesError("States.NoChoiceMatched", "")
                    continue
                elif kind == "Succeed":
                    return self._finish(data, top, "SUCCEEDED")
                elif kind == "Fail":
                    self.status = "FAILED"
                    self.output = {"Error": state.get("Error"), "Cause": state.get("Cause")}
                    return None
                elif kind == "Parallel":
                    inp = render(state["Parameters"], data, {}) if "Parameters" in state else data
                    results = [self._run(b, b["StartAt"], copy.deepcopy(inp), top=False) for b in state["Branches"]]
                    data = set_path(data, state.get("ResultPath", "$"), results)
                elif kind == "Task":
                    try:
                        output = self._task(machine, name, state, data)
                    except Paused:
                        if not top:
                            raise StatesError("States.Runtime", "can't wait inside a branch locally") from None
                        return None
                    name, data = self._after_task(state, data, output)
                    if name == END:
                        return self._finish(data, top, "SUCCEEDED")
                    continue
                else:
                    raise StatesError("States.Runtime", f"unsupported state type {kind}")
            except StatesError as e:
                caught = self._catch(state, data, e)
                if caught is None:
                    if top:
                        self.status = "FAILED"
                        self.output = {"Error": e.error, "Cause": e.cause}
                        return None
                    raise
                name, data = caught
                continue
            if state.get("End"):
                return self._finish(data, top, "SUCCEEDED")
            name = state["Next"]

    def _finish(self, data: Any, top: bool, status: str) -> Any:
        if top:
            self.status, self.output = status, data
        return data

    def _task(self, machine: dict[str, Any], name: str, state: dict[str, Any], data: Any) -> Any:
        resource = state["Resource"]
        context = {
            "Task": {"Token": f"token-{uuid.uuid4().hex[:12]}"},
            "Execution": {"Name": self.name, "StartTime": self.start_time},
        }
        payload = render(state["Parameters"], data, context) if "Parameters" in state else data
        if resource.startswith("arn:aws:states:::lambda:invoke"):
            fn_name, payload = payload["FunctionName"].split(":")[-1], payload["Payload"]
        else:
            fn_name = resource.split(":")[-1]
        retries = state.get("Retry", [])
        attempts: dict[int, int] = {}
        while True:
            try:
                out = self.resources[fn_name](json.loads(json.dumps(payload)))
                break
            except StatesError as e:
                err = e
            except Exception as e:  # a Lambda error surfaces as its exception name
                err = StatesError(type(e).__name__, str(e))
            # Only the first retrier whose ErrorEquals matches applies. Once it runs out, the error goes to Catch,
            # never on to a later retrier.
            matching = [(i, r) for i, r in enumerate(retries) if _error_matches(r["ErrorEquals"], err.error)]
            i, rule = matching[0] if matching else (-1, {})
            if i < 0 or attempts.get(i, 0) >= rule.get("MaxAttempts", 3):
                raise err
            attempts[i] = attempts.get(i, 0) + 1
            self.sleeps.append(rule.get("IntervalSeconds", 1) * rule.get("BackoffRate", 2.0) ** (attempts[i] - 1))
        if resource.endswith(WAIT_SUFFIX):
            token = context["Task"]["Token"]
            self.paused[token] = (name, data, machine)
            self.status = "WAITING"
            raise Paused(token)
        return out

    def _after_task(self, state: dict[str, Any], data: Any, output: Any) -> tuple[str, Any]:
        if self.status == "WAITING":
            self.status = "RUNNING"
        data = set_path(data, state.get("ResultPath", "$"), output)
        return (END if state.get("End") else state["Next"]), data

    def _catch(self, state: dict[str, Any], data: Any, e: StatesError) -> tuple[str, Any] | None:
        for rule in state.get("Catch", []):
            if _error_matches(rule["ErrorEquals"], e.error):
                return rule["Next"], set_path(data, rule.get("ResultPath", "$"), {"Error": e.error, "Cause": e.cause})
        return None
