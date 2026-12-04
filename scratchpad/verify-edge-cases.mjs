// Edge-case pass: a row without a correlation id, then clean up the smoke data
// so ops_saved_queries is left empty.
const BASE = "http://127.0.0.1:5000/api/v1";
const baseHeaders = {
  "Content-Type": "application/json",
  "client-id": "testing-client-163ea25f",
  "client-secret": "b6e1ad60dca11497eca5f65dbabcec9fe0fe915f997a82dcb22f1a4ba91a3454",
};

async function json(r) {
  const t = await r.text();
  try { return JSON.parse(t); } catch { return t; }
}

async function main() {
  const v = await json(await fetch(`${BASE}/auth/get-validation-token`, {
    method: "POST", headers: baseHeaders,
    body: JSON.stringify({ phone: "09055938814" }),
  }));
  const l = await json(await fetch(`${BASE}/auth/login-or-register`, {
    method: "POST", headers: baseHeaders,
    body: JSON.stringify({ phone: "09055938814", code: "4321", validation_token: v.validation_token }),
  }));
  const H = { ...baseHeaders, Authorization: `Bearer ${l.access_token}` };

  for (const id of [7, 10]) {
    const res = await fetch(`${BASE}/ops/errors/${id}/context`, { headers: H });
    const body = await json(res);
    console.log(`/ops/errors/${id}/context -> ${res.status} lokiAvailable=${body?.lokiAvailable} correlationId=${JSON.stringify(body?.correlationId)} logs=${body?.logs?.length}`);
  }

  // Clean up every saved-query smoke row.
  const list = await json(await fetch(`${BASE}/ops/logs/saved`, { headers: H }));
  for (const row of list.items ?? []) {
    const res = await fetch(`${BASE}/ops/logs/saved/${row.id}`, { method: "DELETE", headers: H });
    console.log(`cleanup saved#${row.id} -> ${res.status}`);
  }
  const after = await json(await fetch(`${BASE}/ops/logs/saved`, { headers: H }));
  console.log("final saved list:", JSON.stringify(after));
}

main().catch((e) => { console.error("FAILED", e); process.exit(1); });
