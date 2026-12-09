"""Relate helpers: load the bank, cut out one alert's neighbourhood into its own store."""
import shutil
from pathlib import Path
import relate


def load(db, accounts, desks, txns):
    db.execute("UNWIND $rows AS r CREATE (:Account {id:r.id, name:r.name, kind:r.kind, opened:r.opened})",
               {"rows": accounts})
    if desks:
        db.execute("UNWIND $rows AS r CREATE (:CashDesk {id:r.id})", {"rows": desks})
    db.execute("""UNWIND $rows AS r
                  MATCH (s {id:r.src}), (d {id:r.dst})
                  CREATE (s)-[:TRANSFER {rid:r.rid, amount:r.amount, at:datetime(r.at), channel:r.channel}]->(d)""",
               {"rows": txns})


def build_bank(data):
    db = relate.connect(":memory:")
    load(db, data["accounts"], data["desks"], data["txns"])
    return db


def extract_case(bank, account_id, case_dir, hops=2):
    """Copy the money neighbourhood of one account into a NEW store. Hubs are not expanded."""
    ids = list(bank.execute(
        f"""MATCH p = (a:Account {{id: $id}})-[:TRANSFER*1..{hops}]-(n:Account)
            WHERE all(x IN nodes(p) WHERE x:Account AND x.kind <> 'HUB')
            RETURN collect(DISTINCT n.id) AS ids""", {"id": account_id}))[0]["ids"]
    ids = sorted(set(ids) | {account_id})
    edges = [dict(r) for r in bank.execute(
        """MATCH (s)-[t:TRANSFER]->(d) WHERE s.id IN $ids OR d.id IN $ids
           RETURN s.id AS src, d.id AS dst, t.rid AS rid, t.amount AS amount,
                  toString(t.at) AS at, t.channel AS channel""", {"ids": ids})]
    nids = sorted({e["src"] for e in edges} | {e["dst"] for e in edges})
    nodes = [dict(r) for r in bank.execute(
        "MATCH (n) WHERE n.id IN $nids RETURN labels(n)[0] AS label, n.id AS id, n.name AS name, "
        "n.kind AS kind, n.opened AS opened", {"nids": nids})]

    path = Path(case_dir)
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    case = relate.connect(str(path / "graph"))
    load(case, [n for n in nodes if n["label"] == "Account"],
         [n for n in nodes if n["label"] == "CashDesk"], edges)
    return case, {"nodes": len(nodes), "transfers": len(edges), "hops": hops, "store": str(path / "graph")}
