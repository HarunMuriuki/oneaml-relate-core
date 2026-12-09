// @id          rapid_in_out
// @title       Rapid in-and-out (pass-through)
// @weight      30
// @param       minAmount = 500000
// @param       hours = 24
// @param       ratio = 0.8
// A large credit followed within hours by debits that move most of it on.
MATCH (src)-[i:TRANSFER]->(a:Account {id: $accountId})
WHERE i.amount >= $minAmount
MATCH (a)-[o:TRANSFER]->(dst)
WHERE o.at > i.at AND o.at <= i.at + duration({hours: $hours})
WITH a, src, i, collect({rid: o.rid, amount: o.amount, dst: dst.id, eid: elementId(o)}) AS outs
WITH a, src, i, outs, reduce(s = 0.0, x IN outs | s + x.amount) AS outTotal
WHERE outTotal >= $ratio * i.amount
WITH src, i, outs, outTotal ORDER BY i.at LIMIT 5
RETURN
  'Received ' + toString(toInteger(i.amount)) + ' from ' + src.id + ' (' + i.channel + ') then sent '
    + toString(toInteger(outTotal)) + ' onward in ' + toString(size(outs)) + ' debit(s) within '
    + toString($hours) + ' hours.' AS summary,
  [i.rid] + [x IN outs | x.rid] AS relIds,
  [elementId(i)] + [x IN outs | x.eid] AS elementIds
