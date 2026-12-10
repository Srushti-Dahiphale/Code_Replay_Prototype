import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";

export default function Rescue() {
  const { caseId } = useParams();
  const [c, setC] = useState(null);
  const [step, setStep] = useState(1);
  const [form, setForm] = useState({ incident_type: "", amount: "", transaction_reference: "", occurred_at: "", channel: "" });
  const [confirmed, setConfirmed] = useState(false);
  const [evMsg, setEvMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api(`/api/v1/cases/${caseId}`);
        setC(data);
        setForm((f) => ({
          ...f,
          incident_type: data.incident_type || "",
          amount: data.amount || "",
          transaction_reference: data.transaction_reference || "",
          occurred_at: data.occurred_at || "",
        }));
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, [caseId]);

  async function saveFields() {
    setErr("");
    try {
      await api(`/api/v1/cases/${caseId}`, { method: "PATCH", body: JSON.stringify({ incident_type: form.incident_type }) });
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  async function doConfirm() {
    setErr("");
    try {
      await api(`/api/v1/cases/${caseId}/confirm`, {
        method: "POST",
        body: JSON.stringify({
          actor_id: localStorage.getItem("scamsaathi_actor") || "user-1",
          confirmed,
          amount: form.amount,
          transaction_reference: form.transaction_reference,
          occurred_at: form.occurred_at,
        }),
      });
      const data = await api(`/api/v1/cases/${caseId}`);
      setC(data);
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  async function uploadEvidence(e) {
    setErr(""); setEvMsg("");
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      const fd = new FormData();
      fd.append("file", file);
      fd.append("captured_at", new Date().toISOString());
      const res = await api(`/api/v1/cases/${caseId}/evidence`, { method: "POST", body: fd });
      setEvMsg(`Uploaded. sha256=${res.sha256} captured_at=${res.captured_at}`);
    } catch (e2) {
      setErr(String(e2.message || e2));
    }
  }

  return (
    <div className="card">
      <h3>Golden-hour rescue (stepper)</h3>
      {err && <div className="error">{err}</div>}
      <div className="muted">Steps: 1 Detect 2 Stabilise 3 Capture facts 4 Preserve evidence 5 Confirm 6 Prepare handoff</div>
      <div className="row" style={{ marginTop: 8 }}>
        {[1,2,3,4,5,6].map((s) => <button key={s} onClick={() => setStep(s)}>Step {s}</button>)}
      </div>
      <p>Current step: <b>{step}</b></p>

      {step === 3 && (
        <>
          <label>incident_type</label>
          <input value={form.incident_type} onChange={(e) => setForm({ ...form, incident_type: e.target.value })} onBlur={saveFields} />
          <label>amount</label>
          <input value={form.amount} onChange={(e) => setForm({ ...form, amount: e.target.value })} />
          <label>transaction_reference</label>
          <input value={form.transaction_reference} onChange={(e) => setForm({ ...form, transaction_reference: e.target.value })} />
          <label>occurred_at</label>
          <input value={form.occurred_at} onChange={(e) => setForm({ ...form, occurred_at: e.target.value })} placeholder="2026-12-10T12:00:00Z" />
          <label>channel</label>
          <input value={form.channel} onChange={(e) => setForm({ ...form, channel: e.target.value })} placeholder="UPI / Call / SMS" />
        </>
      )}

      {step === 4 && (
        <>
          <label>Upload evidence (stores SHA-256 + captured_at)</label>
          <input type="file" onChange={uploadEvidence} />
          {evMsg && <div className="banner">{evMsg}</div>}
          <div className="muted">Hash proves byte integrity, not source/authenticity.</div>
        </>
      )}

      {step === 5 && (
        <>
          <div className="card">
            <b>Read-back (critical fields)</b>
            <div>incident_type: {form.incident_type || "—"}</div>
            <div>amount: {form.amount || "—"}</div>
            <div>transaction_reference: {form.transaction_reference || "—"}</div>
            <div>occurred_at: {form.occurred_at || "—"}</div>
          </div>
          <label><input type="checkbox" checked={confirmed} onChange={(e) => setConfirmed(e.target.checked)} /> I (affected user) confirm these details are correct</label>
          <button onClick={doConfirm}>Confirm</button>
          {c?.confirmed_at && <div className="banner">Confirmed at: {c.confirmed_at}</div>}
        </>
      )}

      {step === 6 && <div className="muted">Go to <b>Prepare report</b> from Result page (handoff) after confirmation.</div>}
      {c && <div className="muted" style={{ marginTop: 8 }}>Case status: {c.status}</div>}
    </div>
  );
}