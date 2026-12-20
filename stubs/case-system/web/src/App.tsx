import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import { allowedDecisions, daysLeft, draftSections, findingIndex, formatValue } from "./logic";
import type { Alert, AlertListItem, CasePackage, Decision } from "./types";

const ANALYSTS = Array.from({ length: 10 }, (_, i) => `ANL-${String(i + 1).padStart(4, "0")}`);
const TYPE_NAMES: Record<string, string> = {
  structuring: "Structuring",
  money_mule: "Money mule",
  rapid_pass_through: "Rapid pass-through",
  high_risk_overseas_transfer: "High-risk overseas transfer",
};

export default function App() {
  const [analyst, setAnalyst] = useState(ANALYSTS[2]);
  const [selected, setSelected] = useState<string | null>(null);
  return (
    <div className="shell">
      <header>
        <strong>Case system</strong> <span className="muted">stub · synthetic data only</span>
        <label className="who">
          Signed in as{" "}
          <select value={analyst} onChange={(e) => { setAnalyst(e.target.value); setSelected(null); }}>
            {ANALYSTS.map((a) => <option key={a}>{a}</option>)}
          </select>
        </label>
      </header>
      <main>
        <AlertList analyst={analyst} selected={selected} onSelect={setSelected} />
        {selected ? <AlertView key={selected} analyst={analyst} alertId={selected} /> : <p className="empty">Pick an alert.</p>}
      </main>
    </div>
  );
}

function AlertList({ analyst, selected, onSelect }: { analyst: string; selected: string | null; onSelect: (id: string) => void }) {
  const [alerts, setAlerts] = useState<AlertListItem[]>([]);
  const [mineOnly, setMineOnly] = useState(true);
  const [error, setError] = useState("");
  const load = useCallback(() => api.list(analyst).then(setAlerts).catch((e: Error) => setError(e.message)), [analyst]);
  useEffect(() => { load(); }, [load]);
  const shown = alerts.filter((a) => (mineOnly ? a.assigned_analyst_id === analyst : a.status === "new")).slice(0, 200);
  return (
    <nav>
      <div className="tabs">
        <button className={mineOnly ? "on" : ""} onClick={() => setMineOnly(true)}>My alerts</button>
        <button className={!mineOnly ? "on" : ""} onClick={() => setMineOnly(false)}>Unassigned</button>
      </div>
      {error && <p className="error">{error}</p>}
      <ul>
        {shown.map((a) => (
          <li key={a.alert_id} className={a.alert_id === selected ? "sel" : ""}>
            <button onClick={() => onSelect(a.alert_id)}>
              <span>{a.alert_id}</span> <span className="muted">{TYPE_NAMES[a.alert_type]}</span>
              <span className={`pill ${a.status}`}>{a.status.replace("_", " ")}</span>
            </button>
            {!mineOnly && <button className="small" onClick={() => api.assign(analyst, a.alert_id).then(load)}>Assign to me</button>}
          </li>
        ))}
        {shown.length === 0 && <li className="muted">Nothing here.</li>}
      </ul>
    </nav>
  );
}

