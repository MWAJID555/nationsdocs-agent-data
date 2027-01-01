"""NationsDocs agent service core. Own catalogue data only.
No bank details, no personal data, no legal advice. Prices are as
recorded in the NationsDocs knowledge base (live-verified 10 Dec 2026);
the live site remains the truth."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "services.json"
DISCLAIMER = ("NationsDocs is a non-attorney clerical drafting service, "
              "not a law firm and not legal advice. Confirm price on the "
              "live country page before ordering.")

def load_services(path=DATA_FILE):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def _has(v, n): return n.lower() in str(v or "").lower()

def search_services(services, query="", country="", limit=10):
    limit = max(1, min(int(limit or 10), 56))
    out = []
    for s in services:
        if country and not _has(s["country"], country): continue
        if query and not any(_has(s.get(f), query) for f in
                             ("name", "documents", "price_text")): continue
        out.append(s)
    return {"total_matching": len(out), "returned": min(len(out), limit),
            "services": out[:limit], "disclaimer": DISCLAIMER}

def get_service(services, service_id):
    for s in services:
        if s["id"] == service_id:
            return {"found": True, "service": s, "disclaimer": DISCLAIMER}
    return {"found": False, "service_id": service_id}

def catalogue_stats(services):
    return {"total_services": len(services),
            "by_country": dict(Counter(s["country"] for s in services)),
            "currencies": sorted({s["currency"] for s in services}),
            "disclaimer": DISCLAIMER}
