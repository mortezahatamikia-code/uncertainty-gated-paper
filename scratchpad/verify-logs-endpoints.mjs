// Mint a real access token against the dev login flow, then exercise the P4
// ops/logs endpoints and print status + body for each.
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

async function readJson(res) {
  const text = await res.text();
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

async function main() {
  // 1. validation token
  const vRes = await fetch(`${BASE}/auth/get-validation-token`, {
    method: "POST",
    headers: baseHeaders,
    body: JSON.stringify({ phone: PHONE }),
  });
  const vBody = await readJson(vRes);
  console.log("get-validation-token", vRes.status);
  const validationToken =
    vBody?.validation_token ?? vBody?.data?.validation_token ?? vBody?.token;
  if (!validationToken) {
    console.log("no validation_token in body:", JSON.stringify(vBody).slice(0, 600));
    process.exit(1);
  }

  // 2. decode the code out of the JWT payload
  const payloadPart = String(validationToken).split(".")[1];
  const payload = JSON.parse(
    Buffer.from(payloadPart.replace(/-/g, "+").replace(/_/g, "/"), "base64").toString("utf8"),
  );
  const code = payload?.code ?? "4321";
  console.log("validation code:", code);

  // 3. login
  const lRes = await fetch(`${BASE}/auth/login-or-register`, {
    method: "POST",
    headers: baseHeaders,
    body: JSON.stringify({ phone: PHONE, code, validation_token: validationToken }),
  });
  const lBody = await readJson(lRes);
  console.log("login-or-register", lRes.status);
  const accessToken = lBody?.access_token ?? lBody?.data?.access_token;
  if (!accessToken) {
    console.log("no access_token:", JSON.stringify(lBody).slice(0, 800));
    process.exit(1);
  }
  console.log("access_token acquired (len " + accessToken.length + ")");

  const authHeaders = { ...baseHeaders, Authorization: `Bearer ${accessToken}` };

  const calls = [
    ["GET", "/ops/logs/search?query=%7Bapp%3D%22base-app%22%7D&limit=5", "search"],
    ["GET", "/ops/logs/saved", "saved list"],
    ["POST", "/ops/logs/saved", "saved create", { name: "smoke-api-errors", logql: '{app="base-app"} |= "error"' }],
    ["GET", "/ops/errors/2/context", "error context (id=2, has correlation)"],
    ["GET", "/ops/errors/1/context", "error context (id=1)"],
  ];

  for (const [method, path, label, body] of calls) {
    const res = await fetch(`${BASE}${path}`, {
      method,
      headers: authHeaders,
      body: body ? JSON.stringify(body) : undefined,
    });
    const parsed = await readJson(res);
    console.log(
      `\n=== ${label} :: ${method} ${path} -> ${res.status}\n` +
        JSON.stringify(parsed, null, 2).slice(0, 1200),
    );
  }
}

main().catch((e) => {
  console.error("FAILED", e);
  process.exit(1);
});
