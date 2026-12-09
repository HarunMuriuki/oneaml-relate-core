# oneAML (core): one throwaway Relate graph per alert

A small AML investigation prototype for the Relate by Neo4j Hackathon. **All data is synthetic.**

When an alert fires on an account, the code copies that account's money neighbourhood into a **new, separate Relate
store**, runs a catalogue of Cypher typology queries against it, and writes a case file where every finding cites the
transactions behind it, plus an audit log of every query.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt                          # installs relate-db
python run.py scan                                       # investigates every alert, compares with planted truth
python run.py case ALERT-003                             # prints one case file
```

Expected `scan` output: five lines marked `OK`, ending with `All planted typologies detected.`

| Alert | Planted pattern | Found |
|---|---|---|
| ALERT-001 | cash deposits just under 1M, then moved on | structuring, rapid_in_out |
| ALERT-002 | new company account used as pass-through | rapid_in_out, dispersal |
| ALERT-003 | four accounts pass money around a loop | circular_flow |
| ALERT-004 | one account collects from 14 wallets, pays out to 5 | fan_in, dispersal |
| ALERT-006 | legitimate school fees (false positive) | fan_in only, LOW |

## Files

| File | What it does |
|---|---|
| `generate.py` | Seeded fake bank: 40 ordinary customers plus the planted cases |
| `graphdb.py` | Loads the bank into Relate; `extract_case` copies one alert's neighbourhood into its own store |
| `queries/*.cypher` | One typology per file. `// @weight` and `// @param` headers drive scoring and parameters |
| `typologies.py` | Reads the query files, runs them, records each run for the audit log |
| `investigate.py` | Ties it together; writes `cases/<alert>/casefile.md`, `case.json` and the case's Relate store |
| `run.py` | Command line |

#