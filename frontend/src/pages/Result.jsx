import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { api } from "../api.js";

export default function Result() {
  const { caseId } = useParams();
  const [data, setData] = useState(null);
  const [triage, setTriage] = useState(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const c = await api(`/api/v1/cases/${caseId}`);
        setData(c);
        setTriage(c.triage);
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, [caseId]);

  const verdict = data?.last_verdict || "UNCLEAR";
  return (
    <div className="card">
      <h3>Result</h3>
      {err && <div className="error">{err}</div>}
      {!data && !err && <div className="empty">Loading…</div>}
      {data && (
        <>
          <div className="banner">
            Verdict: <b>{verdict}</b> (never SAFE). Risk: {data.risk_level || "—"}
          </div>
          <div style={{ marginTop: 8 }}>
            <span className="badge">mode: {triage?.mode || "—"}</span>
            <span className="badge">confidence: {triage?.confidence_band || "—"}</span>
            <span className="badge">rules: {triage?.rules_version || "rules-2025.1"}</span>
            <span className="badge">model: {triage?.model_version || "—"}</span>
          </div>
          <div style={{ marginTop: 8 }}>
            <b>Reason codes:</b> {(triage?.reason_codes || []).map((r) => <span key={r} className="badge">{r}</span>)}
            {(!triage?.reason_codes || triage.reason_codes.length === 0) && <span className="muted"> None shown</span>}
          </div>
          <p><b>Recommended action:</b> {triage?.recommended_action || "Follow cautious verification steps."}</p>
          <div className="card">
            <b>What this does not mean</b>
            <div className="muted">This is not a guarantee. It is not legal advice. ScamSaathi does not submit reports for you.</div>
          </div>
          <div><b>Redacted excerpt:</b> <span className="muted">{data.redacted_excerpt || "(none)"}</span></div>
          <div style={{ marginTop: 12 }} className="row">
            <Link to={`/rescue/${caseId}`}>Start rescue</Link>
            <Link to={`/handoff/${caseId}`}>Prepare report</Link>
            <Link to={`/audit/${caseId}`}>View audit</Link>
          </div>
          <div className="muted" style={{ marginTop: 8 }}>Tip: run a triage from Intake with “Simulate model failure” to see LIMITED ANALYSIS.</div>
        </>
      )}
    </div>
  );
}