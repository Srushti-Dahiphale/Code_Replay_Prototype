import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, getActorId } from "../api.js";
import { deleteDraft, listDrafts } from "../db.js";

export default function Recent() {
  const [cases, setCases] = useState([]);
  const [drafts, setDrafts] = useState([]);
  const [syncing, setSyncing] = useState(false);
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api("/api/v1/cases");
        setCases(data || []);
      } catch (e) {
        setErr(String(e.message || e));
      }
      try {
        const d = await listDrafts();
        setDrafts(d || []);
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, []);

  async function syncQueuedDrafts() {
    setErr("");
    setMsg("");
    if (!navigator.onLine) {
      setErr("Reconnect before syncing drafts.");
      return;
    }

    setSyncing(true);
    const queuedCount = drafts.length;
    try {
      const actor = getActorId();
      for (const draft of drafts) {
        const inputPurpose = {
          text: "TEXT_ANALYSIS",
          screenshot: "SCREENSHOT_ANALYSIS",
          voice: "VOICE_ANALYSIS",
        }[draft.tab];
        if (!inputPurpose || !draft.consents?.[inputPurpose]) {
          throw new Error(`Draft ${draft.id} is missing the required analysis consent.`);
        }

        const purposes = [inputPurpose];
        if (draft.consents.EVIDENCE_STORAGE) purposes.push("EVIDENCE_STORAGE");
        if (draft.consents.HANDOFF_EXPORT) purposes.push("HANDOFF_EXPORT");
        await api("/api/v1/consent", {
          method: "POST",
          body: JSON.stringify({
            user_id: actor,
            purposes,
            granted: true,
            incident_reported: draft.incidentReported,
          }),
        });

        const response = await api("/api/v1/sync", {
          method: "POST",
          body: JSON.stringify({
            actor_id: actor,
            events: [{
              idempotency_key: draft.id,
              event_type: "create_case_with_triage",
              payload: { input_type: draft.tab, text: draft.text, language: "en" },
            }],
          }),
        });
        const result = response.results?.[0];
        if (!result || !["accepted", "duplicate_ignored"].includes(result.status)) {
          throw new Error(`Draft ${draft.id} was not accepted for sync.`);
        }

        await deleteDraft(draft.id);
        setDrafts((current) => current.filter((item) => item.id !== draft.id));
      }
      setCases((await api("/api/v1/cases")) || []);
      setMsg(`Synced ${queuedCount} queued draft${queuedCount === 1 ? "" : "s"}.`);
    } catch (e) {
      setErr(String(e.message || e));
    } finally {
      setSyncing(false);
    }
  }

  return (
    <div className="card">
      <h3>Recent checks</h3>
      {err && <div className="error">{err}</div>}
      <h4>My cases</h4>
      {cases.length === 0 && <div className="empty">No cases yet.</div>}
      {cases.map((c) => (
        <div key={c.case_id} className="card" style={{ padding: 8 }}>
          <div><b>{c.case_id}</b> — {c.status} — {c.last_verdict || "—"}</div>
          <Link to={`/result/${c.case_id}`}>Open</Link>
        </div>
      ))}
      <h4>Local drafts (IndexedDB)</h4>
      {drafts.length > 0 && (
        <button onClick={syncQueuedDrafts} disabled={syncing}>
          {syncing ? "Syncing drafts…" : "Sync queued drafts"}
        </button>
      )}
      {msg && <div className="banner">{msg}</div>}
      {drafts.length === 0 && <div className="empty">No local drafts.</div>}
      {drafts.map((d) => (
        <div key={d.id} className="card" style={{ padding: 8 }}>
          <div className="muted">Draft {d.id} — {d.ts}</div>
          <div className="muted">tab={d.tab}, simulate={String(d.simulate)}</div>
        </div>
      ))}
    </div>
  );
}