// Pure helpers, unit tested in logic.test.ts.

import type { CasePackage, Decision, Draft, Finding, Sentence } from "./types";

export const SECTION_TITLES: Record<string, string> = {
  summary: "Summary",
  subjects: "Subjects",
  grounds_for_suspicion: "Grounds for suspicion",
  transactions: "Transactions",
  other_information: "Other information",
};

export function findingIndex(pkg: CasePackage): Map<string, Finding> {
  const m = new Map<string, Finding>();
  for (const f of pkg.findings) for (const x of f.findings) m.set(x.id, x);
  return m;
}

export function draftSections(draft: Draft): [string, Sentence[]][] {
  if (draft.closure_rationale) return [["Closure rationale", draft.closure_rationale]];
  return Object.entries(draft.narrative ?? {}).map(([k, v]) => [SECTION_TITLES[k] ?? k, v]);
}

/** Which decisions the analyst can take. Approve needs a drafted SMR; the rest are always open. */
export function allowedDecisions(pkg: CasePackage | null): Decision[] {
  const canApprove = pkg?.draft?.recommendation.outcome === "lodge" && pkg.draft_hash !== null;
  return canApprove ? ["approve", "close", "escalate", "reject"] : ["close", "escalate", "reject"];
}

/** The approval carries the hash of the draft the analyst read, so it can't be reused for another report. */
export function decisionBody(decision: Decision, reason: string, pkg: CasePackage | null) {
  return { decision, reason: reason.trim(), draft_hash: decision === "approve" ? pkg?.draft_hash ?? null : null };
}

export function daysLeft(deadlineIso: string, now: Date = new Date()): number {
  return Math.floor((new Date(deadlineIso).getTime() - now.getTime()) / 86_400_000);
}

export function formatValue(v: string | number | boolean): string {
  if (typeof v === "number") return v.toLocaleString("en-AU", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return String(v);
}
