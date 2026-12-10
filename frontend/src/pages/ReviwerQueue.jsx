import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api.js";

export default function ReviewerQueue() {
  const [rows, setRows] = useState([]);
  const [err, setErr] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const data = await api("/api/v1/review/queue");
        setRows(data || []);
      } catch (e) {
        setErr(String(e.message || e));
      }
    })();
  }, []);

  return (
    <div className="card">
      <h3>Reviewer queue (redacted)</h3>
      {err && <div className="error">{err}. (Queue may be unavailable or role not reviewer.)</div>}
      {rows.length === 0 && !err && <div className="empty">No items in queue.</div>}
      {rows.length > 0 && (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead><tr><th align="left">Case</th><th align="left">Status</th><th align="left">Risk</th><th></th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.case_id} style={{ borderTop: "1px solid #ddd" }}>
                <td>{r.case_id}</td>
                <td>{r.status}</td>
                <td>{r.risk_level || "—"}</td>
                <td><Link to={`/review/${r.case_id}`}>Open</Link></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
