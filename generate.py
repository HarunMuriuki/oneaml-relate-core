"""Synthetic bank: background noise + five planted cases. All data is fake."""
import random
from datetime import datetime, timedelta


def build(seed=42):
    rnd = random.Random(seed)
    accounts, txns = {}, []

    def acct(id_, name, kind="RETAIL", opened="2021-03-01"):
        accounts[id_] = {"id": id_, "name": name, "kind": kind, "opened": opened}

    def tx(src, dst, amount, at, channel):
        txns.append({"rid": f"TX{len(txns) + 1:05d}", "src": src, "dst": dst,
                     "amount": float(round(amount, 2)),
                     "at": at.strftime("%Y-%m-%dT%H:%M:%S"), "channel": channel})

    D = datetime
    desks = [{"id": f"CASH-00{i}"} for i in (1, 2, 3)]
    acct("EMP-1", "Fake Employer Ltd", "HUB")  # hub: connected to everyone, never expanded

    # ---- background: 40 ordinary customers (small amounts, nothing should fire)
    people = []
    for n in range(40):
        a = f"ACC-{1000 + n}"
        acct(a, f"Customer {n:02d}")
        people.append(a)
    for month in (D(2026, 9, 28), D(2026, 10, 28)):
        for a in people:
            tx("EMP-1", a, rnd.randint(30, 120) * 1000, month, "EFT")
    for _ in range(400):
        s, d = rnd.sample(people, 2)
        tx(s, d, rnd.randint(500, 20000), D(2026, 9, 1) + timedelta(hours=rnd.randint(0, 24 * 80)), "MPESA")
    for _ in range(60):
        tx(rnd.choice(desks)["id"], rnd.choice(people), rnd.randint(5, 80) * 1000,
           D(2026, 9, 1) + timedelta(hours=rnd.randint(0, 24 * 80)), "CASH")

    alerts, truth = [], {}

    def alert(n, account, rule, planted):
        alerts.append({"alertId": f"ALERT-{n:03d}", "accountId": account, "rule": rule})
        truth[f"ALERT-{n:03d}"] = planted

    # ---- 001: structuring, then the money moves on
    acct("ACC-2001", "Peter Mwangi")
    acct("ACC-2090", "Coastline Motors", "COMPANY")
    last = None
    for k in range(8):
        last = D(2026, 11, 2, 10) + timedelta(hours=20 * k + rnd.randint(0, 3))
        tx(rnd.choice(desks)["id"], "ACC-2001", rnd.randint(930, 995) * 1000, last, "CASH")
    tx("ACC-2001", "ACC-2090", 4_200_000, last + timedelta(hours=10), "RTGS")
    alert(1, "ACC-2001", "Cash volume vs declared income", ["structuring", "rapid_in_out"])

    # ---- 002: new company account used as a pass-through
    acct("ACC-2002", "Savannah Traders Ltd", "COMPANY", opened="2026-11-12")
    acct("ACC-2095", "Overseas Holdings", "COMPANY")
    tx("ACC-2095", "ACC-2002", 4_850_000, D(2026, 11, 19, 9), "PESALINK")
    for i, amt in enumerate((2_000_000, 1_500_000, 1_150_000)):
        acct(f"ACC-209{6 + i}", f"Recipient {i + 1}")
        tx("ACC-2002", f"ACC-209{6 + i}", amt, D(2026, 11, 19, 9, 40) + timedelta(minutes=10 * i), "INTERNAL")
    alert(2, "ACC-2002", "New account, high value", ["rapid_in_out", "dispersal"])

    # ---- 003: four accounts pass the same money around a loop
    ring = [f"ACC-203{i}" for i in range(1, 5)]
    for i, a in enumerate(ring):
        acct(a, f"Ring member {i + 1}")
    amt, t = 2_400_000, D(2026, 11, 14, 8)
    for i in range(4):
        tx(ring[i], ring[(i + 1) % 4], amt, t, "EFT")
        amt, t = amt * 0.99, t + timedelta(hours=6)
    alert(3, ring[0], "Repeated round amounts", ["circular_flow"])

    # ---- 004: mule collects from many wallets, then disperses
    acct("ACC-2041", "Student account", opened="2026-11-10")
    collected = 0
    for k in range(14):
        w = f"MPESA-{7000 + k}"
        acct(w, f"Wallet {k}", "MPESA")
        amt = rnd.randint(45, 98) * 1000
        collected += amt
        tx(w, "ACC-2041", amt, D(2026, 11, 15, 8) + timedelta(hours=2 * k), "MPESA")
    for i in range(5):  # pays out ~95% of what it collected, to five new accounts
        acct(f"ACC-205{i}", f"New account {i}")
        tx("ACC-2041", f"ACC-205{i}", collected * 0.19, D(2026, 11, 17, 9 + i), "INTERNAL")
    alert(4, "ACC-2041", "Inbound count 48h", ["fan_in", "dispersal"])

    # ---- 006: legitimate school. Same rule fires, nothing else does.
    acct("ACC-2061", "Greenfield Primary School", "COMPANY", opened="2019-01-15")
    for k in range(25):
        p = f"ACC-21{k:02d}"
        acct(p, f"Parent {k}")
        tx(p, "ACC-2061", rnd.randint(30, 60) * 1000, D(2026, 11, 2, 8) + timedelta(hours=rnd.randint(0, 36)), "MPESA")
    tx("ACC-2061", "ACC-2090", 120_000, D(2026, 11, 12, 11), "EFT")
    alert(5, "ACC-2061", "Inbound count 48h", ["fan_in"])  # fan_in alone must stay LOW

    return {"accounts": list(accounts.values()), "desks": desks, "txns": txns,
            "alerts": alerts, "truth": truth}
