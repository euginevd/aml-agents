import type { Alert, AlertListItem, CasePackage, Decision } from "./types";
import { decisionBody } from "./logic";

// The analyst's ID rides on every call, as Entra ID (or Cognito in the sandbox) would.
async function call<T>(analyst: string, method: string, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`/case-system${path}`, {
    method,
    headers: { "Content-Type": "application/json", "X-On-Behalf-Of": analyst },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await res.text();
  const data = text ? JSON.parse(text) : null;
  if (!res.ok) throw new Error(data?.error ?? `HTTP ${res.status}`);
  return data as T;
}

export const api = {
  list: (analyst: string) => call<{ alerts: AlertListItem[] }>(analyst, "GET", "/alerts").then((r) => r.alerts),
  alert: (analyst: string, id: string) => call<Alert>(analyst, "GET", `/alerts/${id}`),
  pkg: (analyst: string, id: string) => call<CasePackage>(analyst, "GET", `/alerts/${id}/package`),
  assign: (analyst: string, id: string) => call(analyst, "POST", `/alerts/${id}/assign`, { analyst_id: analyst }),
  decide: (analyst: string, id: string, d: Decision, reason: string, pkg: CasePackage | null) =>
    call<{ status: string; smr_reference: string | null }>(analyst, "POST", `/alerts/${id}/decision`, decisionBody(d, reason, pkg)),
};
