// @id          structuring
// @title       Structuring below the reporting threshold
// @weight      40
// @param       threshold = 1000000
// @param       bandLow = 0.85
// @param       minCount = 3
// @param       windowDays = 7
// Repeated cash deposits just under the reporting threshold within a short window.
MATCH (src)-[d:TRANSFER]->(a:Account {id: $accountId})
WHERE d.channel = 'CASH' AND d.amount >= $threshold * $bandLow AND d.amount < $threshold
WITH a, d, src ORDER BY d.at
WITH a, collect({rid: d.rid, amount: d.amount, at: d.at, src: src.id, eid: elementId(d)}) AS ds
UNWIND range(0, size(ds) - 1) AS i
WITH a, i, [x IN ds WHERE x.at >= ds[i].at AND x.at < ds[i].at + duration({days: $windowDays})] AS win
WHERE size(win) >= $minCount
WITH a, win ORDER BY size(win) DESC LIMIT 1
RETURN
  toString(size(win)) + ' cash deposits just under ' + toString(toInteger($threshold)) + ' within '
    + toString($windowDays) + ' days, totalling ' + toString(toInteger(reduce(s = 0.0, x IN win | s + x.amount))) AS summary,
  [x IN win | x.rid] AS relIds,
  [x IN win | x.eid] AS elementIds
