import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";

const OFFICIAL_LINKS = [
  { label: "National Cybercrime Reporting (portal info)", url: "https://cybercrime.gov.in" },
  { label: "Dial 1930 (India) - refer to official guidance", url: "https://cybercrime.gov.in" },
];

export default function Handoff() {
  const { caseId } = useParams();
  const [c, setC] = useState(null);
  const [summary, setSummary] = useState("");
  const [exportConsent, setExportConsent] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api(`/api/v1/cases/${caseId}`);
        setC(data);
        setSummary(
          `ScamSaathi Prepared Summary (NOT SUBMITTED)\nCase: ${data.case_id}\nVerdict: ${data.last_verdict}\nRisk: ${data.risk_level}\nIncident: ${data.incident_type || "—"}\nAmount: ${data.amount || "—"}\nTxnRef: ${data.transaction_reference || "—"}\nOccurred: ${data.occurred_at || "—"}\nExcerpt (redacted): ${data.redacted_excerpt || "—"}`
        );
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, [caseId]);

  async function prepare() {
    setErr(""); setMsg("");
    try {
      if (!exportConsent) throw new Error("HANDOFF_EXPORT consent is required.");
      const actor = localStorage.getItem("scamsaathi_actor") || "user-1";
      await api("/api/v1/consent", {
        method: "POST",
        body: JSON.stringify({
          user_id: actor,
          case_id: caseId,
          purposes: ["HANDOFF_EXPORT"],
          granted: true,
        }),
      });
      const res = await api(`/api/v1/cases/${caseId}/handoff`, {
        method: "POST",
        body: JSON.stringify({ actor_id: actor, summary }),
      });
      setMsg(`${res.banner}. Status: ${res.status}`);
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  function copyText() {
    navigator.clipboard.writeText(summary).catch(() => setErr("Copy failed"));
  }

  function downloadTxt() {
    const blob = new Blob([summary], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `scamsaathi-handoff-${caseId}.txt`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  return (
    <div className="card">
      <h3>Prepared handoff</h3>
      <div className="banner"><b>PREPARED — NOT SUBMITTED</b>. ScamSaathi never submits on your behalf.</div>
      {err && <div className="error">{err}</div>}
      {c && <div className="muted">Case: {c.case_id} | Status: {c.status}</div>}
      <label>Editable summary</label>
      <textarea rows={10} value={summary} onChange={(e) => setSummary(e.target.value)} />
      <label><input type="checkbox" checked={exportConsent} onChange={(e) => setExportConsent(e.target.checked)} /> I consent to exporting this summary for handoff</label>
      <div className="row" style={{ marginTop: 8 }}>
        <button onClick={copyText}>Copy</button>
        <button onClick={downloadTxt}>Download</button>
        <button onClick={prepare}>Mark as prepared (server)</button>
      </div>
      {msg && <div className="banner" style={{ marginTop: 8 }}>{msg}</div>}
      <h4>Verified official links (allowlist)</h4>
      <ul>{OFFICIAL_LINKS.map((l) => <li key={l.url}><a href={l.url} target="_blank" rel="noreferrer">{l.label}</a></li>)}</ul>
    </div>
  );
}