function AlertView({ analyst, alertId }: { analyst: string; alertId: string }) {
  const [alert, setAlert] = useState<Alert | null>(null);
  const [pkg, setPkg] = useState<CasePackage | null>(null);
  const [note, setNote] = useState("");
  const [hover, setHover] = useState<string[]>([]);
  const load = useCallback(() => {
    api.alert(analyst, alertId).then(setAlert).catch((e: Error) => setNote(e.message));
    api.pkg(analyst, alertId).then(setPkg).catch((e: Error) => setNote(e.message));
  }, [analyst, alertId]);
  useEffect(() => { load(); }, [load]);
  const index = useMemo(() => (pkg ? findingIndex(pkg) : new Map()), [pkg]);
  if (!alert) return <section><p className="muted">{note || "Loading…"}</p></section>;
  return (
    <section>
      <h1>{alert.alert_id} · {TYPE_NAMES[alert.alert_type]}</h1>
      <p>{alert.rule_description}</p>
      <p className="muted">Customer {alert.customer_id} · raised {alert.raised_at.slice(0, 10)} · SMR deadline {alert.deadline_at.slice(0, 10)} ({daysLeft(alert.deadline_at)} days){alert.terrorism_financing ? " · terrorism financing, 24-hour deadline" : ""} · status {alert.status}</p>
      {note && <p className="muted">{note}</p>}
      {pkg && (
        <>
          {pkg.banners.map((b) => <div className="banner" key={b}>{b}</div>)}
          {pkg.plan && <p><b>Evidence plan:</b> {pkg.plan.typology.replaceAll("_", " ")} ({Math.round(pkg.plan.confidence * 100)}%). {pkg.plan.rationale}</p>}
          {pkg.draft && (
            <div className="panel">
              <h2>Draft · agents recommend <em>{pkg.draft.recommendation.outcome}</em></h2>
              {pkg.draft.recommendation.reasons.map((s, i) => <p key={i} onMouseEnter={() => setHover(s.finding_ids)}>{s.text}</p>)}
              {draftSections(pkg.draft).map(([title, sentences]) => (
                <div key={title}>
                  <h3>{title}</h3>
                  {sentences.map((s, i) => (
                    <span key={i} className={s.factual ? "fact" : ""} onMouseEnter={() => setHover(s.finding_ids)}>{s.text} </span>
                  ))}
                </div>
              ))}
            </div>
          )}
          {pkg.verdict && (
            <div className={`panel verdict ${pkg.verdict.result}`}>
              <h2>Checker: {pkg.verdict.result}</h2>
              <ul>{pkg.verdict.checks.filter((c) => !c.passed).map((c, i) => <li key={i}>{c.check}: {c.reason}{c.sentence ? ` (“${c.sentence}”)` : ""}</li>)}</ul>
            </div>
          )}
          <div className="panel">
            <h2>Evidence</h2>
            <table>
              <thead><tr><th>Finding</th><th>Claim</th><th>Source</th></tr></thead>
              <tbody>
                {[...index.values()].map((f) => (
                  <tr key={f.id} className={hover.includes(f.id) ? "hl" : ""}>
                    <td>{f.id}</td><td>{f.claim}</td>
                    <td className="muted">{f.source.system} {f.source.record_id} {f.source.field} = {formatValue(f.source.value)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="muted small">Trace {pkg.trace_id} · {pkg.versions.map((v) => `${v.agent} ${v.agent_version}/p${v.prompt_version}`).join(", ")}</p>
        </>
      )}
      <DecisionForm analyst={analyst} alert={alert} pkg={pkg} onDone={load} />
      <h2>Notes</h2>
      {alert.notes.map((n) => <blockquote key={n.note_id}><span className="muted">{n.author}:</span> {n.text}</blockquote>)}
    </section>
  );
}

function DecisionForm({ analyst, alert, pkg, onDone }: { analyst: string; alert: Alert; pkg: CasePackage | null; onDone: () => void }) {
  const [reason, setReason] = useState("");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);
  if (!["awaiting_analyst", "manual", "assigned"].includes(alert.status)) return <p><b>Decided:</b> {alert.status}</p>;
  const decide = (d: Decision) => {
    setBusy(true);
    api.decide(analyst, alert.alert_id, d, reason, pkg)
      .then((r) => { setMsg(r.smr_reference ? `SMR ${r.smr_reference} ready to upload to AUSTRAC Online.` : `Recorded: ${r.status}`); onDone(); })
      .catch((e: Error) => setMsg(e.message))
      .finally(() => setBusy(false));
  };
  return (
    <div className="panel decide">
      <h2>Your decision</h2>
      <textarea placeholder="Reason (required)" value={reason} onChange={(e) => setReason(e.target.value)} />
      <div>
        {allowedDecisions(pkg).map((d) => (
          <button key={d} disabled={busy || !reason.trim()} onClick={() => decide(d)}>{d === "reject" ? "Reject draft" : d[0].toUpperCase() + d.slice(1)}</button>
        ))}
      </div>
      {msg && <p>{msg}</p>}
    </div>
  );
}
