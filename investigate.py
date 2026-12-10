"""One alert -> one throwaway Relate store -> typology queries -> case file + audit log."""
import json
from pathlib import Path
from graphdb import extract_case
from typologies import load_catalogue, run
from viz import make as make_graph


def level(score):
    return "HIGH" if score >= 50 else "MEDIUM" if score >= 25 else "LOW"


def investigate(bank, alert, out_root="cases", hops=2):
    cat = load_catalogue()
    case_dir = Path(out_root) / alert["alertId"]
    case, info = extract_case(bank, alert["accountId"], case_dir, hops)
    audit, findings = [], []
    for q in cat.values():
        for row in run(case, q, alert["accountId"], audit):
            findings.append({"typology": q["id"], "title": q["title"], "weight": q["weight"], **row})
    found = sorted({f["typology"] for f in findings})
    score = min(100, sum(cat[t]["weight"] for t in found))
    result = {"alert": alert, "case": info, "score": score, "level": level(score),
              "typologies": found, "findings": findings, "audit": audit}
    (case_dir / "case.json").write_text(json.dumps(result, indent=2, default=str))
    (case_dir / "casefile.md").write_text(render(result))
    make_graph(result, case)          # every case gets its picture: cases/<alert>/graph.html
    return result


def render(r):
    a = r["alert"]
    lines = [f"# Case {a['alertId']}: account {a['accountId']}", "",
             f"**Rule that fired:** {a['rule']}  ",
             f"**Score:** {r['score']} ({r['level']})  ",
             f"**Case graph:** {r['case']['nodes']} nodes, {r['case']['transfers']} transfers "
             f"(copied into its own Relate store at `{r['case']['store']}`)  ",
             "**Graph picture:** open `graph.html` in this folder", "", "## Findings", ""]
    if not r["findings"]:
        lines.append("No typology matched.")
    for f in r["findings"]:
        lines += [f"### {f['title']} (`{f['typology']}`)", f["summary"], "",
                  f"Evidence: transactions {', '.join(f['relIds'])}", ""]
    lines += ["## Audit log", "", "| query | rows | ms |", "|---|---|---|"]
    lines += [f"| {x['query']} | {x['rows']} | {x['ms']} |" for x in r["audit"]]
    return "\n".join(lines) + "\n"
