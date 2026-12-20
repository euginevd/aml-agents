// Shapes from stubs/case-system/openapi.yaml and schemas/case-package.v1.json.

export type Outcome = "lodge" | "close" | "escalate";
export type Decision = "approve" | "close" | "escalate" | "reject";

export interface AlertListItem {
  alert_id: string;
  alert_type: string;
  status: string;
  assigned_analyst_id: string | null;
  package_status: string | null;
  raised_at: string;
  deadline_at: string;
  terrorism_financing?: boolean;
}

export interface Note {
  note_id: string;
  author: string;
  text: string;
  created_at: string;
}

export interface Alert extends AlertListItem {
  rule_id: string;
  rule_description: string;
  customer_id: string;
  account_ids: string[];
  transaction_ids: string[];
  notes: Note[];
}

export interface Source {
  system: string;
  record_id: string;
  field: string;
  value: string | number | boolean;
}

export interface Finding {
  id: string;
  agent: string;
  check?: string;
  claim: string;
  source: Source;
  confidence: number;
}

export interface Findings {
  agent: string;
  round: number;
  status: "complete" | "incomplete" | "failed";
  findings: Finding[];
  checks_not_done: { check: string; reason: string }[];
  open_questions: string[];
}

export interface Sentence {
  text: string;
  factual: boolean;
  finding_ids: string[];
}

export interface Draft {
  attempt: number;
  recommendation: { outcome: Outcome; reasons: Sentence[] };
  narrative?: Record<string, Sentence[]>;
  closure_rationale?: Sentence[];
}

export interface Verdict {
  result: "pass" | "fail";
  checks: { check: string; passed: boolean; by?: string; sentence?: string; reason: string }[];
}

export interface CasePackage {
  alert_id: string;
  trace_id: string;
  status: "ready" | "checker_failed" | "incomplete" | "manual";
  banners: string[];
  plan: { typology: string; confidence: number; rationale: string } | null;
  findings: Findings[];
  draft: Draft | null;
  verdict: Verdict | null;
  draft_hash: string | null;
  versions: { agent: string; agent_version: string; prompt_version: string; model_id: string }[];
}
