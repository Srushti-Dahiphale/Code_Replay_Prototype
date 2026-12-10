import React from "react";

export default function Emergency() {
  return (
    <div className="card">
      <h3>Emergency checklist (cached)</h3>
      <div className="muted">Static guidance. Cached by service worker for offline use.</div>
      <ol>
        <li>Stop responding to the suspect. Do not share OTP, PIN, CVV, or passwords.</li>
        <li>If money may be lost, contact your bank/app official support channel immediately.</li>
        <li>Do not install APKs or grant remote access (AnyDesk/TeamViewer/etc.).</li>
        <li>Preserve screenshots/messages. Note time, amount, UPI/txn reference.</li>
        <li>Use ScamSaathi to document and prepare a handoff summary (you submit externally).</li>
      </ol>
      <div className="banner">This app prepares information only. It does not submit complaints or recover funds.</div>
    </div>
  );
}
