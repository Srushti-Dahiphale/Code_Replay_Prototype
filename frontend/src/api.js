export function getActorId() {
  return localStorage.getItem("scamsaathi_actor") || "user-1";
}
export function setActorId(v) {
  localStorage.setItem("scamsaathi_actor", v);
}
export async function api(path, opts = {}) {
  const headers = opts.headers || {};
  headers["X-Actor-Id"] = getActorId();
  if (!(opts.body instanceof FormData) && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
  const res = await fetch(path, { ...opts, headers });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || `HTTP ${res.status}`);
  }
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return res.json();
  return res.text();
}
