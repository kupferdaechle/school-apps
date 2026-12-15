// Cloudflare Worker für Station Nordlicht.
//
// Die Website selbst sind statische Dateien (dist/). Dieser Worker läuft nur
// für /api/* (run_worker_first in wrangler.jsonc) und hält den Spielstand der
// laufenden Runde:
//
//   GET  /api/stand  → der ganze Stand (siehe LEER unten)
//   POST /api/stand  ← genau EINE Aktion als JSON (Content-Type: application/json):
//        {"anzahl": 8 … 25}                  wie viele mitspielen (bestimmt Rollen und ARGUS-Texte, src/besetzung.py)
//        {"argus": true | false}             ARGUS freischalten (geht erst, wenn die Anzahl steht) oder zurücknehmen
//        {"funk": true | false}              Funkfenster öffnen oder schließen
//        {"ende": true | false}              Spielende anzeigen oder zurücknehmen
//        {"nachricht": {"an": Ziel, "text": "…"}}   an "alle", "nordlicht", "kapfrost", "beobachter" oder eine Nummer ("1" … "25")
//        {"loeschen": Nummer}                Nachricht wieder entfernen
//        {"neu": true}                       alles zurück auf Anfang (vor jeder Stunde)
//     Antwort: der neue Stand.
//
// Die Lehrkraft schaltet im Lehrkraft-Bereich per Knopf, die Handys fragen den
// Stand alle paar Sekunden ab. Es gibt genau eine Runde gleichzeitig.
// tests/conftest.py bildet diese Schnittstelle für die Tests nach: Änderungen
// hier dort mitziehen.
import { DurableObject } from "cloudflare:workers";

const LEER = () => ({
  anzahl: null,                   // Mitspielende (8–25), null = noch nicht eingestellt
  argus: false, zeit: null,       // ARGUS frei?, Zeitpunkt der Freischaltung
  funk: false, funkZeit: null,    // Funkfenster offen?
  ende: false, endeZeit: null,    // Spielende angezeigt?
  nachrichten: [],                // [{id, an, text, zeit}], älteste zuerst
  nr: 0,                          // zuletzt vergebene Nachrichtennummer
});
const ZIEL = /^(alle|nordlicht|kapfrost|beobachter|[1-9]|1[0-9]|2[0-5])$/;
const MIN = 8, MAX = 25;

// Stand aus älteren Versionen (argus "u"/"v" statt Anzahl) lesbar halten.
function normal(stand) {
  const s = { ...LEER(), ...stand };
  if (s.argus === "u" || s.argus === "v") {
    s.anzahl = s.anzahl ?? (s.argus === "u" ? 17 : 10);
    s.argus = true;
  }
  s.argus = s.argus === true;
  return s;
}
const MAX_TEXT = 500;
const MAX_NACHRICHTEN = 40;
const KOPF = {
  "Cache-Control": "no-store",
  "X-Content-Type-Options": "nosniff",
  "X-Robots-Tag": "noindex, nofollow",
};

class Ungueltig extends Error {}

// Prüft eine Aktion und wendet sie auf den Stand an (ohne Seiteneffekte).
function aendern(stand, daten, jetzt) {
  if (!daten || typeof daten !== "object" || Array.isArray(daten)) throw new Ungueltig("JSON-Objekt erwartet");
  const keys = Object.keys(daten);
  if (keys.length !== 1) throw new Ungueltig("Genau eine Aktion senden");
  const [art] = keys, wert = daten[art], s = { ...stand, nachrichten: [...stand.nachrichten] };
  switch (art) {
    case "anzahl":
      if (!Number.isInteger(wert) || wert < MIN || wert > MAX) throw new Ungueltig(`anzahl muss zwischen ${MIN} und ${MAX} liegen`);
      s.anzahl = wert;
      return s;
    case "argus":
      if (typeof wert !== "boolean") throw new Ungueltig("argus muss true oder false sein");
      if (wert && !s.anzahl) throw new Ungueltig("Erst einstellen, wie viele mitspielen");
      s.argus = wert; s.zeit = wert ? jetzt : null;
      return s;
    case "funk":
    case "ende":
      if (typeof wert !== "boolean") throw new Ungueltig(`${art} muss true oder false sein`);
      s[art] = wert; s[art + "Zeit"] = wert ? jetzt : null;
      return s;
    case "nachricht": {
      const an = wert && typeof wert.an === "string" ? wert.an : "";
      const text = wert && typeof wert.text === "string" ? wert.text.trim() : "";
      if (!ZIEL.test(an)) throw new Ungueltig("Unbekannter Empfänger");
      if (!text || text.length > MAX_TEXT) throw new Ungueltig(`Text fehlt oder ist länger als ${MAX_TEXT} Zeichen`);
      s.nr += 1;
      s.nachrichten.push({ id: s.nr, an, text, zeit: jetzt });
      s.nachrichten = s.nachrichten.slice(-MAX_NACHRICHTEN);
      return s;
    }
    case "loeschen":
      if (!Number.isInteger(wert)) throw new Ungueltig("Nachrichtennummer erwartet");
      s.nachrichten = s.nachrichten.filter((n) => n.id !== wert);
      return s;
    case "neu":
      if (wert !== true) throw new Ungueltig("neu muss true sein");
      return { ...LEER(), nr: stand.nr }; // Nummern laufen weiter: Handys halten nichts Altes für neu
    default:
      throw new Ungueltig("Unbekannte Aktion");
  }
}

export class Spielstand extends DurableObject {
  async lesen() {
    return normal((await this.ctx.storage.get("stand")) ?? {});
  }

  // Gibt {stand} oder {fehler} zurück. Ein Durable Object arbeitet Anfragen
  // nacheinander ab, Lesen und Schreiben können sich also nicht überholen.
  async aktion(daten) {
    try {
      const stand = aendern(await this.lesen(), daten, Date.now());
      await this.ctx.storage.put("stand", stand);
      return { stand };
    } catch (e) {
      if (e instanceof Ungueltig) return { fehler: e.message };
      throw e;
    }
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
    const { stand, fehler: grund } = await runde.aktion(daten);
    if (grund) return fehler(400, grund);
    return Response.json(stand, { headers: KOPF });
  },
};
