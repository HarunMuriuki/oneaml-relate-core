"""python run.py scan | case ALERT-003 | query ALERT-003 "<cypher>" | show ALERT-003   (every case also writes cases/<alert>/graph.html)"""
import sys
from generate import build
from graphdb import build_bank
from investigate import investigate


def main():
    data = build()
    bank = build_bank(data)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "scan"
    alerts = {a["alertId"]: a for a in data["alerts"]}
    if cmd in ("case", "query", "show") and (len(sys.argv) < 3 or sys.argv[2] not in alerts):
        sys.exit(f"usage: python run.py {cmd} <alert-id>   alert ids: {', '.join(alerts)}")
    if cmd == "show":                        # reopen a SAVED case store; no rebuild, no re-investigation
        import json, relate
        from pathlib import Path
        from viz import make
        meta = json.loads((Path("cases") / sys.argv[2] / "case.json").read_text())
        db = relate.connect(meta["case"]["store"])
        n = list(db.execute("MATCH (n) RETURN count(n) AS c"))[0]["c"]
        t = list(db.execute("MATCH ()-[t:TRANSFER]->() RETURN count(t) AS c"))[0]["c"]
        print(f"Reopened saved Relate store {meta['case']['store']}: {n} nodes, {t} transfers")
        print("wrote", make(meta, db))
        return
    if cmd == "query":                       # python run.py query ALERT-003 "MATCH (n) RETURN n.id LIMIT 5"
        r = investigate(bank, alerts[sys.argv[2]])
        import relate
        db = relate.connect(r["case"]["store"])
        for row in db.execute(sys.argv[3]):
            print(dict(row))
        return
    if cmd == "case":
        r = investigate(bank, alerts[sys.argv[2]])
        print(open(f"cases/{sys.argv[2]}/casefile.md").read())
        print(f"Graph picture: cases/{sys.argv[2]}/graph.html")
        return
    ok = True
    print(f"bank: {len(data['accounts'])} accounts, {len(data['txns'])} transfers\n")
    for aid, a in alerts.items():
        r = investigate(bank, a)
        want = sorted(data["truth"][aid])
        good = r["typologies"] == want
        ok &= good
        print(f"{aid} {'OK ' if good else 'MISMATCH'} {r['level']:6} {r['score']:3}  found={r['typologies']}  planted={want}")
    print("\nAll planted typologies detected." if ok else "\nSome alerts differ from the planted truth.")


main()
