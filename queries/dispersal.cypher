// @id          dispersal
// @title       Dispersal after collection
// @weight      40
// @param       minRecipients = 3
// @param       ratio = 0.8
// The account sends most of what it received on to several different recipients.
MATCH (s)-[i:TRANSFER]->(a:Account {id: $accountId})
WITH a, sum(i.amount) AS received
MATCH (a)-[o:TRANSFER]->(d)
WITH received, collect({rid: o.rid, amount: o.amount, dst: d.id, eid: elementId(o)}) AS outs
WITH received, outs, reduce(s = 0.0, x IN outs | s + x.amount) AS sent,
     reduce(acc = [], x IN outs | CASE WHEN x.dst IN acc THEN acc ELSE acc + x.dst END) AS dsts
WHERE size(dsts) >= $minRecipients AND sent >= $ratio * received
RETURN
  'Received ' + toString(toInteger(received)) + ' in total and sent ' + toString(toInteger(sent))
    + ' to ' + toString(size(dsts)) + ' different recipients.' AS summary,
  [x IN outs | x.rid] AS relIds,
  [x IN outs | x.eid] AS elementIds
