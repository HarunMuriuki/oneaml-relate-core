"""Query catalogue. Each queries/*.cypher file documents itself with // @key value headers."""
import re, time
from pathlib import Path

QUERY_DIR = Path(__file__).parent / "queries"


def _num(v):
    try:
        return int(v)
    except ValueError:
        return float(v)


def load_catalogue():
    cat = {}
    for f in sorted(QUERY_DIR.glob("*.cypher")):
        text = f.read_text()
        meta = {"id": f.stem, "title": f.stem, "weight": 10, "params": {}, "cypher": text}
        for m in re.finditer(r"^// @(\w+)\s+(.*)$", text, re.M):
            k, v = m.group(1), m.group(2).strip()
            if k == "param":
                name, val = [x.strip() for x in v.split("=")]
                meta["params"][name] = _num(val)
            elif k == "weight":
                meta["weight"] = int(v)
            elif k in ("id", "title"):
                meta[k] = v
        cat[meta["id"]] = meta
    return cat


def run(db, q, account_id, audit):
    params = {**q["params"], "accountId": account_id}
    t0 = time.perf_counter()
    rows = [dict(r) for r in db.execute(q["cypher"], params)]
    audit.append({"query": q["id"], "params": params, "rows": len(rows),
                  "ms": round((time.perf_counter() - t0) * 1000, 1)})
    return rows
