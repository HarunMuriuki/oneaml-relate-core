// @id          fan_in
// @title       Fan-in collection (indicator only)
// @weight      10
// @param       windowHours = 48
// @param       minSenders = 8
// Many distinct payers credit the account in a short window. Schools and shops do this too, so on its own it is weak.
MATCH (s)-[i:TRANSFER]->(a:Account {id: $accountId})
WITH a, i, s ORDER BY i.at
WITH a, collect({rid: i.rid, amount: i.amount, at: i.at, src: s.id, eid: elementId(i)}) AS ins
UNWIND range(0, size(ins) - 1) AS k
WITH a, k, [x IN ins WHERE x.at >= ins[k].at AND x.at < ins[k].at + duration({hours: $windowHours})] AS win
WITH win, reduce(acc = [], x IN win | CASE WHEN x.src IN acc THEN acc ELSE acc + x.src END) AS senders
WHERE size(senders) >= $minSenders
WITH win, senders ORDER BY size(senders) DESC LIMIT 1
RETURN
  toString(size(senders)) + ' distinct payers credited the account ' + toString(size(win)) + ' times within '
    + toString($windowHours) + ' hours (total ' + toString(toInteger(reduce(t = 0.0, x IN win | t + x.amount))) + ').' AS summary,
  [x IN win | x.rid] AS relIds,
  [x IN win | x.eid] AS elementIds
