/**
 * Cloudflare Worker for certificates.goflextra.com
 *
 * certificates.goflextra.com is the R2 bucket's public domain, and every QR
 * already printed points at https://certificates.goflextra.com/HTRxxxx.pdf.
 * So the domain must keep serving R2. This Worker only takes /c/<token>
 * (the new annual certificate page) and fetches it from the ERP.
 *
 * Setup (Cloudflare dashboard → Workers & Pages → Create Worker, paste this):
 *   Settings → Variables: ERP_ORIGIN = https://erp.pranera.in
 *   Settings → Triggers → Routes: certificates.goflextra.com/c/*   (zone goflextra.com)
 * With a route only on /c/*, all other paths (the old PDFs) never reach the
 * Worker and are served by R2 exactly as today.
 *
 * If Cloudflare does not run the route in front of the R2 custom domain,
 * add an R2 bucket binding named CERTIFICATES (bucket "certificates") and
 * attach the Worker to the whole hostname instead: the fallback below then
 * serves the old PDFs from R2 itself.
 */
const TOKEN_PATH = /^\/c\/[A-Za-z0-9_-]{16,64}\/?$/;

export default {
	async fetch(request, env) {
		const url = new URL(request.url);
		if (request.method !== "GET" && request.method !== "HEAD") {
			return new Response("Method not allowed", { status: 405 });
		}

		if (url.pathname.startsWith("/c/")) {
			if (!TOKEN_PATH.test(url.pathname)) {
				return new Response("Not found", { status: 404 });
			}
			const origin = (env.ERP_ORIGIN || "https://erp.pranera.in").replace(/\/$/, "");
			const upstream = await fetch(origin + url.pathname.replace(/\/$/, ""), {
				method: request.method,
				headers: { Accept: "text/html", "User-Agent": request.headers.get("User-Agent") || "flextra-cert-worker" },
				redirect: "manual",
			});
			const headers = new Headers({
				"Content-Type": upstream.headers.get("Content-Type") || "text/html; charset=utf-8",
				"Cache-Control": "no-store, max-age=0",
				"X-Robots-Tag": "noindex, nofollow",
				"Referrer-Policy": "no-referrer",
				"X-Content-Type-Options": "nosniff",
			});
			// Never pass ERP cookies, redirects to /login, etc. to the public domain.
			const status = upstream.status === 200 || upstream.status === 404 ? upstream.status : 502;
			const body = status === 502 ? "Certificate service is temporarily unavailable." : upstream.body;
			return new Response(body, { status, headers });
		}

		// Fallback only used when the Worker is attached to the whole hostname.
		if (env.CERTIFICATES) {
			const key = decodeURIComponent(url.pathname.slice(1));
			const object = key ? await env.CERTIFICATES.get(key) : null;
			if (!object) return new Response("Not found", { status: 404 });
			const headers = new Headers();
			object.writeHttpMetadata(headers);
			headers.set("etag", object.httpEtag);
			return new Response(request.method === "HEAD" ? null : object.body, { headers });
		}
		return fetch(request);
	},
};
