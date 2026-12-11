# oneAML Relastigator: one throwaway Relate graph per alert

**An AML investigation tool for bank compliance analysts.** When a monitoring rule flags an account, oneAML copies that
account's money neighbourhood into its own separate [Relate](https://neo4j.com/labs/genai-ecosystem/relate/) graph,
runs a catalogue of Cypher typology queries against it, and produces a case file in which every finding cites the exact
transactions behind it, plus an audit log of every query that ran.

Built for the **Relate by Neo4j Hackathon** (Nov 11 – Dec 11, 2026). Solo entry.

**Demo video (under 2 min):** `TODO: link`  ·  **Repository topics:** `relate`, `relate-neo4j-hackathon`

> **All data in this project is synthetic.** No real bank data, schemas or customer information is used or included.

## The problem

Anti-money-laundering alerts arrive as a bare account number and a rule name. An analyst then has to work out, by hand,
whether the account is really involved in structuring, pass-through activity, round-tripping, or a mule network, and
has to write down why. The evidence is relationships: who paid whom, in what order, in what amounts, how quickly. That
is graph-shaped, and is slow and error-prone to chase through flat transaction tables.

## What it does

1. **Alert in.** An alert names one account.
2. **Throwaway graph out.** The account's two-hop money neighbourhood is copied into a new Relate store for that alert
   only. Large hub accounts (such as an employer paying everyone) are not expanded, so the graph stays small.
3. **Typology queries.** Five Cypher queries run on that store: structuring, rapid in-and-out, circular flow
   (round-tripping), fan-in collection, and dispersal after collection.
4. **Scored case file.** Findings are weighted into a score and level (HIGH / MEDIUM / LOW). Each finding lists the
   transaction IDs it rests on. A table lists every query that ran, how many rows it returned and how long it took.
5. **Graph picture.** An interactive page shows the case graph with the evidence edges highlighted in red.

The demo data contains five planted cases, including a legitimate school that triggers one weak indicator and must stay
LOW, to show the tool does not flag everything.

## Run it (about 3 minutes)

Requirements: Python 3.10 or newer. No Docker, no database server, no API key.

```bash
git clone https://github.com/HarunMuriuki/oneaml-core.git
cd oneaml-relate
python3 -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt      # installs relate-db

python run.py scan                  #investigates every alert,compares with planted truth
python run.py case ALERT-003                             # prints one case file including visualization file graph.html
```

`scan` investigates every alert and compares the result with the patterns planted in the data. Expected output:

```
ALERT-001 OK  HIGH    70  found=['rapid_in_out', 'structuring']  planted=['rapid_in_out', 'structuring']
ALERT-002 OK  HIGH    70  found=['dispersal', 'rapid_in_out']    planted=['dispersal', 'rapid_in_out']
ALERT-003 OK  HIGH    60  found=['circular_flow']                planted=['circular_flow']
ALERT-004 OK  HIGH    50  found=['dispersal', 'fan_in']          planted=['dispersal', 'fan_in']
ALERT-005 OK  LOW     10  found=['fan_in']                      planted=['fan_in']

All planted typologies detected.
```

Explore a case:

```bash
python3 run.py case ALERT-003        # print the case file
python3 run.py query ALERT-003 "MATCH (a)-[t:TRANSFER]->(b) RETURN a.id AS from, b.id AS to, t.amount AS amount ORDER BY t.at"
```


Valid alert IDs: `ALERT-001`, `ALERT-002`, `ALERT-003`, `ALERT-004`, `ALERT-005`. The graph page loads its drawing
library from a CDN, so it needs an internet connection. Example output is in `examples/`.

## How Relate is used

**Relate mode: directory.** Each alert's case graph is saved as a Relate directory store at `cases/<alert>/graph`,
which a later process can reopen (`python3 run.py show <alert>`). 
The synthetic bank that the neighbourhoods are copied from is loaded **in memory** for the duration of a run and is not saved.

| Capability | How it is used |
|---|---|
| Embedded use from Python (`relate-db` 1.5.0) | The whole bank is loaded into an in-memory Relate graph, and each alert gets its own persisted Relate store on disk (`cases/<alert>/graph`) |
| Cypher, including quantified path patterns | `queries/circular_flow.cypher` finds loops of 3 to 6 hops with `((x)-[r:TRANSFER WHERE ...]->(y)){3,6}` |
| Temporal types | Time windows use `datetime` and `duration` (e.g. 48-hour fan-in, 24-hour pass-through) |
| `TODO after MCP step` | `relate serve --mcp stdio --read-only` over a case store, so an agent can query it without write access |

Why a graph: every typology here is a statement about paths and neighbourhoods (money going out and coming back,
many payers into one account and out to many recipients). A per-alert store keeps each investigation isolated and
disposable, and its Relate store can be inspected afterwards.

**Saved store for judges:** `examples/ALERT-003/graph/` is a real Relate directory store written by this project
(the circular-flow case). Open it without running anything else:

    python3 -c "import relate; db = relate.connect('examples/ALERT-003/graph'); print(list(db.execute('MATCH (a)-[t:TRANSFER]->(b) RETURN a.id AS from, b.id AS to, t.amount AS amount')))"

`graph.html`, `casefile.md` and `case.json` in the same folder show the output built from it.

## Project layout

| File | Purpose |
|---|---|
| `generate.py` | Seeded synthetic bank: 40 ordinary customers plus the planted cases |
| `graphdb.py` | Loads data into Relate; copies one alert's neighbourhood into its own store |
| `queries/*.cypher` | One typology per file; `// @weight` and `// @param` headers drive scoring and parameters |
| `typologies.py` | Reads the query files, runs them, records each run for the audit log |
| `investigate.py` | Runs one alert end to end; writes `casefile.md` and `case.json` |
| `viz.py` | Writes the interactive `graph.html` |
| `run.py` | Command line |

## LLM use and API keys

- The current build makes **no LLM calls** and needs **no API key**. Case-file text
  is produced by templates from the query results.

## Statement of tools used

- **Product capabilities:** Relate 1.5.0 via the `relate-db` Python package (embedded use, Cypher). `TODO: add MCP if built.`
- **Third-party:** `relate-db` (Apache-2.0); vis-network 9.1.9 (MIT), loaded from the jsDelivr CDN by `graph.html` only.
- **AI tools:** `TODO: describe honestly, for example:` this project was built with significant assistance from
  Claude (Anthropic) for design, code and documentation. I reviewed, ran and tested the result.
- **Earlier work:** `TODO: state exactly what you reused.` For example: "An earlier unpublished prototype used a Java
  backend; none of its code is included. The typology ideas were rewritten from scratch in Python during the Contest
  Period."

## Limitations

- Synthetic data only; thresholds and weights are illustrative and are not calibrated for a real bank.
- The Relate graph is in memory, so this design suits per-alert neighbourhoods (hundreds to thousands of transfers),
  not a whole bank in one store.
- The score is a transparent weighted sum for triage. It is not a legal determination.

