"""python run.py scan | python run.py case ALERT-003"""
import sys
from generate import build
from graphdb import build_bank
from investigate import investigate


def main():
    data = build()
    bank = build_bank(data)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "scan"
    alerts = {a["alertId"]: a for a in data["alerts"]}
    if cmd == "case":
        r = investigate(bank, alerts[sys.argv[2]])
        print(open(f"cases/{sys.argv[2]}/casefile.md").read())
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
