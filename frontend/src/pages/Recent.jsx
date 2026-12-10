import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";
import { listDrafts } from "../db.js";

export default function Recent() {
  const [cases, setCases] = useState([]);
  const [drafts, setDrafts] = useState([]);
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
      } catch (_) {}
    })();
  }, []);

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