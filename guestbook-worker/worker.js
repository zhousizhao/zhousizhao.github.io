const ALLOWED_ORIGINS = new Set([
  "https://zsz-blog.top",
  "https://www.zsz-blog.top",
  "https://zhousizhao.github.io",
  "http://192.168.213.132:4000",
  "http://localhost:4000",
  "http://127.0.0.1:4000",
]);

function corsHeaders(request) {
  const origin = request.headers.get("Origin") || "";
  const allow = ALLOWED_ORIGINS.has(origin) ? origin : "https://zsz-blog.top";
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Vary": "Origin",
  };
}

function json(data, status, request) {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      ...corsHeaders(request),
    },
  });
}

async function hashIp(ip) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(ip || "unknown"));
  return Array.from(new Uint8Array(buf))
    .slice(0, 8)
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(request) });
    }

    if (url.pathname !== "/comments") {
      return json({ error: "Not found" }, 404, request);
    }

    if (request.method === "GET") {
      const { results } = await env.DB.prepare(
        "SELECT name, body, created_at FROM comments ORDER BY id DESC LIMIT 100"
      ).all();
      return json(results || [], 200, request);
    }

    if (request.method === "POST") {
      let payload;
      try {
        payload = await request.json();
      } catch {
        return json({ error: "Invalid JSON" }, 400, request);
      }

      // Honeypot check: silently succeed without saving
      if (payload && payload.hp) {
        return json({ ok: true }, 201, request);
      }

      const name = String(payload?.name || "").trim().slice(0, 24);
      const body = String(payload?.body || "").trim().slice(0, 1000);
      if (!name || !body) {
        return json({ error: "Name and body are required" }, 400, request);
      }

      // Basic rate limit: at most 1 comment per IP every 30 seconds
      const ipHash = await hashIp(request.headers.get("CF-Connecting-IP"));
      const recent = await env.DB.prepare(
        "SELECT id FROM comments WHERE ip_hash = ? AND created_at > strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-30 seconds') LIMIT 1"
      )
        .bind(ipHash)
        .first();
      if (recent) {
        return json({ error: "Too many requests, please wait 30 seconds." }, 429, request);
      }

      await env.DB.prepare(
        "INSERT INTO comments (name, body, ip_hash) VALUES (?, ?, ?)"
      )
        .bind(name, body, ipHash)
        .run();

      return json({ ok: true }, 201, request);
    }

    return json({ error: "Method not allowed" }, 405, request);
  },
};
