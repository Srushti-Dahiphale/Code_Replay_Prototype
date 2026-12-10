import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";

export default function Audit() {
  const { caseId } = useParams();
  const [events, setEvents] = useState([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api(`/api/v1/cases/${caseId}/audit`);
        setEvents(data || []);
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, [caseId]);

  return (
    <div className="card">
      <h3>Audit trail (append-only)</h3>
      {err && <div className="error">{err}</div>}
      {events.length === 0 && !err && <div className="empty">No audit events.</div>}
      {events.map((e) => (
        <div key={e.id} className="card" style={{ padding: 8 }}>
          <div><b>{e.event_type}</b> — {e.created_at || "—"}</div>
          <div className="muted">actor: {e.actor_id}</div>
          <div className="muted">meta: {JSON.stringify(e.metadata || {})}</div>
        </div>
      ))}
    </div>
  );
}