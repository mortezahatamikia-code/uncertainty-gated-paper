// Second pass: verify saved-query upsert + delete semantics, and leave the
// table in the empty state the report describes.
const BASE = "http://127.0.0.1:5000/api/v1";
const CLIENT_ID = "testing-client-163ea25f";
const CLIENT_SECRET =
  "b6e1ad60dca11497eca5f65dbabcec9fe0fe915f997a82dcb22f1a4ba91a3454";
const PHONE = "09055938814";

const baseHeaders = {
  "Content-Type": "application/json",
  "client-id": CLIENT_ID,
  "client-secret": CLIENT_SECRET,
};

async function json(res) {
  const t = await res.text();
  try {
    return JSON.parse(t);
  } catch {
    return t;
  }
}

async function main() {
  const vRes = await fetch(`${BASE}/auth/get-validation-token`, {
    method: "POST",
    headers: baseHeaders,
    body: JSON.stringify({ phone: PHONE }),
  });
  const vBody = await json(vRes);
  const validationToken = vBody.validation_token;

  const lRes = await fetch(`${BASE}/auth/login-or-register`, {
    method: "POST",
    headers: baseHeaders,
    body: JSON.stringify({
      phone: PHONE,
      code: "4321",
      validation_token: validationToken,
    }),
  });
  const accessToken = (await json(lRes)).access_token;
  const H = { ...baseHeaders, Authorization: `Bearer ${accessToken}` };

  const show = async (label, method, path, body) => {
    const res = await fetch(`${BASE}${path}`, {
      method,
      headers: H,
      body: body ? JSON.stringify(body) : undefined,
    });
    const parsed = await json(res);
    console.log(`${label} :: ${method} ${path} -> ${res.status}`);
    console.log("  " + JSON.stringify(parsed).slice(0, 400));
    return parsed;
  };

  // Current state (should already hold the row from pass 1)
  await show("list", "GET", "/ops/logs/saved");

  // Upsert: same name must update, not 409
  await show("upsert same name", "POST", "/ops/logs/saved", {
    name: "smoke-api-errors",
    logql: '{app="base-app"} |= "timeout"',
  });

  // Validation: a query without a stream selector is a 400, not a 503
  const bad = await fetch(
    `${BASE}/ops/logs/search?query=${encodeURIComponent('|= "error"')}`,
    { headers: H },
  );
  console.log(`validation (no selector) -> ${bad.status}`);
  console.log("  " + JSON.stringify(await json(bad)).slice(0, 300));

  // Bad error id must be 400, missing row 404
  const badId = await fetch(`${BASE}/ops/errors/not-a-number/context`, {
    headers: H,
  });
  console.log(`/ops/errors/not-a-number/context -> ${badId.status}`);

  // Cleanup: delete the smoke row, then confirm the list is empty again
  await show("delete", "DELETE", "/ops/logs/saved/1");
  await show("list after delete", "GET", "/ops/logs/saved");
}

main().catch((e) => {
  console.error("FAILED", e);
  process.exit(1);
});
