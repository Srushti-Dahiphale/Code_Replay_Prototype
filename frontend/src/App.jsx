import React, { useState } from "react";
import { Routes, Route, Link } from "react-router-dom";
import Intake from "./pages/Intake.jsx";
import Result from "./pages/Result.jsx";
import Rescue from "./pages/Rescue.jsx";
import Handoff from "./pages/Handoff.jsx";
import ReviewerQueue from "./pages/ReviewerQueue.jsx";
import ReviewerCase from "./pages/ReviewerCase.jsx";
import Audit from "./pages/Audit.jsx";
import Emergency from "./pages/Emergency.jsx";
import Recent from "./pages/Recent.jsx";
import { getActorId, setActorId } from "./api.js";

export default function App() {
  const [actor, setActor] = useState(getActorId());
  function onActorChange(e) {
    setActor(e.target.value);
    setActorId(e.target.value);
  }
  return (
    <div className="app">
      <h2>ScamSaathi (MVP) <span className="badge">Synthetic demo data</span></h2>
      <div className="card">
        <label>Actor ID (demo)</label>
        <input value={actor} onChange={onActorChange} placeholder="user-1 | helper-1 | reviewer-1" />
        <div className="muted">Sent as X-Actor-Id. Roles: user-1/helper-1=user, reviewer-1=reviewer.</div>
      </div>
      <nav className="nav">
        <Link to="/">Intake</Link>
        <Link to="/recent">Recent checks</Link>
        <Link to="/review">Reviewer queue</Link>
        <Link to="/emergency">Emergency checklist</Link>
      </nav>
      <Routes>
        <Route path="/" element={<Intake />} />
        <Route path="/result/:caseId" element={<Result />} />
        <Route path="/rescue/:caseId" element={<Rescue />} />
        <Route path="/handoff/:caseId" element={<Handoff />} />
        <Route path="/review" element={<ReviewerQueue />} />
        <Route path="/review/:caseId" element={<ReviewerCase />} />
        <Route path="/audit/:caseId" element={<Audit />} />
        <Route path="/emergency" element={<Emergency />} />
        <Route path="/recent" element={<Recent />} />
      </Routes>
    </div>
  );
}