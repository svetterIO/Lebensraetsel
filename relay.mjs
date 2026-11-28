// Cloudflare Worker. Die Webhook-Adresse liegt ausschließlich im Worker.
export default {
  async fetch(request, env) {
    const origin = request.headers.get("Origin");
    if (!env.ALLOWED_ORIGIN || origin !== env.ALLOWED_ORIGIN) return new Response(null, {status:403});
    const headers = {
      "Access-Control-Allow-Origin": origin, "Vary":"Origin",
      "Access-Control-Allow-Methods":"POST, OPTIONS",
      "Access-Control-Allow-Headers":"Authorization, Content-Type",
    };
    const reply = status => new Response(null, {status, headers});
    if (request.method === "OPTIONS") return reply(204);
    if (request.method !== "POST") return reply(405);
    if (!env.PUZZLE_TOKEN || request.headers.get("Authorization") !== "Bearer "+env.PUZZLE_TOKEN) return reply(403);
    let data;
    try { data = await request.json(); } catch { return reply(400); }
    if (data?.event !== "puzzle.completed" || !/^[0-9a-f-]{36}$/i.test(data.id)) return reply(400);
    try {
      const upstream = await fetch(env.WEBHOOK_URL, {
        method:"POST", redirect:"error", headers:{"Content-Type":"application/json","Idempotency-Key":data.id},
        body: JSON.stringify({event:"puzzle.completed", id:data.id, message:"Das Puzzle wurde gelöst."}),
        signal:AbortSignal.timeout(10000)
      });
      return reply(upstream.ok ? 204 : 502);
    } catch { return reply(502); }
  }
};
