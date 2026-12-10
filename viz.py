"""Write cases/<alert>/graph.html: an interactive picture of the case graph, evidence edges highlighted."""
import json
from pathlib import Path
import relate

PAGE = """<!doctype html><meta charset=utf-8><title>__TITLE__</title>
<script src="https://cdn.jsdelivr.net/npm/vis-network@9.1.9/standalone/umd/vis-network.min.js"></script>
<style>body{font-family:system-ui;margin:0}#g{height:88vh;border-bottom:1px solid #ccc}
#k{padding:8px 14px;font-size:14px}</style>
<div id=g></div>
<div id=k><b>__TITLE__</b> &nbsp; red = evidence cited by a finding &nbsp; blue node = alerted account &nbsp; grey = other</div>
<script>
const nodes=__NODES__, edges=__EDGES__;
new vis.Network(document.getElementById('g'),
  {nodes:new vis.DataSet(nodes),edges:new vis.DataSet(edges)},
  {edges:{arrows:'to',smooth:{type:'curvedCW',roundness:.15},font:{size:10,align:'middle'}},
   nodes:{shape:'dot',size:14,font:{size:12}},physics:{stabilization:true}});
</script>"""


def make(result, db=None, out_root="cases"):
    """result: the dict built by investigate(). db: the open case store; if None, reopen the saved one from disk."""
    if db is None:
        db = relate.connect(result["case"]["store"])
    alert_id = result["alert"]["alertId"]
    d = Path(out_root) / alert_id
    subject = result["alert"]["accountId"]
    evidence = {r for f in result["findings"] for r in f["relIds"]}
    nodes = [{"id": r["id"], "label": r["id"] if r["name"] is None else f'{r["name"]}\n{r["id"]}',
              "color": "#2b6cb0" if r["id"] == subject else ("#f6ad55" if r["label"] == "CashDesk" else "#a0aec0")}
             for r in map(dict, db.execute("MATCH (n) RETURN labels(n)[0] AS label, n.id AS id, n.name AS name"))]
    edges = []
    for r in map(dict, db.execute(
            "MATCH (s)-[t:TRANSFER]->(d) RETURN s.id AS s, d.id AS d, t.rid AS rid, t.amount AS amt, t.channel AS ch")):
        hot = r["rid"] in evidence
        edges.append({"from": r["s"], "to": r["d"], "label": f'{int(r["amt"]):,} {r["ch"]}' if hot else "",
                      "title": f'{r["rid"]}: {int(r["amt"]):,} via {r["ch"]}',
                      "color": "#e53e3e" if hot else "#cbd5e0", "width": 3 if hot else 1})
    html = (PAGE.replace("__TITLE__", f"{alert_id}: {subject}")
                .replace("__NODES__", json.dumps(nodes)).replace("__EDGES__", json.dumps(edges)))
    out = d / "graph.html"
    out.write_text(html)
    return out
