import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";

export default function ReviewerCase() {
  const { caseId } = useParams();
  const [c, setC] = useState(null);
  const [decision, setDecision] = useState("NEEDS_MORE_INFO");
  const [note, setNote] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api(`/api/v1/cases/${caseId}`);
        setC(data);
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, [caseId]);

  async function submit() {
    setErr(""); setMsg("");
    try {
      await api(`/api/v1/review/${caseId}`, {
        method: "POST",
        body: JSON.stringify({ reviewer_id: localStorage.getItem("scamsaathi_actor") || "reviewer-1", decision, note }),
      });
      setMsg("Review submitted.");
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  return (
    <div className="card">
      <h3>Reviewer case (redacted)</h3>
      {err && <div className="error">{err}</div>}
      {!c && !err && <div className="empty">Loading…</div>}
      {c && (
        <>
          <div><b>Case:</b> {c.case_id}</div>
          <div><b>Status:</b> {c.status}</div>
          <div><b>Verdict:</b> {c.last_verdict || "—"}</div>
          <div><b>Redacted excerpt:</b> {c.redacted_excerpt || "—"}</div>
          <div className="muted">User-correctable facts (view): amount={c.amount || "—"}, txn={c.transaction_reference || "—"}, occurred={c.occurred_at || "—"}</div>
          <label>Decision</label>
          <select value={decision} onChange={(e) => setDecision(e.target.value)}>
            <option value="CONFIRM_SCAM">CONFIRM_SCAM</option>
            <option value="CONFIRM_NO_PATTERN">CONFIRM_NO_PATTERN</option>
            <option value="NEEDS_MORE_INFO">NEEDS_MORE_INFO</option>
            <option value="ESCALATE">ESCALATE</option>
          </select>
          <label>Note</label>
          <textarea rows={3} value={note} onChange={(e) => setNote(e.target.value)} />
          <button onClick={submit} style={{ marginTop: 8 }}>Submit review</button>
          {msg && <div className="banner">{msg}</div>}
        </>
      )}
    </div>
  );
}
