// Cloudflare Worker für Station Nordlicht.
//
// Die Website selbst sind statische Dateien (dist/). Dieser Worker läuft nur
// für /api/* (run_worker_first in wrangler.jsonc) und hält den Spielstand:
//
//   GET  /api/stand   → {"argus": null | "u" | "v", "zeit": Millisekunden | null}
//   POST /api/stand   ← {"argus": "u" | "v" | null}   (Content-Type: application/json)
//
//   argus = null  ARGUS ist offline (Anfang jeder Runde)
//   argus = "u"   freigeschaltet, Spiel mit Kap Frost (11–17 Personen)
//   argus = "v"   freigeschaltet, Spiel nur mit Nordlicht (10 Personen)
//
// Die Lehrkraft setzt den Stand im Lehrkraft-Bereich per Knopf, die Handys
// fragen ihn alle paar Sekunden ab. Es gibt genau eine Runde gleichzeitig.
// tests/conftest.py bildet diese Schnittstelle für die Tests nach: Änderungen
// hier dort mitziehen.
import { DurableObject } from "cloudflare:workers";

const ERLAUBT = new Set(["u", "v"]);
const KOPF = {
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
  "X-Robots-Tag": "noindex, nofollow",
};

export class Spielstand extends DurableObject {
  async lesen() {
    return (await this.ctx.storage.get("stand")) ?? { argus: null, zeit: null };
  }

  async setzen(argus) {
    const stand = { argus, zeit: argus ? Date.now() : null };
    await this.ctx.storage.put("stand", stand);
    return stand;
  }
}

function fehler(status, text, extra = {}) {
  return new Response(text, { status, headers: { ...KOPF, "Content-Type": "text/plain; charset=utf-8", ...extra } });
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname !== "/api/stand") return env.ASSETS.fetch(request); // z. B. Tippfehler: 404-Seite

    const runde = env.SPIELSTAND.get(env.SPIELSTAND.idFromName("runde"));
    if (request.method === "GET") return Response.json(await runde.lesen(), { headers: KOPF });
    if (request.method !== "POST") return fehler(405, "Nur GET und POST", { Allow: "GET, POST" });

    if (!(request.headers.get("Content-Type") || "").startsWith("application/json")) {
      return fehler(415, "JSON erwartet");
    }
    let daten;
    try {
      daten = await request.json();
    } catch {
      return fehler(400, "JSON erwartet");
    }
    const argus = daten && daten.argus !== undefined ? daten.argus : undefined;
    if (argus !== null && !ERLAUBT.has(argus)) return fehler(400, 'argus muss "u", "v" oder null sein');
    return Response.json(await runde.setzen(argus), { headers: KOPF });
  },
};
