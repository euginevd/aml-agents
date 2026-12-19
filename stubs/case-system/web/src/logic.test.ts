import { describe, expect, it } from "vitest";
import { allowedDecisions, daysLeft, decisionBody, draftSections } from "./logic";
import type { CasePackage } from "./types";

const pkg = (outcome: "lodge" | "close"): CasePackage => ({
  alert_id: "ALT-000001",
  trace_id: "0".repeat(32),
  status: "ready",
  banners: [],
  plan: null,
  findings: [],
  verdict: null,
  versions: [],
  draft_hash: "a".repeat(64),
  draft: {
    attempt: 1,
    recommendation: { outcome, reasons: [] },
    ...(outcome === "close"
      ? { closure_rationale: [{ text: "Car sale", factual: true, finding_ids: ["F-TXN-1-01"] }] }
      : { narrative: { summary: [{ text: "Deposits", factual: true, finding_ids: ["F-TXN-1-01"] }] } }),
  },
});

describe("decisions", () => {
  it("offers approve only for a drafted SMR", () => {
    expect(allowedDecisions(pkg("lodge"))).toContain("approve");
    expect(allowedDecisions(pkg("close"))).not.toContain("approve");
    expect(allowedDecisions(null)).toEqual(["close", "escalate", "reject"]);
  });

  it("binds an approval to the draft hash and nothing else", () => {
    expect(decisionBody("approve", " ok ", pkg("lodge"))).toEqual({ decision: "approve", reason: "ok", draft_hash: "a".repeat(64) });
    expect(decisionBody("close", "fp", pkg("lodge")).draft_hash).toBeNull();
  });
});

describe("draft", () => {
  it("shows a closure rationale in place of the narrative", () => {
    expect(draftSections(pkg("close").draft!)[0][0]).toBe("Closure rationale");
    expect(draftSections(pkg("lodge").draft!)[0][0]).toBe("Summary");
  });
});

it("counts days to the deadline", () => {
  expect(daysLeft("2026-11-10T00:00:00Z", new Date("2026-11-08T00:00:00Z"))).toBe(2);
});
