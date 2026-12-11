import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api.js";
import { saveDraft } from "../db.js";

export default function Intake() {
  const nav = useNavigate();
  const [tab, setTab] = useState("text");
  const [text, setText] = useState("");
  const [simulate, setSimulate] = useState(false);
  const [consents, setConsents] = useState({
    TEXT_ANALYSIS: false,
    SCREENSHOT_ANALYSIS: false,
    VOICE_ANALYSIS: false,
    EVIDENCE_STORAGE: false,
    HANDOFF_EXPORT: false,
  });
  const [incidentReported, setIncidentReported] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  function setConsent(k, v) {
    setConsents((c) => ({ ...c, [k]: v }));
  }

  async function submit() {
    setErr(""); setMsg("");
    if (!navigator.onLine) {
      try {
        const draft = { id: crypto.randomUUID(), tab, text, simulate, consents, incidentReported, ts: new Date().toISOString() };
        await saveDraft(draft);
        setMsg("Offline: draft saved locally (IndexedDB). No live verdict. Reconnect to sync/triage.");
      } catch (e) {
        setErr(String(e.message || e));
      }
      return;
    }
    try {
      const purposes = [];
      if (tab === "text" && consents.TEXT_ANALYSIS) purposes.push("TEXT_ANALYSIS");
      if (tab === "screenshot" && consents.SCREENSHOT_ANALYSIS) purposes.push("SCREENSHOT_ANALYSIS");
      if (tab === "voice" && consents.VOICE_ANALYSIS) purposes.push("VOICE_ANALYSIS");
      if (consents.EVIDENCE_STORAGE) purposes.push("EVIDENCE_STORAGE");
      if (consents.HANDOFF_EXPORT) purposes.push("HANDOFF_EXPORT");
      if (purposes.length === 0) throw new Error("Select required purpose consent(s) for the chosen tab.");

      const actor = localStorage.getItem("scamsaathi_actor") || "user-1";
      const cRes = await api("/api/v1/consent", {
        method: "POST",
        body: JSON.stringify({ user_id: actor, case_id: null, purposes, granted: true, incident_reported: incidentReported }),
      });
      if (!cRes.ok) throw new Error(cRes.message || "Consent failed");

      const tRes = await api("/api/v1/triage", {
        method: "POST",
        body: JSON.stringify({
          user_id: actor,
          case_id: null,
          input_type: tab === "screenshot" ? "screenshot" : tab === "voice" ? "voice" : "text",
          text: tab === "text" ? text : `[${tab.toUpperCase()} input provided] ${text || ""}`,
          simulate_failure: simulate,
          language: "en",
        }),
      });
      if (!tRes.case_id) throw new Error("No case created");
      nav(`/result/${tRes.case_id}`);
    } catch (e) {
      setErr(String(e.message || e));
    }
  }

  return (
    <div className="card">
      <h3>Intake / Consent</h3>
      <div className="muted">Synthetic demo data. Do not enter real secrets.</div>
      <div className="row">
        <button onClick={() => setTab("text")}>Text</button>
        <button onClick={() => setTab("screenshot")}>Screenshot (OCR note)</button>
        <button onClick={() => setTab("voice")}>Voice (note)</button>
      </div>
      <div className="muted">Current tab: <b>{tab}</b>. (Browser OCR/ASR not fully implemented; paste text if unavailable.)</div>

      {tab === "text" && (
        <>
          <label>Suspicious text</label>
          <textarea rows={6} value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste the message..." />
        </>
      )}
      {tab !== "text" && (
        <>
          <label>Describe/paste extracted text ({tab})</label>
          <textarea rows={4} value={text} onChange={(e) => setText(e.target.value)} placeholder="If OCR/ASR unavailable, paste text here..." />
        </>
      )}

      <label><input type="checkbox" checked={consents.TEXT_ANALYSIS} onChange={(e) => setConsent("TEXT_ANALYSIS", e.target.checked)} /> TEXT_ANALYSIS consent</label>
      <label><input type="checkbox" checked={consents.SCREENSHOT_ANALYSIS} onChange={(e) => setConsent("SCREENSHOT_ANALYSIS", e.target.checked)} /> SCREENSHOT_ANALYSIS consent</label>
      <label><input type="checkbox" checked={consents.VOICE_ANALYSIS} onChange={(e) => setConsent("VOICE_ANALYSIS", e.target.checked)} /> VOICE_ANALYSIS consent</label>
      <label><input type="checkbox" checked={consents.EVIDENCE_STORAGE} onChange={(e) => setConsent("EVIDENCE_STORAGE", e.target.checked)} /> EVIDENCE_STORAGE consent</label>
      <label><input type="checkbox" checked={consents.HANDOFF_EXPORT} onChange={(e) => setConsent("HANDOFF_EXPORT", e.target.checked)} /> HANDOFF_EXPORT consent</label>
      <label><input type="checkbox" checked={incidentReported} onChange={(e) => setIncidentReported(e.target.checked)} /> Money/credentials may already be compromised (incident)</label>

      <label><input type="checkbox" checked={simulate} onChange={(e) => setSimulate(e.target.checked)} /> Simulate model failure (demo degraded path)</label>

      {err && <div className="error">{err}</div>}
      {msg && <div className="banner">{msg}</div>}
      <button onClick={submit} style={{ marginTop: 12 }}>Submit</button>
    </div>
  );
}
