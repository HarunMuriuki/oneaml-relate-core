// @id          circular_flow
// @title       Circular flow (round-tripping)
// @weight      60
// @param       minAmount = 500000
// @param       maxHours = 72
// @param       minRetention = 0.9
// Money leaves the account and returns to it through 3-6 hops, each later in time and keeping >= 90% of the amount.
MATCH p = (a:Account {id: $accountId})
          ((x)-[r:TRANSFER WHERE r.amount >= $minAmount]->(y)){3,6}
          (a)
WHERE all(k IN range(1, size(r) - 1) WHERE r[k].at > r[k - 1].at
        AND r[k].amount >= $minRetention * r[k - 1].amount AND r[k].amount <= 1.05 * r[k - 1].amount)
  AND r[-1].at <= r[0].at + duration({hours: $maxHours})
WITH p, r ORDER BY r[0].at LIMIT 5
RETURN
  'Sent ' + toString(toInteger(r[0].amount)) + ' and received ' + toString(toInteger(r[-1].amount))
    + ' back after ' + toString(size(r)) + ' hops through ' + toString(size(r) - 1) + ' other accounts.' AS summary,
  [rel IN r | rel.rid] AS relIds,
  [rel IN r | elementId(rel)] AS elementIds
