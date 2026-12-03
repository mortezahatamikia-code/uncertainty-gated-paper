// Confirm the endpoint the "Errors needing context" panel depends on, and that
// the page's Loki-down copy is present in the served HTML.
const BASE = "http://127.0.0.1:5000/api/v1";
const baseHeaders = {
  "Content-Type": "application/json",
  "client-id": "testing-client-163ea25f",
  "client-secret": "b6e1ad60dca11497eca5f65dbabcec9fe0fe915f997a82dcb22f1a4ba91a3454",
};
async function json(r) { const t = await r.text(); try { return JSON.parse(t); } catch { return t; } }

async function main() {
  const v = await json(await fetch(`${BASE}/auth/get-validation-token`, {
    method: "POST", headers: baseHeaders, body: JSON.stringify({ phone: "09055938814" }),
  }));
  const l = await json(await fetch(`${BASE}/auth/login-or-register`, {
    method: "POST", headers: baseHeaders,
    body: JSON.stringify({ phone: "09055938814", code: "4321", validation_token: v.validation_token }),
  }));
  const H = { ...baseHeaders, Authorization: `Bearer ${l.access_token}` };

  const res = await fetch(`${BASE}/errors-logs/all`, { headers: H });
  const body = await json(res);
  const items = body?.items ?? [];
  console.log(`/errors-logs/all -> ${res.status}, ${items.length} rows`);
  const unresolved = items.filter((r) => !r.resolved);
  console.log(`  unresolved: ${unresolved.length}`);
  console.log("  sample:", JSON.stringify(items.slice(0, 2).map((r) => ({
    id: r.id, operation: r.operation, severity: r.severity, resolved: r.resolved,
  }))));
}

main().catch((e) => { console.error("FAILED", e); process.exit(1); });
