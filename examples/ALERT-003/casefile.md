# Case ALERT-003: account ACC-2031

**Rule that fired:** Repeated round amounts  
**Score:** 60 (HIGH)  
**Case graph:** 4 nodes, 4 transfers (copied into its own Relate store at `cases/ALERT-003/graph`)  
**Graph picture:** open `graph.html` in this folder

## Findings

### Circular flow (round-tripping) (`circular_flow`)
Sent 2400000 and received 2328717 back after 4 hops through 3 other accounts.

Evidence: transactions TX00554, TX00555, TX00556, TX00557

## Audit log

| query | rows | ms |
|---|---|---|
| circular_flow | 1 | 3.8 |
| dispersal | 0 | 2.3 |
| fan_in | 0 | 1.4 |
| rapid_in_out | 0 | 1.3 |
| structuring | 0 | 1.2 |
